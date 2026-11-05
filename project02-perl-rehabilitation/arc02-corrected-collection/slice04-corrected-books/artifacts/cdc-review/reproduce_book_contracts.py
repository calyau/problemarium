#!/usr/bin/env python3
"""Isolated, public-command paired regression probe; writes only temp/outputs."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import tempfile

parser = argparse.ArgumentParser()
parser.add_argument("repository")
parser.add_argument("pin")
parser.add_argument("--output", required=True)
args = parser.parse_args()
output = Path(args.output)
output.parent.mkdir(parents=True, exist_ok=True)
pin = subprocess.check_output(["git", "-C", args.repository, "rev-parse", args.pin]).decode().strip()
base = Path(tempfile.mkdtemp(prefix="problemarium contract probe ", dir="/private/tmp"))
def blob(path):
    return subprocess.check_output(["git", "-C", args.repository, "show", pin + ":" + path])
def snapshot(root):
    return [{"path": str(p.relative_to(root)), "mode": stat.S_IMODE(p.stat().st_mode),
             "sha256": hashlib.sha256(p.read_bytes()).hexdigest()}
            for p in sorted(root.rglob("*")) if p.is_file()]
records = []
for kind in ("legacy-alias", "no-figures"):
    root, dest = base / kind / "source", base / kind / "output"
    for path in ("Archive.pl", "lib/Problemarium/Builder.pm", "archive/ArchiveHeader.tex", "archive/nosolution.tex"):
        target = root / path
        target.parent.mkdir(parents=True, exist_ok=True)
        target.write_bytes(blob(path))
    problem = root / "Problems/01-Topic/001-Alias"
    problem.mkdir(parents=True)
    if kind == "legacy-alias":
        body = r"""% Alias Fixture
Direct legacy alias: \ref{prob:Alias Fixture}. Legacy public resolver: \probref{Alias Fixture}.
\fig{asset}{width=1in}{Fixture graphic}
"""
        (problem / "asset.pdf").write_bytes(blob("Problems/01-1st-Order-Systems/001-First-Order/Amp-Time.pdf"))
    else:
        body = "% Figureless Fixture\nThis valid problem contains text and no figure.\n"
    (problem / "Alias.tex").write_text(body)
    before = snapshot(root)
    command = ["/opt/homebrew/bin/perl", str(root / "Archive.pl"), "--output", str(dest),
               "--pdflatex", "/Library/TeX/texbin/pdflatex"]
    run = subprocess.run(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                         env=dict(os.environ, texmf_casefold_search="0"))
    prefix = output.with_suffix("").name + "-" + kind
    for suffix, data in (("stdout", run.stdout), ("stderr", run.stderr)):
        (output.parent / (prefix + "." + suffix)).write_bytes(data)
    geometry = dest / "archive/figure-geometry.tsv"
    rows = geometry.read_text().splitlines() if geometry.exists() else None
    records.append({"case": kind, "command": command, "exit": run.returncode,
                    "output_published": dest.exists(), "source_snapshot_before": before,
                    "source_unchanged": before == snapshot(root), "fixture_body": body,
                    "geometry_lines": rows, "stderr": run.stderr.decode(errors="replace")})
result = {"pin": pin, "temporary_root": str(base), "cases": records,
          "pass": all(r["exit"] == 0 and r["output_published"] and r["source_unchanged"] for r in records)
                  and len(records[1]["geometry_lines"] or []) == 1,
          "limits": "Actual isolated public build regression proof, not full-corpus, layout, viewer or final book acceptance."}
output.write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"pin": pin, "pass": result["pass"], "cases": [{"case": r["case"], "exit": r["exit"], "source_unchanged": r["source_unchanged"]} for r in records]}))
raise SystemExit(0 if result["pass"] else 1)
