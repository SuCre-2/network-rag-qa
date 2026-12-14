import sys
sys.path.insert(0, ".")

from pathlib import Path
from app.parsers import parse_pdf

blocks = parse_pdf(Path(sys.argv[1]))
print("块数", len(blocks))
for b in blocks[:25]:
    print(f"[{b.type:7s} L{b.level} p{b.page}] {b.text[:60]}")
