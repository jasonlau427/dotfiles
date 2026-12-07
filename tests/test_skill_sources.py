#!/usr/bin/env python3
"""Check that skill source exports contain only validated metadata."""
import json
import os
from pathlib import Path
import subprocess
import sys
import tempfile

script = Path(__file__).resolve().parents[1] / "scripts/export-skill-sources.py"
with tempfile.TemporaryDirectory(prefix="skill-sources-test-") as tmp:
    home = Path(tmp)
    lock = home / ".agents/.skill-lock.json"
    lock.parent.mkdir()
    entry = {"sourceType": "github", "source": "owner/repo", "skillPath": "skills/demo/SKILL.md",
             "commit": None, "token": "must-not-be-exported"}
    env = dict(os.environ, HOME=str(home))

    def run():
        return subprocess.run([sys.executable, str(script)], env=env, text=True, capture_output=True)

    lock.write_text(json.dumps({"skills": {"demo": entry}}))
    result = run()
    assert result.returncode == 0 and "owner/repo" in result.stdout
    assert "must-not-be-exported" not in result.stdout
    entry["source"] = "owner/repo?token=secret"
    lock.write_text(json.dumps({"skills": {"demo": entry}}))
    result = run()
    assert result.returncode != 0 and not result.stdout
    print("skill source validation: passed")
