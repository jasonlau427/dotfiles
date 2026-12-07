#!/usr/bin/env python3
"""Check portable shell defaults with an isolated HOME and no package managers."""
import os
from pathlib import Path
import subprocess
import tempfile
try:
    import tomllib
except ModuleNotFoundError:
    tomllib = None

root = Path(__file__).resolve().parents[1] / "home"
if tomllib:
    with (root / "private_dot_config/starship.toml").open("rb") as file:
        assert tomllib.load(file)["palette"] == "gruvbox_dark"
    with (root / ".chezmoitemplates/codex-config.toml").open("rb") as file:
        config = tomllib.load(file)
    assert config["model"] == "gpt-6.1-sol"
    assert config["features"] == {"hooks": True, "js_repl": False}
else:
    print("Starship TOML validation skipped: Python 3.11+ required")
zsh = "/bin/zsh"
shell = root / "private_dot_config/private_dotfiles"
for name in ("zprofile", "zshrc"):
    subprocess.run([zsh, "-n", str(shell / name)], check=True)
bash_profile = shell / "bash_profile"
for name in ('bash_profile', 'zprofile'):
    subprocess.run(['/bin/bash', '-n', str(shell / name)], check=True)
with tempfile.TemporaryDirectory(prefix="dotfiles-shell-test-") as home:
    env = dict(os.environ, HOME=home, PATH="/usr/bin:/bin", PNPM_HOME="", NVM_DIR="", EDITOR="")
    program = 'source "$1"; source "$1"; print -r -- "$PATH"; print -r -- "$EDITOR"'
    result = subprocess.run([zsh, "-f", "-c", program, "test", str(shell / "zshrc")],
                            env=env, check=True, text=True, capture_output=True).stdout.splitlines()
    assert result[0].split(":").count(home + "/Library/pnpm") == 1
    assert result[0].split(":").count(home + "/.local/bin") == 1
    assert result[1] == "vim"

    nvm = Path(home) / ".nvm"
    nvm.mkdir()
    (nvm / "nvm.sh").write_text('export NVM_LOADED=yes\nnvm() { :; }\n')
    bin_dir = Path(home) / "bin"
    bin_dir.mkdir()
    pyenv = bin_dir / "pyenv"
    pyenv.write_text('#!/bin/sh\ntouch "$HOME/pyenv-invoked"\n')
    pyenv.chmod(0o700)
    env["PATH"] = str(bin_dir) + ":/usr/bin:/bin"
    program = 'source "$1"; print -r -- "$NVM_LOADED"'
    result = subprocess.run([zsh, "-f", "-c", program, "test", str(shell / "zshrc")],
                            env=env, check=True, text=True, capture_output=True).stdout.strip()
    assert result == "yes"
    assert not (Path(home) / 'pyenv-invoked').exists()
with tempfile.TemporaryDirectory(prefix="dotfiles-bash-test-") as home:
    root_home = Path(home)
    (root_home / ".nvm").mkdir()
    (root_home / ".nvm/nvm.sh").write_text('echo load >> "$HOME/nvm.log"\nexport NVM_LOADED=yes\nnvm() { :; }\n')
    (root_home / "Library/Android/sdk").mkdir(parents=True)
    bin_dir = root_home / 'bin'
    bin_dir.mkdir()
    conda = bin_dir / 'conda'
    conda.write_text('#!/bin/sh\ntouch "$HOME/conda-invoked"\n')
    conda.chmod(0o700)
    env = {"HOME": home, "PATH": str(bin_dir) + ":/usr/bin:/bin", "TMPDIR": home}
    program = '''source "$1"
source "$1"
printf '%s %s\\n' "$NVM_LOADED" "$ANDROID_SDK_ROOT"
printf '%s\\n' "$PATH"
''' 
    result = subprocess.run(["/bin/bash", "--noprofile", "--norc", "-c", program, "test", str(bash_profile)],
                            env=env, check=True, text=True, capture_output=True).stdout.strip()
    values, path = result.splitlines()
    assert values == f"yes {home}/Library/Android/sdk"
    assert (root_home / 'nvm.log').read_text().splitlines() == ['load']
    assert not (root_home / 'conda-invoked').exists()
    assert path.split(":").count(home + "/Library/Android/sdk/platform-tools") == 1
    assert path.split(":").count(home + "/Library/Android/sdk/emulator") == 1
    assert path.split(":").count(home + "/.local/bin") == 1
with tempfile.TemporaryDirectory(prefix='dotfiles-shell-existing-') as home:
    root_home = Path(home)
    bin_dir = root_home / 'bin'
    bin_dir.mkdir()
    (root_home / '.nvm').mkdir()
    (root_home / '.nvm/nvm.sh').write_text('echo nvm >> "$HOME/init.log"\nnvm() { :; }\n')
    for name, definition in [('zoxide', '__zoxide_z() { :; }'), ('starship', 'prompt_starship_precmd() { :; }')]:
        executable = bin_dir / name
        executable.write_text(f'#!/bin/sh\necho {name} >> "$HOME/init.log"\nprintf "%s\\n" "{definition}"\n')
        executable.chmod(0o700)
    shared = root_home / '.config/dotfiles'
    shared.mkdir(parents=True)
    for name in ('zshrc', 'bash_profile'):
        (shared / name).write_bytes((shell / name).read_bytes())
    (root_home / '.bash_profile').write_text('echo local-hook >> "$HOME/init.log"\nsource "$HOME/.nvm/nvm.sh"\nsource "$HOME/.config/dotfiles/bash_profile"\n')
    env = {'HOME': home, 'PATH': str(bin_dir) + ':/usr/bin:/bin', 'TMPDIR': home}
    program = '''source "$HOME/.bash_profile"
    eval "$(zoxide init zsh)"
    eval "$(starship init zsh)"
    source "$HOME/.config/dotfiles/zshrc"
    '''
    subprocess.run([zsh, '-f', '-c', program], env=env, check=True, text=True, capture_output=True)
    events = (root_home / 'init.log').read_text().splitlines()
    assert events == ['local-hook', 'nvm', 'zoxide', 'starship'], events

with tempfile.TemporaryDirectory(prefix='dotfiles-brew-test-') as home:
    root_home = Path(home)
    fake_prefix = root_home / 'homebrew'
    (fake_prefix / 'bin').mkdir(parents=True)
    brew = fake_prefix / 'bin/brew'
    brew.write_text(f'#!/bin/sh\necho load >> "$HOME/brew.log"\nprintf \'export HOMEBREW_PREFIX="{fake_prefix}"; export HOMEBREW_CELLAR="{fake_prefix}/Cellar"; export HOMEBREW_REPOSITORY="{fake_prefix}"; export PATH="{fake_prefix}/bin:$PATH"\\n\'\n')
    brew.chmod(0o700)
    profile = root_home / 'zprofile'
    profile.write_text((shell / 'zprofile').read_text().replace('/opt/homebrew', str(fake_prefix)).replace('/usr/local/bin/brew', str(root_home / 'missing/brew')))
    env = {'HOME': home, 'PATH': '/usr/bin:/bin', 'TMPDIR': home}
    subprocess.run([zsh, '-f', '-c', 'source "$1"; source "$1"', 'test', str(profile)], env=env, check=True)
    assert (root_home / 'brew.log').read_text().splitlines() == ['load']
print("shell defaults: syntax, isolated idempotence and runtime loading passed")
