#!/usr/bin/env python3
"""Guarded, exact copy of the root/fresh accepted Mac main PDF."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
from datetime import datetime, timezone

SOURCE = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x")
ACCEPTED = Path("/private/tmp/problemarium arc4 diffeq1 9bf7f13 main run01/archive/Archive.pdf")
DEST = SOURCE / "archive/Archive.pdf"
EVIDENCE = Path(__file__).resolve().parent / "saved-pdf-copy-audit.json"
PIN = "f213c60b304c3ef799f6cd1a566a82df3fa8996a"
ACCEPTED_SHA = "1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af"
OLD_SHA = "3a5d5f0c26dc338baeee4cd8933169a358c907abe0f0c482bd9a1667f5b64fba"
EXPECTED_BYTES = 13_153_930


def sha(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as f:
        for block in iter(lambda: f.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def main() -> int:
    head = subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip()
    status_before = subprocess.check_output(["git", "status", "--porcelain=v1"], cwd=SOURCE, text=True)
    if head != PIN or status_before:
        raise SystemExit(f"source must be clean at {PIN}; got HEAD={head!r}, status={status_before!r}")
    accepted_sha = sha(ACCEPTED)
    accepted_bytes = ACCEPTED.stat().st_size
    if accepted_sha != ACCEPTED_SHA or accepted_bytes != EXPECTED_BYTES:
        raise SystemExit(f"accepted PDF mismatch: sha={accepted_sha}, bytes={accepted_bytes}")
    old_sha = sha(DEST)
    old_bytes = DEST.stat().st_size
    old_mode = stat.S_IMODE(DEST.stat().st_mode)
    if old_sha != OLD_SHA or old_mode != 0o755:
        raise SystemExit(f"saved main is not expected old product: sha={old_sha}, mode={oct(old_mode)}")

    shutil.copyfile(ACCEPTED, DEST)
    os.chmod(DEST, old_mode)
    new_sha = sha(DEST)
    new_bytes = DEST.stat().st_size
    new_mode = stat.S_IMODE(DEST.stat().st_mode)
    status_after = subprocess.check_output(["git", "status", "--porcelain=v1"], cwd=SOURCE, text=True)
    expected_status = " M archive/Archive.pdf\n"
    if (new_sha, new_bytes, new_mode, status_after) != (ACCEPTED_SHA, EXPECTED_BYTES, 0o755, expected_status):
        raise SystemExit(f"post-copy contract failed: sha={new_sha}, bytes={new_bytes}, mode={oct(new_mode)}, status={status_after!r}")
    report = {
        "authorized_source_pin": PIN,
        "accepted_candidate": str(ACCEPTED),
        "accepted_sha256": accepted_sha,
        "accepted_bytes": accepted_bytes,
        "destination": str(DEST),
        "old_saved_sha256": old_sha,
        "old_saved_bytes": old_bytes,
        "old_saved_mode": format(old_mode, "06o"),
        "new_saved_sha256": new_sha,
        "new_saved_bytes": new_bytes,
        "new_saved_mode": format(new_mode, "06o"),
        "exact_bytes_copied": new_sha == accepted_sha and new_bytes == accepted_bytes,
        "destination_mode_preserved": new_mode == old_mode,
        "source_status_before": status_before,
        "source_status_after": status_after,
        "copied_utc": datetime.now(timezone.utc).isoformat(),
        "scope": "one authorized path only; commit not yet created",
    }
    EVIDENCE.write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
