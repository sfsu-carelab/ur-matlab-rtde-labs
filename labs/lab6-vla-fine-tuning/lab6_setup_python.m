function lab6_setup_python()
%LAB6_SETUP_PYTHON  Install the Python that Lab 6 needs. Run once per PC and user.
%
%   lab6_setup_python
%
%   INPUT:  none
%   OUTPUT: none. Creates the folder vla-octo in your user folder (about 3 GB):
%             vla-octo/win64/python   a private Python 3.10 with Octo, JAX,
%                                     TensorFlow and MuJoCo (on Linux the
%                                     folder is called glnxa64, on a Mac
%                                     maca64 or maci64)
%             vla-octo/vlapy/octo-base   the pretrained Octo model
%
%   Needs an internet connection and about 15 minutes. It needs no
%   administrator rights and does not change any Python that is already on the
%   PC. Running it again skips the parts that are already there.
%
%   The steps are those of installPythonEnv.m in the MathWorks example
%   "Vision-Language-Action (VLA) Models in Simulink"
%   (github.com/mathworks/robot-vla-simulink), with two additions: one pinned
%   package (tensorflow-metadata) and the simulator (mujoco).

    home = char(java.lang.System.getProperty('user.home'));
    root = fullfile(home, 'vla-octo');
    arch = computer('arch');
    switch arch
        case 'win64'
            pySource = 'https://github.com/indygreg/python-build-standalone/releases/download/20220528/cpython-3.10.4+20220528-x86_64-pc-windows-msvc-shared-install_only.tar.gz';
            pyExe = fullfile(root, arch, 'python', 'python.exe');
        case 'glnxa64'
            pySource = 'https://github.com/indygreg/python-build-standalone/releases/download/20220528/cpython-3.10.4+20220528-x86_64-unknown-linux-gnu-install_only.tar.gz';
            pyExe = fullfile(root, arch, 'python', 'bin', 'python3.10');
        case 'maca64'
            pySource = 'https://github.com/indygreg/python-build-standalone/releases/download/20220528/cpython-3.10.4+20220528-aarch64-apple-darwin-install_only.tar.gz';
            pyExe = fullfile(root, arch, 'python', 'bin', 'python3.10');
        case 'maci64'
            pySource = 'https://github.com/indygreg/python-build-standalone/releases/download/20220528/cpython-3.10.4+20220528-x86_64-apple-darwin-install_only.tar.gz';
            pyExe = fullfile(root, arch, 'python', 'bin', 'python3.10');
        otherwise
            error('lab6_setup_python:arch', 'This installer does not know the computer type "%s".', arch);
    end
    if ~isfolder(root), mkdir(root); end

    % ---- 1. Python itself ---------------------------------------------------------------
    if ~isfile(pyExe)
        fprintf('  [1/4] Downloading Python 3.10 (about 30 MB)...\n');
        if ~isfolder(fullfile(root, arch)), mkdir(fullfile(root, arch)); end
        tarFile = websave(fullfile(root, arch, 'python.tar.gz'), pySource);
        untar(tarFile, fullfile(root, arch));
        delete(tarFile);
    else
        fprintf('  [1/4] Python is already installed: %s\n', pyExe);
    end
    py = ['"' pyExe '"'];

    % ---- 2. packages --------------------------------------------------------------------
    fprintf('  [2/4] Installing the Python packages (about 10 minutes)...\n');
    req = fullfile(root, 'requirements.txt');
    fid = fopen(req, 'w');
    fprintf(fid, '%s\n', 'tensorflow==2.15.0', 'jax==0.4.23', 'jaxlib==0.4.23', 'flax==0.8.1', ...
        'dlimp @ https://github.com/kvablack/dlimp/archive/d08da3852c149548aaa8551186d619d87375df08.zip', ...
        'distrax==0.1.5', 'transformers==4.38.2', 'transforms3d==0.4.2', 'tensorflow-hub==0.16.1', ...
        'tf-agents==0.19.0', 'mujoco', 'pillow');
    fclose(fid);
    con = fullfile(root, 'constraints.txt');
    fid = fopen(con, 'w');
    fprintf(fid, '%s\n', 'ml-dtypes==0.2.0', 'numpy==1.26.4', 'scipy<1.13', 'tensorflow_probability==0.23.0', ...
        'setuptools<82', 'tensorflow-metadata==1.14.0');
    fclose(fid);
    run_or_stop([py ' -m pip install --upgrade pip wheel']);
    run_or_stop([py ' -m pip install -r "' req '" -c "' con '"']);

    % ---- 3. Octo ------------------------------------------------------------------------
    fprintf('  [3/4] Installing Octo...\n');
    run_or_stop([py ' -m pip install https://github.com/octo-models/octo/archive/241fb3514b7c40957a86d869fecb7c7fc353f540.zip --no-deps']);

    % ---- 4. the pretrained model ----------------------------------------------------------
    modelDir = fullfile(root, 'vlapy', 'octo-base');
    if ~isfile(fullfile(modelDir, 'config.json'))
        fprintf('  [4/4] Downloading the pretrained Octo model (550 MB)...\n');
        if ~isfolder(fullfile(root, 'vlapy')), mkdir(fullfile(root, 'vlapy')); end
        zipFile = websave(fullfile(root, 'vlapy', 'octoBaseModel.zip'), ...
            'https://ssd.mathworks.com/supportfiles/robotics/data/octoBaseModel.zip', weboptions('Timeout', 600));
        unzip(zipFile, fullfile(root, 'vlapy'));
        delete(zipFile);
    else
        fprintf('  [4/4] The pretrained model is already there: %s\n', modelDir);
    end

    fprintf('\n  Done. Now run test_lab6_offline.\n\n');
end

% -------------------------------------------------------------------------
function run_or_stop(cmd)
    if ispc && sum(cmd == '"') > 2
        cmd = ['"' cmd '"'];                 % Windows: several quoted parts need one more pair around all
    end
    status = system(cmd, '-echo');
    if status ~= 0
        error('lab6_setup_python:failed', 'This command failed:\n  %s', cmd);
    end
end
