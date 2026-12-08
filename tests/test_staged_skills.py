#!/usr/bin/env python3
"""Check staged skill sources without reading the user's skill directory."""
from pathlib import Path
import re

root = Path(__file__).resolve().parents[1] / "home/private_dot_agents/private_skills"
sensitive = re.compile(
    r"(?i)(-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----|"
    r"\bgh[pousr]_[A-Za-z0-9]{20,}|\bsk-[A-Za-z0-9_-]{20,}|"
    r"(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|private[_-]?key)\s*[:=]\s*['\"][^'\"]{8,}|"
    r"jason[._ -]?lau|jasonlau427)"
)
skills = list(root.iterdir())
assert len(skills) == 74
count = 0
for skill in skills:
    assert skill.is_dir() and not skill.is_symlink() and skill.name.startswith("private_")
    assert (skill / "SKILL.md").is_file()
    for path in skill.rglob("*"):
        assert not path.is_symlink()
        if path.is_file():
            count += 1
            assert not sensitive.search(path.read_text()), f"sensitive pattern: {path}"
assert count == 652
assert (root / "private_impeccable/private_scripts/VERSION").read_text().strip() == "0.1.33"
print(f"staged skills: {len(skills)} skills, {count} files passed bounded checks")
