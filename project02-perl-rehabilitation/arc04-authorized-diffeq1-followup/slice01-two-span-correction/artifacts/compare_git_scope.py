#!/usr/bin/env python3
"""Bind all tracked paths and selected production populations from 4b to Arc4."""
from __future__ import annotations

import hashlib
import json
from pathlib import Path
import subprocess

SOURCE = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x")
BASE = "4b51208eea7a47f1772775b5aab9b857270cac08"
HEAD = "f213c60b304c3ef799f6cd1a566a82df3fa8996a"
HERE = Path(__file__).resolve().parent
ARC3 = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc03-unix-only-workflow/slice01-retire-windows-launchers/artifacts/actual-mac-build/source-preservation-summary.json")


def tree(rev: str) -> dict[str, dict]:
    raw = subprocess.check_output(["git", "ls-tree", "-rz", "--full-tree", rev], cwd=SOURCE)
    result = {}
    for record in raw.split(b"\0"):
        if not record:
            continue
        meta, path = record.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        result[path.decode("utf-8", "surrogateescape")] = {"mode": mode, "kind": kind, "oid": oid}
    return result


def sha(path: Path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main() -> int:
    old, new = tree(BASE), tree(HEAD)
    changed = [{"path": p, "before": old.get(p), "after": new.get(p)}
               for p in sorted(set(old) | set(new)) if old.get(p) != new.get(p)]
    m_paths = sorted(p for p in set(old) | set(new) if p.lower().endswith(".m"))
    asset_exts = (".pdf", ".png", ".jpg", ".jpeg", ".eps", ".tif", ".tiff", ".gif")
    asset_paths = sorted(p for p in set(old) | set(new)
                         if p.startswith(("Problems/", "ProblemsNew/")) and p.lower().endswith(asset_exts))
    all_m_equal = all(old.get(p) == new.get(p) for p in m_paths)
    all_asset_equal = all(old.get(p) == new.get(p) for p in asset_paths)
    previous = json.loads(ARC3.read_text(encoding="utf-8"))
    groups = previous["preservation_groups"]
    selected_assets_count = groups["selected_assets_439"]
    selected_tex_count = groups["selected_teaching_tex_365"]
    canonical_export_count = groups["canonical_export_sources_40"]
    saved_products = [
        "archive/Archive.pdf", "archive/Archive.tex", "archive/inventory.json",
        "archivenew/ArchiveNew.pdf", "archivenew/ArchiveNew.tex", "archivenew/inventory.json",
    ]
    saved = {p: {"mode": old[p]["mode"], "blob": old[p]["oid"], "unchanged": old.get(p) == new.get(p)} for p in saved_products}
    git_delta = subprocess.check_output(["git", "diff", "--name-status", BASE, HEAD], cwd=SOURCE, text=True).splitlines()
    status = subprocess.check_output(["git", "status", "--porcelain=v1"], cwd=SOURCE, text=True)
    report = {
        "baseline": BASE,
        "candidate": HEAD,
        "tracked_entries_baseline": len(old),
        "tracked_entries_candidate": len(new),
        "tree_changes": changed,
        "git_name_status": git_delta,
        "exact_expected_delta": [
            "M\tProblems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex",
            "A\tdocs/changes/2026-11-05-diffeq1-corrections.md",
        ] == git_delta,
        "unmodified_tree_entries": sum(old.get(p) == new.get(p) for p in set(old) & set(new)),
        "all_140_tracked_M_scripts": {"count": len(m_paths), "all_path_mode_blob_equal": all_m_equal},
        "all_tracked_collection_figure_assets": {"count": len(asset_paths), "all_path_mode_blob_equal": all_asset_equal},
        "previously_reconciled_selected_populations": {
            "selected_teaching_tex": selected_tex_count,
            "selected_assets": selected_assets_count,
            "canonical_export_sources": canonical_export_count,
            "basis": "Accepted Arc3 exact tree comparison at 4b; current full Git tree delta lists only the authorized TeX source modification and new canonical addendum, so every other tracked path/mode/blob remains identical."
        },
        "saved_products": saved,
        "worktree_porcelain": status,
        "status": "PASS" if len(changed) == 2 and all_m_equal and all_asset_equal and all(x["unchanged"] for x in saved.values()) and not status else "FAIL",
    }
    out = HERE / "source-tree-comparison.json"
    out.write_text(json.dumps(report, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps(report, indent=2, ensure_ascii=False))
    return 0 if report["status"] == "PASS" else 1


if __name__ == "__main__":
    raise SystemExit(main())
