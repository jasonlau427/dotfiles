#!/usr/bin/env python3
"""Verify the documented non-recursive tar strategy with files and symlinks."""
import os
from pathlib import Path
import stat
import subprocess
import tempfile

with tempfile.TemporaryDirectory(prefix="dotfiles-backup-test-") as tmp:
    root = Path(tmp)
    home = root / "home"
    agent = home / ".pi/agent"
    agent.mkdir(parents=True)
    agent.chmod(0o750)
    (agent / "AGENTS.md").write_text("original\n")
    (agent / "link").symlink_to("absent-target")
    (agent / "not-included").write_text("do not archive\n")
    skill = home / '.agents/skills/demo/SKILL.md'
    skill.parent.mkdir(parents=True)
    skill.write_text('original skill\n')
    listing = root / "present"
    listing.write_text(".pi\n.pi/agent\n.pi/agent/AGENTS.md\n.pi/agent/link\n.agents\n.agents/skills\n.agents/skills/demo\n.agents/skills/demo/SKILL.md\n")
    archive = root / "files.tar"
    subprocess.run(["tar", "-C", str(home), "--no-recursion", "-cpf", str(archive),
                    "-T", str(listing)], check=True)
    contents = subprocess.check_output(["tar", "-tf", str(archive)], text=True)
    assert "not-included" not in contents
    (agent / "AGENTS.md").write_text("changed\n")
    skill.write_text('changed skill\n')
    (agent / "link").unlink()
    agent.chmod(0o700)
    subprocess.run(["tar", "-C", str(home), "-xpf", str(archive)], check=True)
    assert (agent / "AGENTS.md").read_text() == "original\n"
    assert skill.read_text() == 'original skill\n'
    assert os.readlink(agent / "link") == "absent-target"
    assert stat.S_IMODE(agent.stat().st_mode) == 0o750
    print("backup and restore: passed")
