from __future__ import annotations

import hashlib
from pathlib import Path

import pandas as pd

from config import DOCS, PROJECT_ROOT, RAW

rows = []
for path in sorted(p for p in RAW.rglob("*") if p.is_file()):
    data = path.read_bytes()
    rows.append({
        "relative_path": path.relative_to(PROJECT_ROOT).as_posix(),
        "bytes": len(data),
        "sha256": hashlib.sha256(data).hexdigest(),
    })
pd.DataFrame(rows).to_csv(DOCS / "source_checksums.csv", index=False)
print(f"checksums: {len(rows)} raw files")