"""
lab6_policy.py - the Octo vision-language-action policy as Lab 6 uses it.

MATLAB owns the camera, the robot and the loop. This file is the part MATLAB calls:

    p = Lab6Policy(octo_dir)                 # the pretrained model, as downloaded
    p.load_head("my_head.npz")               # optional: the action head you fine-tuned
    small = p.resize(img)                    # 256 x 256 x 3 uint8, what the model sees
    out = p.step_chunk(img, "pick up the red block and put it in the square")

step_chunk returns the next four steps the policy wants:
    out["world_vector"]  4 x 3   flange translation per step, metres, robot base frame
    out["gripper"]       4       +1 open, -1 close
    out["gripper_raw"]   4       the raw gripper output, 0 = close ... 1 = open

Octo has two parts. The transformer (about 93 million weights) reads the picture and the
sentence and writes one summary vector of 768 numbers, called the readout. The action
head (about 1.8 million weights) turns that vector into actions with a diffusion process.
Lab 6 fine-tunes the action head only and leaves the transformer as it was pretrained, so
training needs one pass of the transformer per recorded picture and then runs in seconds.
"""
import json
import logging
import os
import warnings
from collections import deque

warnings.filterwarnings("ignore")
logging.getLogger().setLevel(logging.ERROR)

os.environ.setdefault("TOKENIZERS_PARALLELISM", "false")
os.environ.setdefault("TF_CPP_MIN_LOG_LEVEL", "2")

import jax
import numpy as np
import tensorflow as tf
from PIL import Image

from octo.model.components.base import TokenGroup
from octo.model.octo_model import OctoModel

tf.config.set_visible_devices([], "GPU")      # Octo runs on JAX; TensorFlow only tokenizes the sentence

IMAGE_SIZE = 256
WINDOW = 2          # Octo looks at the current picture and the one before it
HORIZON = 4         # and predicts four steps
ACTION_DIM = 7      # dx dy dz, three rotations (unused in this lab), gripper
BRIDGE = "bridge_dataset"


def resize_image(image):
    """Any H x W x 3 uint8 picture to 256 x 256 x 3 uint8 (Lanczos filter)."""
    image = np.asarray(image)
    if image.dtype != np.uint8 or image.ndim != 3 or image.shape[2] != 3:
        raise ValueError("image must be H x W x 3 uint8, got %s %s" % (image.shape, image.dtype))
    if image.shape[0] == IMAGE_SIZE and image.shape[1] == IMAGE_SIZE:
        return image
    return np.asarray(Image.fromarray(image).resize((IMAGE_SIZE, IMAGE_SIZE), Image.LANCZOS))


def load_octo(octo_dir):
    octo_dir = str(octo_dir)
    if not os.path.isfile(os.path.join(octo_dir, "config.json")):
        raise FileNotFoundError("No Octo model in %s (config.json not found)." % octo_dir)
    return OctoModel.load_pretrained(octo_dir)


def embed(model, images, pad_mask, task):
    """Run the transformer on one window. images (WINDOW, 256, 256, 3) uint8, pad_mask
    (WINDOW,) bool. Returns the readout vectors, shape (WINDOW, 768)."""
    obs = {"image_primary": images[None], "timestep_pad_mask": pad_mask[None]}
    out = model.run_transformer(obs, task, pad_mask[None], train=False)
    tokens = out["readout_action"].tokens          # (1, WINDOW, n_tokens, 768)
    return np.asarray(tokens.mean(axis=-2))[0]


def head_sampler(model):
    """A jitted function (head_params, readouts, rng) -> normalized actions (B, HORIZON, 7)."""
    module = model.module

    @jax.jit
    def sample(head_params, readouts, rng):
        params = {"heads_action": head_params}
        groups = {"readout_action": TokenGroup(readouts[:, :, None, :], np.ones(readouts.shape[:2] + (1,)))}
        head = module.bind({"params": params}).heads["action"]
        return head.predict_action(groups, rng=rng, train=False, embodiment_action_dim=ACTION_DIM)

    return sample


class Lab6Policy:
    def __init__(self, octo_dir, head_file="", seed=0):
        self.model = load_octo(octo_dir)
        self.use_pretrained()
        self._sample = head_sampler(self.model)
        self.rng = jax.random.PRNGKey(int(seed))
        self.task_text = None
        self.task = None
        if head_file:
            self.load_head(head_file)

    def use_pretrained(self):
        """The action head as downloaded. Its steps are scaled like the Bridge data it was trained on."""
        self.head_params = self.model.params["heads_action"]
        stats = self.model.dataset_statistics[BRIDGE]["action"]
        self.mean = np.asarray(stats["mean"], np.float32)
        self.std = np.asarray(stats["std"], np.float32)
        self.head_name = "pretrained"
        self.images = deque(maxlen=WINDOW)

    def load_head(self, head_file):
        """Swap in an action head written by lab6_finetune.py."""
        z = np.load(str(head_file), allow_pickle=False)
        flat = {k[len("p/"):]: z[k] for k in z.files if k.startswith("p/")}
        self.head_params = unflatten(flat)
        self.mean = z["mean"].astype(np.float32)
        self.std = z["std"].astype(np.float32)
        self.head_name = os.path.basename(str(head_file))
        self.reset()

    def reset(self):
        """Forget the previous picture. Call at the start of every run."""
        self.images.clear()

    def resize(self, image):
        return resize_image(image)

    def step_chunk(self, image, task, n_samples=1):
        task = str(task)
        if task != self.task_text:
            self.task_text = task
            self.task = self.model.create_tasks(texts=[task])
            self.reset()
        self.images.append(resize_image(image))
        n = len(self.images)
        imgs = np.stack([self.images[0]] * (WINDOW - n) + list(self.images), axis=0)
        pad = np.array([False] * (WINDOW - n) + [True] * n)
        readouts = embed(self.model, imgs, pad, self.task)[None]        # (1, WINDOW, 768)
        samples = []
        for _ in range(max(1, int(n_samples))):
            self.rng, key = jax.random.split(self.rng)
            samples.append(np.asarray(self._sample(self.head_params, readouts, key))[0])
        norm = np.mean(np.stack(samples, axis=0), axis=0)               # (HORIZON, 7)
        raw = norm.copy()
        raw[:, :6] = norm[:, :6] * self.std[None, :6] + self.mean[None, :6]
        return {
            "world_vector": raw[:, :3].astype(np.float64),
            "gripper": (2.0 * (raw[:, 6] > 0.5) - 1.0).astype(np.float64),
            "gripper_raw": raw[:, 6].astype(np.float64),
        }


# ---- small helpers shared with lab6_finetune.py ---------------------------------------
def flatten(tree, prefix=""):
    out = {}
    for k, v in tree.items():
        if isinstance(v, dict):
            out.update(flatten(v, prefix + k + "/"))
        else:
            out[prefix + k] = np.asarray(v)
    return out


def unflatten(flat):
    tree = {}
    for k, v in flat.items():
        node = tree
        parts = k.split("/")
        for p in parts[:-1]:
            node = node.setdefault(p, {})
        node[parts[-1]] = v
    return tree


def read_episode(folder):
    """One recorded demonstration: (frames list of file names, table N x 20, task string).
    Columns of the table: x y z gripper, then four steps of dx dy dz gripper."""
    with open(os.path.join(folder, "task.txt"), "r", encoding="utf-8") as f:
        task = f.read().strip()
    rows = np.atleast_2d(np.loadtxt(os.path.join(folder, "steps.csv"), delimiter=",", skiprows=1))
    n = rows.shape[0]
    frames = [os.path.join(folder, "frame_%02d.png" % (i + 1)) for i in range(n)]
    for f in frames:
        if not os.path.isfile(f):
            raise FileNotFoundError("missing picture " + f)
    if rows.shape[1] != 1 + 4 + 4 * HORIZON:
        raise ValueError("steps.csv in %s has %d columns, expected 21" % (folder, rows.shape[1]))
    return frames, rows[:, 1:], task


def list_episodes(demo_dir):
    eps = sorted(d for d in os.listdir(demo_dir) if d.startswith("ep_") and os.path.isfile(os.path.join(demo_dir, d, "steps.csv")))
    return [os.path.join(demo_dir, d) for d in eps]


if __name__ == "__main__":
    import sys
    p = Lab6Policy(sys.argv[1])
    out = p.step_chunk(np.zeros((720, 720, 3), np.uint8), "pick up the red block")
    print(json.dumps({k: np.round(v, 4).tolist() for k, v in out.items()}))
