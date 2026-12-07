#!/usr/bin/env python3
"""Exercise chezmoi only against temporary destinations; never touch the real HOME."""
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile

SOURCE = Path(__file__).resolve().parents[1] / "home"
TARGETS = (".zprofile", ".zshrc", ".bash_profile", ".config/starship.toml", ".pi/agent/settings.json", ".pi/agent/mcp.json", ".codex/keybindings.json", ".codex/AGENTS.md", ".codex/config.toml", ".pi/agent/extensions/rtk.ts", ".config/herdr-app/layouts/eva.png", ".config/herdr-app/themes/eva.json")
MANAGED = {
    ".config/starship.toml": "private_dot_config/starship.toml",
    ".pi/agent/extensions/rtk.ts": "private_dot_pi/private_agent/private_extensions/private_rtk.ts",
    ".codex/keybindings.json": "private_dot_codex/private_keybindings.json",
    ".config/herdr-app/layouts/eva.png": "private_dot_config/private_herdr-app/private_layouts/private_eva.png",
    ".config/herdr-app/themes/eva.json": "private_dot_config/private_herdr-app/private_themes/private_eva.json",
}
SKILLS = ("ask-matt", "domain-modeling", "find-skills", "grill-me", "grill-with-docs", "grilling", "impeccable", "orca-cli", "orchestration", "setup-matt-pocock-skills", "tdd", "teach", "to-spec", "to-tickets", "turborepo")
HERDR_MODS = ("command-runner", "eva-agents", "eva-changes", "eva-chrome", "eva-files", "eva-launch", "eva-pane", "eva-spaces", "eva-status", "eva-switch", "eva-tabs", "eva-toast", "github-panel", "tabs-command-runner", "workspace-chrome", "changes", "files", "pane")
CHEZMOI = os.environ.get("CHEZMOI", "chezmoi")

with tempfile.TemporaryDirectory(prefix="dotfiles-test-") as tmp:
    root = Path(tmp)
    for case in ("empty", "existing", "symlinks", "available", "herdr-ready", "herdr-new", "skill-symlink"):
        case_root = root / case
        home = case_root / "home"
        home.mkdir(parents=True)
        env = dict(os.environ, HOME=str(home), XDG_CONFIG_HOME=str(case_root / "config"),
                   XDG_CACHE_HOME=str(case_root / "cache"))
        command = [CHEZMOI, "--source", str(SOURCE), "--destination", str(home),
                   "--config", str(case_root / "chezmoi.toml"),
                   "--cache", str(case_root / "cache")]

        def run(*args):
            return subprocess.run(command + list(args), env=env, check=True,
                                  text=True, capture_output=True).stdout

        for i, name in enumerate(TARGETS):
            path = home / name
            path.parent.mkdir(parents=True, exist_ok=True)
            if case == "existing":
                path.write_text('local_sentinel = true\n' if name == '.codex/config.toml' else '{"local-sentinel":true}\n')
                path.chmod(0o640)
            elif case == "symlinks":
                path.symlink_to(case_root / f"missing-{i}")

        skill_link = home / ".pi/agent/skills/ask-matt"
        if case == "existing":
            for source_skill in (SOURCE / "private_dot_agents/private_skills").iterdir():
                name = source_skill.name.removeprefix("private_")
                skill = home / ".agents/skills" / name / "SKILL.md"
                skill.parent.mkdir(parents=True)
                skill.parent.chmod(0o750)
                skill.write_text("# Local skill\n")
        elif case == "skill-symlink":
            skills = home / ".agents/skills"
            skills.mkdir(parents=True)
            (skills / "ask-matt").symlink_to("missing-skill")
        if case in ("available", "symlinks"):
            for name in (SKILLS if case == "available" else ("ask-matt",)):
                skill = home / ".agents/skills" / name / "SKILL.md"
                skill.parent.mkdir(parents=True)
                skill.write_text("# Test skill\n")
        if case == "symlinks":
            skill_link.parent.mkdir(parents=True, exist_ok=True)
            skill_link.symlink_to("missing-local-target")

        compress = home / ".codex/skills/compress"
        if case == "existing":
            compress.mkdir(parents=True, exist_ok=True)
            compress.chmod(0o750)
            (compress / "SKILL.md").write_text("# Local compress\n")
        elif case == "symlinks":
            compress.parent.mkdir(parents=True, exist_ok=True)
            compress.symlink_to("missing-compress")

        subagent = home / ".pi/agent/extensions/subagent"
        if case == "existing":
            subagent.mkdir(parents=True, exist_ok=True)
            subagent.chmod(0o750)
            (subagent / "config.json").write_text('{"local-subagent":true}\n')
        elif case == "symlinks":
            subagent.parent.mkdir(parents=True, exist_ok=True)
            subagent.symlink_to("missing-subagent")

        layout = home / ".config/herdr-app/layouts/eva.json"
        if case in ("herdr-ready", "herdr-new"):
            for name in (HERDR_MODS if case == "herdr-ready" else ("workspace-chrome", "changes", "files", "pane")):
                mod = home / ".config/herdr-app/mods" / name
                mod.mkdir(parents=True, exist_ok=True)
                (mod / "main.js").write_text("// test\n")
            if case == "herdr-ready":
                (home / ".config/herdr-app/mods/eva-chrome/wallpaper.png").write_bytes(b"test")
        elif case == "symlinks":
            layout.symlink_to("missing-layout")
            mods = home / ".config/herdr-app/mods"
            mods.mkdir(parents=True, exist_ok=True)
            (mods / "eva-agents").symlink_to("missing-mod")
            (mods / 'workspace-launcher').symlink_to('missing-launcher')
        elif case == "existing":
            layout.write_text('{"local-layout":true}\n')
            mod = home / ".config/herdr-app/mods/eva-agents"
            mod.mkdir(parents=True)
            mod.chmod(0o750)
            (mod / "main.js").write_text("// local mod\n")
            (home / '.config/herdr-app/mods/workspace-launcher').write_text('local non-directory\n')

        directories = (home / ".pi", home / ".pi/agent", home / ".pi/agent/skills", home / ".pi/agent/extensions", home / ".codex", home / ".config", home / ".config/herdr-app", home / ".config/herdr-app/layouts", home / ".config/herdr-app/themes", home / ".config/herdr-app/mods", home / ".agents", home / ".agents/skills")
        for directory in directories:
            directory.mkdir(parents=True, exist_ok=True)
            directory.chmod(0o700)

        tmux = home / '.config/tmux/tmux.conf'
        tmux.parent.mkdir(parents=True, exist_ok=True)
        tmux.write_text('local tmux configuration\n')
        run("apply")
        assert tmux.read_text() == 'local tmux configuration\n'
        assert not (home / '.config/dotfiles/tmux.conf').exists()
        launcher = home / '.config/herdr-app/mods/workspace-launcher'
        if case == 'symlinks':
            assert launcher.is_symlink() and os.readlink(launcher) == 'missing-launcher'
        elif case == 'existing':
            assert launcher.read_text() == 'local non-directory\n'
        else:
            assert (launcher / 'main.js').is_file()
        for directory in directories:
            assert stat.S_IMODE(directory.stat().st_mode) == 0o700
        for name in TARGETS:
            path = home / name
            if case == "existing":
                if name in MANAGED:
                    assert path.read_bytes() == (SOURCE / MANAGED[name]).read_bytes()
                elif name == '.codex/config.toml':
                    assert 'local_sentinel = true' in path.read_text()
                    assert 'model = "gpt-6.1-sol"' in path.read_text()
                elif name in ('.pi/agent/settings.json', '.pi/agent/mcp.json'):
                    assert json.loads(path.read_text())['local-sentinel'] is True
                else:
                    assert '{"local-sentinel":true}\n' in path.read_text()
                    assert 'dotfiles managed' in path.read_text().lower()
            elif case == "symlinks":
                assert path.is_symlink() and not path.exists()
            else:
                if name.endswith(".json"):
                    data = json.loads(path.read_text())
                    if name == ".pi/agent/settings.json":
                        overrides = data["subagents"]["agentOverrides"]
                        assert data["subagents"]["defaultExtensions"] == []
                        assert overrides["researcher"]["extensions"] == [str(home / ".pi/agent/npm/node_modules/pi-agy-provider/index.ts")]
                        assert overrides["oracle"]["extensions"] == [str(home / ".pi/agent/npm/node_modules/pi-xai-oauth/extensions/xai-oauth.ts")]
                    assert stat.S_IMODE(path.stat().st_mode) == 0o600
                elif name in (".zprofile", ".zshrc", ".bash_profile"):
                    assert f'.config/dotfiles/{name[1:]}' in path.read_text()
                    assert stat.S_IMODE(path.stat().st_mode) == 0o600
                elif name == ".config/starship.toml":
                    assert path.read_bytes() == (SOURCE / "private_dot_config/starship.toml").read_bytes()
                elif name.endswith(".toml"):
                    assert 'model = "gpt-6.1-sol"' in path.read_text()
                    assert stat.S_IMODE(path.stat().st_mode) == 0o600
                elif name.endswith(".ts"):
                    assert path.read_bytes() == (SOURCE / "private_dot_pi/private_agent/private_extensions/private_rtk.ts").read_bytes()
                elif name.endswith(".png"):
                    assert path.read_bytes() == (SOURCE / "private_dot_config/private_herdr-app/private_layouts/private_eva.png").read_bytes()
                    assert stat.S_IMODE(path.stat().st_mode) == 0o600
                else:
                    assert (SOURCE / ".chezmoitemplates/codex-agents.md").read_text().strip() in path.read_text()
        if case == "existing":
            assert (compress / "SKILL.md").read_bytes() == (SOURCE / "private_dot_codex/skills/private_compress/SKILL.md").read_bytes()
        elif case == "symlinks":
            assert compress.is_symlink() and os.readlink(compress) == "missing-compress"
        else:
            source_compress = SOURCE / "private_dot_codex/skills/private_compress"
            assert (compress / "SKILL.md").read_bytes() == (source_compress / "SKILL.md").read_bytes()
            assert (compress / "scripts/compress.py").read_bytes() == (source_compress / "private_scripts/compress.py").read_bytes()
        if case == "existing":
            assert json.loads((subagent / "config.json").read_text())["local-subagent"] is True
            assert json.loads((subagent / "config.json").read_text())["globalConcurrencyLimit"] == 2
        elif case == "symlinks":
            assert subagent.is_symlink() and os.readlink(subagent) == "missing-subagent"
        else:
            assert json.loads((subagent / "config.json").read_text())["globalConcurrencyLimit"] == 2
        assert (home / ".pi/agent/AGENTS.md").read_bytes() == (
            SOURCE / "private_dot_pi/private_agent/AGENTS.md").read_bytes()
        if case in ("available", "empty"):
            for name in SKILLS:
                link = home / ".pi/agent/skills" / name
                assert link.is_symlink() and link.resolve().is_dir()
                assert os.readlink(link) == f"../../../.agents/skills/{name}"
        elif case == "symlinks":
            assert skill_link.is_symlink() and os.readlink(skill_link) == "missing-local-target"
        elif case == "skill-symlink":
            assert (home / ".agents/skills/ask-matt").is_symlink()
            assert not skill_link.is_symlink()
        else:
            assert skill_link.is_symlink() and skill_link.resolve().is_dir()
        if case == "existing":
            for source_skill in (SOURCE / "private_dot_agents/private_skills").iterdir():
                name = source_skill.name.removeprefix("private_")
                skill = home / ".agents/skills" / name
                assert (skill / "SKILL.md").read_bytes() == (source_skill / "SKILL.md").read_bytes()
        for source_skill in (SOURCE / "private_dot_agents/private_skills").iterdir():
            name = source_skill.name.removeprefix("private_")
            if case == "skill-symlink" and name == "ask-matt":
                continue
            assert (home / ".agents/skills" / name / "SKILL.md").is_file(), name
        for name in ("statechart/scripts/statechart", "statechart/scripts/test/java.ts", "show-me-your-work/scripts/log.sh", "poteto-mode/scripts/check-plan.mjs", "poteto-mode/scripts/worktree-audit.sh", "poteto-mode/scripts/watch-pr/watch-pr", "impeccable/scripts/impeccable", "mastra/scripts/provider-registry.mjs"):
            assert (home / ".agents/skills" / name).stat().st_mode & 0o111
        if case in ("herdr-ready", "herdr-new"):
            assert json.loads(layout.read_text())["theme"] == "eva"
        elif case == "symlinks":
            assert layout.is_symlink() and os.readlink(layout) == "missing-layout"
            assert (home / ".config/herdr-app/mods/eva-agents").is_symlink()
        elif case == "existing":
            assert layout.read_text() == '{"local-layout":true}\n'
            mod = home / ".config/herdr-app/mods/eva-agents"
            assert (mod / "main.js").read_bytes() == (SOURCE / "private_dot_config/private_herdr-app/private_mods/private_eva-agents/main.js").read_bytes()
        else:
            assert not layout.exists()
        if case in ("empty", "available", "herdr-new"):
            for name in HERDR_MODS[:-4]:
                assert (home / ".config/herdr-app/mods" / name / "main.js").is_file()
            assert not (home / ".config/herdr-app/mods/eva-agents/fonts/digital-7 (mono).ttf").exists()
        run("apply")
        assert run("diff") == "", f"unexpected second diff: {case}"
        print(f"{case}: passed")
