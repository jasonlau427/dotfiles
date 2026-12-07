#!/usr/bin/env python3
"""Check staged Herdr assets without running application code."""
import json
from pathlib import Path
import re
import xml.etree.ElementTree as ET

root = Path(__file__).resolve().parents[1] / "home/private_dot_config/private_herdr-app/private_mods"
patterns = (
    r"-----BEGIN (?:RSA |EC |OPENSSH )?PRIVATE KEY-----",
    r"\b(?:gh[pousr]_|sk-)[A-Za-z0-9_-]{20,}",
    r"/(?:Users|home)/[^/\s\"']+",
    r"\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}\b",
    r"(?i)(?:api[_-]?key|access[_-]?token|client[_-]?secret|password|private[_-]?key)\s*[:=]\s*['\"][^'\"]{5,}",
)
count = 0
for path in root.rglob("*"):
    assert not path.is_symlink(), f"source symlink: {path}"
    if not path.is_file():
        continue
    count += 1
    assert "digital-7" not in path.name.lower()
    if path.suffix in (".js", ".json", ".svg", ".ps1", ".txt"):
        text = path.read_text()
        assert not any(re.search(pattern, text) for pattern in patterns), f"sensitive pattern: {path}"
        if path.suffix == ".json":
            json.loads(text)
        elif path.suffix == ".svg":
            svg = ET.fromstring(text)
            for element in svg.iter():
                assert element.tag.split("}")[-1] not in ("script", "foreignObject")
                assert all(k.split("}")[-1] not in ("href", "src") or v.startswith("#")
                           for k, v in element.attrib.items())
assert count == 133, f"unexpected staged file count: {count}"
print(f"Herdr sources: {count} files passed bounded checks")
