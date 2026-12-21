"""Audit the Everyday Objects PNG collection: python3 verify_collection.py."""
from collections import Counter
import hashlib
import json
from pathlib import Path
import struct

root = Path(__file__).resolve().parent
items = json.loads((root / "manifest.json").read_text())
actual = {x.relative_to(root).as_posix() for x in (root / "PNG").rglob("*.png")}
paths = [x["path"] for x in items]
assert len(paths) == len(set(paths)) and set(paths) == actual, "PNG paths disagree with manifest"
expected = {'Original': 75, 'Color Edition': 1, 'Square Edition': 53, 'Distinctive Finishes': 12, 'Workshop Objects': 50, 'Complete Redraws': 17, 'Full Redraws': 54, 'Useful Objects': 50}
found, seen = Counter(), {}
for row in items:
    relative = Path(row["path"])
    edition = row["edition"]
    assert relative.parts[:2] == ("PNG", edition), relative
    data = (root / relative).read_bytes()
    assert data.startswith(b"\x89PNG\r\n\x1a\n") and data[12:16] == b"IHDR", relative
    width, height = struct.unpack(">II", data[16:24])
    assert width == height > 0, relative
    digest = hashlib.sha256(data).hexdigest()
    assert digest == row["sha256"], relative
    assert digest not in seen, f"Identical PNGs: {seen.get(digest)} and {relative}"
    seen[digest] = relative
    found[edition] += 1
assert dict(found) == expected, found
print(f"Verified {len(items)} distinct PNG files: " + ", ".join(f"{n} {name}" for name, n in expected.items()) + ".")
