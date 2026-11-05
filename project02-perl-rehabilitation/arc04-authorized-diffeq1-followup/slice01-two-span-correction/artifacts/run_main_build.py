#!/usr/bin/env python3
"""Run the authorized Arc4 main-only public build and bind source snapshots."""
from __future__ import annotations

import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import time
from datetime import datetime, timezone

SOURCE = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x")
EVIDENCE = Path(__file__).resolve().parent / "actual-main-run"
OUTPUT = Path("/private/tmp/problemarium arc4 diffeq1 9bf7f13 main run01")
PERL = "/opt/homebrew/bin/perl"
PDFLATEX = "/Library/TeX/texbin/pdflatex"


def sha(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def snapshot(root: Path) -> dict:
    rows = []
    for current, dirs, files in os.walk(root, followlinks=False):
        dirs.sort()
        files.sort()
        here = Path(current)
        for name in dirs + files:
            path = here / name
            rel = path.relative_to(root).as_posix()
            st = path.lstat()
            row = {"path": rel, "mode": oct(stat.S_IMODE(st.st_mode)), "size": st.st_size}
            if stat.S_ISLNK(st.st_mode):
                row.update(kind="symlink", target=os.readlink(path))
            elif stat.S_ISDIR(st.st_mode):
                row["kind"] = "directory"
            elif stat.S_ISREG(st.st_mode):
                row.update(kind="file", sha256=sha(path.read_bytes()))
            else:
                row["kind"] = "other"
            rows.append(row)
    rows.sort(key=lambda r: r["path"])
    encoded = json.dumps(rows, ensure_ascii=False, sort_keys=True, separators=(",", ":")).encode()
    return {"root": str(root), "entries": rows, "entry_count": len(rows), "sha256": sha(encoded)}


def version(argv: list[str]) -> str:
    p = subprocess.run(argv, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, check=False)
    return p.stdout.decode("utf-8", "replace")


def main() -> int:
    if OUTPUT.exists():
        raise SystemExit(f"refusing existing output path: {OUTPUT}")
    if not SOURCE.is_dir():
        raise SystemExit(f"source missing: {SOURCE}")
    EVIDENCE.mkdir(parents=True, exist_ok=False)
    (OUTPUT.parent).mkdir(parents=True, exist_ok=True)

    versions = {
        "perl": version([PERL, "-V:version"]),
        "pdflatex": version([PDFLATEX, "--version"]),
        "pdfinfo": version(["/opt/homebrew/bin/pdfinfo", "-v"]),
    }
    (EVIDENCE / "versions.json").write_text(json.dumps(versions, indent=2) + "\n")

    before = snapshot(SOURCE)
    (EVIDENCE / "source-before.json").write_text(json.dumps(before, indent=2, ensure_ascii=False) + "\n")
    argv = [PERL, "Archive.pl", "--output", str(OUTPUT), "--pdflatex", PDFLATEX]
    env = os.environ.copy()
    env["texmf_casefold_search"] = "0"
    started = datetime.now(timezone.utc).isoformat()
    t0 = time.monotonic()
    result = subprocess.run(argv, cwd=SOURCE, env=env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, timeout=600)
    elapsed = time.monotonic() - t0
    (EVIDENCE / "public-main.stdout.bin").write_bytes(result.stdout)
    (EVIDENCE / "public-main.stderr.bin").write_bytes(result.stderr)
    after = snapshot(SOURCE)
    (EVIDENCE / "source-after.json").write_text(json.dumps(after, indent=2, ensure_ascii=False) + "\n")

    pdf = OUTPUT / "archive" / "Archive.pdf"
    output_files = snapshot(OUTPUT) if OUTPUT.exists() else {"root": str(OUTPUT), "entries": [], "entry_count": 0}
    (EVIDENCE / "output-tree.json").write_text(json.dumps(output_files, indent=2, ensure_ascii=False) + "\n")
    pdf_info = None
    if pdf.is_file():
        p = subprocess.run(["/opt/homebrew/bin/pdfinfo", str(pdf)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        pdf_info = {"exit_code": p.returncode, "stdout": p.stdout.decode("utf-8", "replace"), "stderr": p.stderr.decode("utf-8", "replace")}
    summary = {
        "source_head": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip(),
        "source_status": subprocess.check_output(["git", "status", "--porcelain=v1"], cwd=SOURCE, text=True),
        "source": str(SOURCE),
        "output": str(OUTPUT),
        "evidence": str(EVIDENCE),
        "argv": argv,
        "environment": {"texmf_casefold_search": env["texmf_casefold_search"]},
        "started_utc": started,
        "elapsed_seconds": round(elapsed, 3),
        "exit_code": result.returncode,
        "stdout_bytes": len(result.stdout),
        "stdout_sha256": sha(result.stdout),
        "stderr_bytes": len(result.stderr),
        "stderr_sha256": sha(result.stderr),
        "versions": versions,
        "source_before_sha256": before["sha256"],
        "source_after_sha256": after["sha256"],
        "source_snapshots_equal": before == after,
        "source_before_entry_count": before["entry_count"],
        "source_after_entry_count": after["entry_count"],
        "output_entry_count": output_files["entry_count"],
        "pdf": str(pdf),
        "pdf_sha256": sha(pdf.read_bytes()) if pdf.is_file() else None,
        "pdf_bytes": pdf.stat().st_size if pdf.is_file() else None,
        "pdfinfo": pdf_info,
    }
    (EVIDENCE / "run-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return result.returncode


if __name__ == "__main__":
    raise SystemExit(main())
