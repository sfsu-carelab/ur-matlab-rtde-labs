"""
lab6_finetune.py - fine-tune Octo's action head on your recorded demonstrations.

    python lab6_finetune.py --octo <octo-base folder> --demos <demo folder> --out my_head.npz

What it does, in order:
  1. reads every demonstration folder (ep_001, ep_002, ...) written by the recording scripts;
  2. keeps some episodes aside for validation (they are never trained on);
  3. runs the pretrained transformer once per picture and stores its readout vector
     (the slow part, about half a second per picture, done once per episode and cached);
  4. trains the action head on those vectors (fast);
  5. writes the new head to --out and a training log next to it (<out>_log.csv).

The transformer is not changed. Only the action head learns your robot, your camera view
and your task.
"""
import argparse
import os
import sys
import time
import zlib

import numpy as np

import lab6_policy as lp

import jax
import jax.numpy as jnp
import optax
import tensorflow as tf
from PIL import Image

CACHE_VERSION = 3


T_START = time.time()


def say(*a):
    print("[%4.0f s]" % (time.time() - T_START), *a, flush=True)


def augment(window, rng):
    """The same small random crop, brightness and contrast change for the pictures of one
    window. It makes the head less sensitive to small camera and lighting changes."""
    n, h, w, _ = window.shape
    scale = rng.uniform(0.90, 1.0)
    ch, cw = int(round(h * scale)), int(round(w * scale))
    y0, x0 = rng.integers(0, h - ch + 1), rng.integers(0, w - cw + 1)
    out = tf.image.resize(window[:, y0:y0 + ch, x0:x0 + cw, :], (h, w), method="bilinear").numpy()
    out = (out - 127.5) * rng.uniform(0.85, 1.15) + 127.5 + rng.uniform(-20, 20)
    return np.clip(np.round(out), 0, 255).astype(np.uint8)


def episode_readouts(model, folder, copies, octo_tag):
    """Readout vectors for every picture of one episode: (copies, N, WINDOW, 768)."""
    frames, table, task_text = lp.read_episode(folder)
    cache = os.path.join(folder, "readout_cache.npz")
    stamp = max(os.path.getmtime(f) for f in frames + [os.path.join(folder, "steps.csv"), os.path.join(folder, "task.txt")])
    if os.path.isfile(cache):
        z = np.load(cache, allow_pickle=False)
        if (int(z["version"]) == CACHE_VERSION and str(z["octo"]) == octo_tag and float(z["stamp"]) == stamp
                and z["readouts"].shape[0] >= copies and z["readouts"].shape[1] == len(frames)):
            return z["readouts"][:copies], table, task_text, True
    task = model.create_tasks(texts=[task_text])
    imgs = [lp.resize_image(np.asarray(Image.open(f).convert("RGB"))) for f in frames]
    seed = zlib.crc32(os.path.basename(folder).encode())
    rng = np.random.default_rng(seed)
    out = np.zeros((copies, len(imgs), lp.WINDOW, 768), np.float32)
    for i in range(len(imgs)):
        window = np.stack([imgs[max(i - 1, 0)], imgs[i]], axis=0)
        pad = np.array([i > 0, True])
        for c in range(copies):
            w = window if c == 0 else augment(window, rng)
            out[c, i] = lp.embed(model, w, pad, task)
    np.savez(cache, readouts=out, version=CACHE_VERSION, octo=octo_tag, stamp=stamp)
    return out, table, task_text, False


def windows(readouts, table, mean, std):
    """Training arrays for one episode from its readouts and its steps table."""
    copies, n = readouts.shape[:2]
    act = table[:, 4:].reshape(n, lp.HORIZON, 4)                    # dx dy dz gripper(+1/-1)
    a = np.zeros((n, lp.HORIZON, lp.ACTION_DIM), np.float32)
    a[:, :, :3] = (act[:, :, :3] - mean[:3]) / std[:3]
    a[:, :, 6] = (act[:, :, 3] > 0).astype(np.float32)              # Octo: 1 = open, 0 = close
    prev = np.concatenate([a[:1], a[:-1]], axis=0)
    A = np.stack([prev, a], axis=1)                                 # (n, WINDOW, HORIZON, 7)
    pad = np.ones((n, lp.WINDOW), bool); pad[0, 0] = False
    return (readouts.reshape(copies * n, lp.WINDOW, 768), np.tile(A, (copies, 1, 1, 1)), np.tile(pad, (copies, 1)))


def main(argv=None):
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("--octo", required=True, help="folder of the pretrained model (octo-base)")
    ap.add_argument("--demos", required=True, help="folder that holds ep_001, ep_002, ...")
    ap.add_argument("--out", required=True, help="file to write, for example my_head.npz")
    ap.add_argument("--steps", type=int, default=3000, help="training steps")
    ap.add_argument("--batch", type=int, default=256)
    ap.add_argument("--lr", type=float, default=3e-4, help="peak learning rate")
    ap.add_argument("--copies", type=int, default=4, help="1 = each picture as recorded; more = extra randomly cropped and brightened copies")
    ap.add_argument("--val", type=int, default=-1, help="episodes kept aside for validation (-1 = one in six, at least one)")
    ap.add_argument("--max-episodes", type=int, default=0, help="use only the first N episodes (0 = all)")
    ap.add_argument("--from-scratch", action="store_true", help="start from a random head instead of the pretrained one")
    ap.add_argument("--seed", type=int, default=0)
    args = ap.parse_args(argv)

    episodes = lp.list_episodes(args.demos)
    if args.max_episodes > 0:
        episodes = episodes[:args.max_episodes]
    if len(episodes) < 2:
        sys.exit("Need at least 2 demonstrations in %s, found %d." % (args.demos, len(episodes)))
    n_val = max(1, len(episodes) // 6) if args.val < 0 else min(args.val, len(episodes) - 1)
    # every sixth episode goes to validation, spread over the recording session
    val_idx = set(np.linspace(0, len(episodes) - 1, n_val + 2).round().astype(int)[1:-1].tolist()) if n_val > 0 else set()
    say("Demonstrations: %d (%d for training, %d for validation)" % (len(episodes), len(episodes) - len(val_idx), len(val_idx)))

    t0 = time.time()
    say("Loading Octo from %s ..." % args.octo)
    model = lp.load_octo(args.octo)
    octo_tag = os.path.basename(os.path.normpath(args.octo))

    say("Part 1 of 2: transformer readouts (stored with each demonstration)")
    data = []
    tasks = set()
    for k, ep in enumerate(episodes):
        t = time.time()
        r, table, task_text, cached = episode_readouts(model, ep, args.copies, octo_tag)
        tasks.add(task_text)
        data.append((r, table))
        say("  %s  %2d pictures  %s" % (os.path.basename(ep), table.shape[0], "cached" if cached else "%.0f s" % (time.time() - t)))
    for t in sorted(tasks):
        say('  task: "%s"' % t)

    train_tables = np.concatenate([d[1] for i, d in enumerate(data) if i not in val_idx], axis=0)
    steps_xyz = train_tables[:, 4:].reshape(-1, 4)[:, :3]
    mean = np.zeros(lp.ACTION_DIM, np.float32); std = np.ones(lp.ACTION_DIM, np.float32)
    mean[:3] = steps_xyz.mean(axis=0)
    std[:3] = np.maximum(steps_xyz.std(axis=0), 1e-4)
    say("  step size in the demonstrations: mean %s mm, std %s mm" % (np.round(1000 * mean[:3], 1), np.round(1000 * std[:3], 1)))

    def gather(indices, copies):
        parts = [windows(data[i][0][:copies], data[i][1], mean, std) for i in indices]
        return [np.concatenate([p[j] for p in parts], axis=0) for j in range(3)]

    tr_idx = [i for i in range(len(episodes)) if i not in val_idx]
    Rtr, Atr, Ptr = gather(tr_idx, args.copies)
    if val_idx:
        Rva, Ava, Pva = gather(sorted(val_idx), 1)
    say("  training windows: %d   validation windows: %d" % (Rtr.shape[0], Rva.shape[0] if val_idx else 0))

    # ---- the action head ---------------------------------------------------------------
    module = model.module
    if args.from_scratch:
        fresh = model.from_config(model.config, model.example_batch, model.text_processor, rng=jax.random.PRNGKey(args.seed))
        head0 = fresh.params["heads_action"]
    else:
        head0 = model.params["heads_action"]
    head0 = jax.tree_util.tree_map(jnp.asarray, head0)
    mask_all = jnp.ones((1, lp.WINDOW, lp.HORIZON, lp.ACTION_DIM), bool)

    def loss_fn(head, readouts, actions, pad, rng):
        params = {"heads_action": head}      # only the head is needed, and only the head is traced
        groups = {"readout_action": lp.TokenGroup(readouts[:, :, None, :], jnp.ones(readouts.shape[:2] + (1,)))}
        bound = module.bind({"params": params}, rngs={"dropout": rng})
        loss, _ = bound.heads["action"].loss(groups, actions, pad, jnp.broadcast_to(mask_all, actions.shape), train=True)
        return loss

    warm = min(200, max(1, args.steps // 10))
    schedule = optax.warmup_cosine_decay_schedule(0.0, args.lr, warm, max(args.steps, warm + 1), end_value=args.lr * 0.05)
    opt = optax.chain(optax.clip_by_global_norm(1.0), optax.adamw(schedule, weight_decay=0.01))
    opt_state = opt.init(head0)

    @jax.jit
    def train_step(head, opt_state, readouts, actions, pad, rng):
        loss, grads = jax.value_and_grad(loss_fn)(head, readouts, actions, pad, rng)
        updates, opt_state = opt.update(grads, opt_state, head)
        return optax.apply_updates(head, updates), opt_state, loss

    eval_loss = jax.jit(loss_fn)
    sample = lp.head_sampler(model)

    def validate(head, key):
        """Loss, mean position error (mm per step) and gripper agreement on held-out pictures."""
        losses = [float(eval_loss(head, Rva, Ava, Pva, jax.random.fold_in(key, i))) for i in range(8)]
        pred = np.mean([np.asarray(sample(head, Rva, jax.random.fold_in(key, 100 + i))) for i in range(4)], axis=0)
        true = Ava[:, -1]
        err = np.linalg.norm((pred[:, :, :3] - true[:, :, :3]) * std[:3], axis=-1).mean() * 1000
        grip = ((pred[:, :, 6] > 0.5) == (true[:, :, 6] > 0.5)).mean() * 100
        return float(np.mean(losses)), float(err), float(grip)

    say("Part 2 of 2: training the action head, %d iterations" % args.steps)
    log_file = os.path.splitext(args.out)[0] + "_log.csv"
    rng = np.random.default_rng(args.seed)
    key = jax.random.PRNGKey(args.seed)
    head = head0
    n = Rtr.shape[0]
    running = []
    every = max(1, args.steps // 30)
    with open(log_file, "w") as log:
        log.write("step,train_loss,val_loss,val_error_mm,val_gripper_percent\n")
        for step in range(1, args.steps + 1):
            idx = rng.integers(0, n, size=min(args.batch, n))
            key, k = jax.random.split(key)
            head, opt_state, loss = train_step(head, opt_state, Rtr[idx], Atr[idx], Ptr[idx], k)
            running.append(float(loss))
            if step % every == 0 or step == args.steps or step == 1:
                tr = float(np.mean(running)); running = []
                if val_idx:
                    vl, ve, vg = validate(head, jax.random.fold_in(key, step))
                    say("  iteration %5d  train loss %.4f  validation loss %.4f  position error %5.1f mm  gripper %5.1f %%" % (step, tr, vl, ve, vg))
                    log.write("%d,%.6f,%.6f,%.3f,%.2f\n" % (step, tr, vl, ve, vg))
                else:
                    say("  iteration %5d  train loss %.4f" % (step, tr))
                    log.write("%d,%.6f,nan,nan,nan\n" % (step, tr))

    flat = {"p/" + k: v for k, v in lp.flatten(jax.tree_util.tree_map(np.asarray, head)).items()}
    np.savez(args.out, mean=mean, std=std, n_episodes=len(episodes), steps=args.steps, **flat)
    say("Wrote %s and %s  (%.0f s in total)" % (args.out, log_file, time.time() - t0))


if __name__ == "__main__":
    main()
