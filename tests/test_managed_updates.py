#!/usr/bin/env python3
"""Check normal updates and symlink protection in a temporary chezmoi source."""
import json
import os
from pathlib import Path
import shutil
import subprocess
import tempfile

with tempfile.TemporaryDirectory(prefix="dotfiles-updates-") as tmp:
    root = Path(tmp)
    source = root / "source"
    home = root / "home"
    home.mkdir()
    shutil.copytree(Path(__file__).resolve().parents[1] / "home", source, symlinks=True)
    outside = root / "outside"
    outside.write_text("do not change\n")
    protected = home / ".pi/agent/extensions/rtk.ts"
    protected.parent.mkdir(parents=True)
    protected.symlink_to(outside)
    skill_link = home / '.agents/skills/ask-matt/SKILL.md'
    skill_link.parent.mkdir(parents=True)
    skill_link.symlink_to(outside)
    mod_link = home / '.config/herdr-app/mods/eva-agents/main.js'
    mod_link.parent.mkdir(parents=True)
    mod_link.symlink_to(outside)
    shell = home / '.zshrc'
    shell.write_text('# personal shell setting\nexport LOCAL_ONLY=yes\n')
    agents = home / '.codex/AGENTS.md'
    agents.parent.mkdir(parents=True)
    agents.write_text('Personal instructions.\n\n' + (source / '.chezmoitemplates/codex-agents.md').read_text())
    config = home / '.codex/config.toml'
    config.write_text('# personal comment\nmodel = "old"\n[features]\nhooks = false\nmulti_agent = true\n[projects."/private/path"]\ntrust_level = "trusted"\n')
    settings = home / '.pi/agent/settings.json'
    settings.write_text(json.dumps({'deviceId': 'private-local-state', 'packages': ['npm:local-extra', {'source': 'npm:pi-subagents', 'extensions': []}], 'subagents': {'localOption': True}}))
    mcp = home / '.pi/agent/mcp.json'
    mcp.write_text(json.dumps({'mcpServers': {'local-server': {'command': 'local-only'}}}))
    env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(root / "config"),
               XDG_CACHE_HOME=str(root / "cache"))
    cmd = [os.environ.get("CHEZMOI", "chezmoi"), "--source", str(source),
           "--destination", str(home), "--config", str(root / "chezmoi.toml"),
           "--cache", str(root / "cache")]

    def run(*args):
        return subprocess.run(cmd + list(args), env=env, check=True,
                              text=True, capture_output=True).stdout

    managed = run('managed').splitlines()
    present = [name for name in managed if (home / name).exists() or (home / name).is_symlink()]
    absent = [name for name in managed if name not in present]
    listing = root / 'present'
    listing.write_text(''.join(name + '\n' for name in present))
    archive = root / 'backup.tar'
    subprocess.run(['tar', '-C', str(home), '--no-recursion', '-cpf', str(archive), '-T', str(listing)], check=True)
    assert '.config/starship.toml' in absent
    run("apply")
    assert '# personal comment' in config.read_text()
    assert 'trust_level = "trusted"' in config.read_text()
    assert 'multi_agent = true' not in config.read_text()
    assert json.loads(settings.read_text())['deviceId'] == 'private-local-state'
    packages = json.loads(settings.read_text())['packages']
    assert 'npm:local-extra' in packages
    assert {'source': 'npm:pi-subagents', 'extensions': []} in packages
    assert 'npm:pi-subagents' not in packages
    assert json.loads(settings.read_text())['subagents']['localOption'] is True
    assert json.loads(mcp.read_text())['mcpServers']['local-server']['command'] == 'local-only'
    assert 'export LOCAL_ONLY=yes' in shell.read_text()
    shell_env = dict(env, PATH='/usr/bin:/bin', EDITOR='', NVM_DIR=str(home / '.nvm'), PNPM_HOME='')
    result = subprocess.run(['/bin/zsh', '-f', '-c', 'source "$HOME/.zshrc"; print -r -- "$LOCAL_ONLY $EDITOR"'],
                            env=shell_env, check=True, text=True, capture_output=True)
    assert result.stdout.strip() == 'yes vim'
    assert 'Personal instructions.' in agents.read_text()
    assert agents.read_text().count('<!-- headroom:rtk-instructions -->') == 1
    target = home / ".config/starship.toml"
    staged = source / "private_dot_config/starship.toml"
    staged.write_text(staged.read_text() + "\n# managed update test\n")
    skill_source = source / 'private_dot_agents/private_skills/private_bro/SKILL.md'
    skill_source.write_text(skill_source.read_text() + '\nmanaged skill update\n')
    config_source = source / '.chezmoitemplates/codex-config.toml'
    config_source.write_text(config_source.read_text().replace('gpt-6.1-sol', 'test-model'))
    assert "managed update test" in run("diff")
    run("apply")
    assert target.read_bytes() == staged.read_bytes()
    assert 'managed skill update' in (home / '.agents/skills/bro/SKILL.md').read_text()
    assert 'model = "test-model"' in config.read_text()
    assert 'trust_level = "trusted"' in config.read_text()
    assert protected.is_symlink() and skill_link.is_symlink() and mod_link.is_symlink()
    assert outside.read_text() == "do not change\n"
    assert run("diff") == ""
    config.write_text(config.read_text().replace('model = "test-model"', 'model = "custom" # personal note'))
    failed = subprocess.run(cmd + ['diff'], env=env, text=True, capture_output=True)
    assert failed.returncode != 0 and 'inline comment' in failed.stderr
    assert 'custom" # personal note' in config.read_text()
    config.write_text('not = [valid TOML\n')
    failed = subprocess.run(cmd + ['diff'], env=env, text=True, capture_output=True)
    assert failed.returncode != 0 and config.read_text() == 'not = [valid TOML\n'
    config.write_text(config.read_text().replace('not = [valid TOML', 'model = "test-model"'))
    data = json.loads(settings.read_text())
    data['packages'].append('npm:pi-subagents@1.2.3')
    settings.write_text(json.dumps(data))
    failed = subprocess.run(cmd + ['diff'], env=env, text=True, capture_output=True)
    assert failed.returncode != 0 and 'conflicting version' in failed.stderr
    subprocess.run(['tar', '-C', str(home), '-xpf', str(archive)], check=True)
    assert config.read_text().startswith('# personal comment\nmodel = "old"')
    assert json.loads(settings.read_text())['packages'] == ['npm:local-extra', {'source': 'npm:pi-subagents', 'extensions': []}]
    assert shell.read_text() == '# personal shell setting\nexport LOCAL_ONLY=yes\n'
    assert 'Personal instructions.' in agents.read_text() and 'BEGIN DOTFILES MANAGED' not in agents.read_text()
    assert skill_link.is_symlink() and outside.read_text() == 'do not change\n'
    other = root / 'other-home'
    other.mkdir()
    external_dir = root / 'external-config'
    external_dir.mkdir()
    (external_dir / 'sentinel').write_text('leave alone')
    (other / '.config').symlink_to(external_dir, target_is_directory=True)
    other_cmd = [os.environ.get('CHEZMOI', 'chezmoi'), '--source', str(source),
                 '--destination', str(other), '--config', str(root / 'other.toml'),
                 '--cache', str(root / 'other-cache')]
    other_env = dict(env, HOME=str(other))
    subprocess.run(other_cmd + ['apply'], env=other_env, check=True, text=True, capture_output=True)
    assert (other / '.config').is_symlink()
    assert sorted(p.name for p in external_dir.iterdir()) == ['sentinel']
    print("managed updates: merge, symlink protection and backup restoration passed")
