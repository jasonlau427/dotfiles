#!/usr/bin/env python3
"""Export only validated, non-secret GitHub source metadata from a skills lock."""
import json
from pathlib import Path
import re
import sys

lock = Path.home() / ".agents/.skill-lock.json"
skills = json.loads(lock.read_text())["skills"]
rows = []
for name, entry in sorted(skills.items()):
    source = entry.get("source", "")
    path = entry.get("skillPath", "")
    commit = entry.get("commit") or "-"
    if not (entry.get("sourceType") == "github"
            and re.fullmatch(r"[a-z0-9][a-z0-9-]*", name)
            and re.fullmatch(r"[\w.-]+/[\w.-]+", source)
            and re.fullmatch(r"[\w./-]+", path)
            and ".." not in Path(path).parts
            and not path.startswith("/")
            and (commit == "-" or re.fullmatch(r"[a-f0-9]{40}", commit))):
        sys.exit(f"Unsupported metadata for {name!r}; no manifest emitted")
    rows.append((name, source, path, commit))

print("# Skill sources\n")
print("Snapshot of source metadata, not an installation script. `-` means unpinned.\n")
print("| Skill | GitHub repository | Path | Commit |")
print("| --- | --- | --- | --- |")
for row in rows:
    print("| " + " | ".join(f"`{value}`" for value in row) + " |")
