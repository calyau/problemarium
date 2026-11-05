#!/usr/bin/env python3
"""Read-only committed-tree check; no source implementation or PDF acceptance."""
import argparse
import hashlib
import json
import subprocess
from pathlib import Path

parser = argparse.ArgumentParser()
parser.add_argument("repository")
parser.add_argument("pin")
parser.add_argument("--phase", choices=("baseline", "A", "B"), required=True)
parser.add_argument("--output", required=True)
args = parser.parse_args()
data = json.loads((Path(__file__).parents[1] / "source-readiness-and-allowlist.json").read_text())
base = data["source_pin"]

def git(*parts):
    return subprocess.check_output(["git", "-C", args.repository, *parts])

def tree(pin):
    result = {}
    for row in git("ls-tree", "-r", "-z", pin).split(b"\0"):
        if not row:
            continue
        head, path = row.split(b"\t", 1)
        mode, kind, oid = head.decode("ascii").split()
        result[path.decode("utf-8", "surrogateescape")] = (mode, kind, oid)
    return result

def blob(pin, path):
    return git("show", pin + ":" + path)

before, after = tree(base), tree(args.pin)
allowed = set(data["exact_allowed_source_paths"])
exports = {row["destination"] for row in data["export_map"]}
saved = {"archive/Archive.tex", "archive/Archive.pdf", "archive/inventory.json",
         "archivenew/ArchiveNew.tex", "archivenew/ArchiveNew.pdf", "archivenew/inventory.json"}
functional = allowed - exports - saved
assert len(allowed) == 59 and len(exports) == 40 and len(functional) == 13
changes = sorted(path for path in before.keys() | after.keys() if before.get(path) != after.get(path))
permitted = set() if args.phase == "baseline" else functional if args.phase == "A" else allowed
checks = []
def check(name, condition, detail=None):
    checks.append({"check": name, "pass": bool(condition), "detail": detail})

check("changed paths confined to phase allowlist", set(changes) <= permitted, changes)
check("no baseline payload deleted", before.keys() <= after.keys())
check("existing Git modes preserved", all(before[p][0:2] == after[p][0:2] for p in before.keys() & after.keys()))
urls = {
 "Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex":
   (b"../activlab/activlab.html", b"http://web.mit.edu/2.003/www/activlab/activlab.html"),
 "Problems/10-Differential-Equations/002-diff-eq-2/diff-eq-2-solution.tex":
   (b"../ActivLab/activlab.html", b"http://web.mit.edu/2.003/www/ActivLab/activlab.html"),
}
tex_bad = []
for path in data["selected_tex_paths"]:
    expected = blob(base, path)
    if path in urls and args.phase != "baseline":
        old, new = urls[path]
        assert expected.count(old) == 1, path
        expected = expected.replace(old, new)
    if path not in after or blob(args.pin, path) != expected:
        tex_bad.append(path)
check("365 selected TeX inputs preserve all bytes outside two URL spans", not tex_bad, tex_bad)
asset_bad = [p for p in data["selected_unique_asset_paths"] if before[p] != after.get(p)]
check("439 selected asset blobs and modes unchanged", not asset_bad, asset_bad)
source_bad, export_bad = [], []
for row in data["export_map"]:
    source = row["source"]
    raw = blob(args.pin, source)
    if after[source] != before[source] or hashlib.sha256(raw).hexdigest() != row["source_sha256"] or Path(source).name != row["leaf"]:
        source_bad.append(source)
    destination = row["destination"]
    if args.phase == "B" and (destination not in after or blob(args.pin, destination) != raw or Path(destination).name != row["leaf"]):
        export_bad.append(destination)
check("all 40 canonical export source blobs/modes/leaves/hashes unchanged", not source_bad, source_bad)
if args.phase == "B":
    check("all 40 published nested copies match canonical bytes and leaves", not export_bad, export_bad)
ordinary = [p for p in after if p.endswith(".m")]
unique = {after[p][2] for p in ordinary}
check("ordinary MATLAB population", len(ordinary) == (140 if args.phase == "B" else 100), {"paths": len(ordinary), "unique_contents": len(unique)})
check("54 unique ordinary MATLAB contents", len(unique) == 54)
protected = "24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0"
for ref in ("main", "1.0.0^{}"):
    check("protected ref " + ref, git("rev-parse", ref).decode().strip() == protected)
for path in (".mailmap", "docs/provenance/archive-manifest.json"):
    check("protected payload " + path, path in before and before[path] == after.get(path))
result = {"baseline": base, "pin": git("rev-parse", args.pin).decode().strip(), "phase": args.phase,
          "source_files": len(after), "changed_paths": changes, "checks": checks,
          "pass": all(c["pass"] for c in checks),
          "limits": "Committed-tree population/byte/mode checks only; not runtime, TeX, PDF, reference, viewer or layout acceptance."}
Path(args.output).write_text(json.dumps(result, indent=2) + "\n")
print(json.dumps({"pass": result["pass"], "checks": len(checks), "changed_paths": len(changes), "source_files": len(after)}))
raise SystemExit(0 if result["pass"] else 1)
