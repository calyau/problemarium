#!/usr/bin/env python3
"""Verify final Arc4 three-path source delta and 46-product preservation."""
from __future__ import annotations

import hashlib
import json
import subprocess
from pathlib import Path
import stat

SOURCE = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x")
BASE = "4b51208eea7a47f1772775b5aab9b857270cac08"
TEACHING = "9bf7e13baa241b4285986c451e9d4c82296bf2eb"
PRODUCTION = "f213c60b304c3ef799f6cd1a566a82df3fa8996a"
PDF_COMMIT = "e91cebd0feb4504b55b1622f2eca928f01f034b1"
ARC3_PROOF = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc03-unix-only-workflow/slice01-retire-windows-launchers/artifacts/actual-mac-build/source-preservation-summary.json")
OUT_PDF = Path("/private/tmp/problemarium arc4 diffeq1 9bf7f13 main run01/archive/Archive.pdf")
EXPECTED_PDF_SHA = "1d7046fd7c9c3a7f241cb2588c72bd8acf157285440b8db1321e7fa9f38fc7af"
EXPECTED_PDF_BYTES = 13_153_930
HERE = Path(__file__).resolve().parent


def tree(rev: str) -> dict[str, dict]:
    raw = subprocess.check_output(["git", "ls-tree", "-rz", "--full-tree", rev], cwd=SOURCE)
    out = {}
    for row in raw.split(b"\0"):
        if not row:
            continue
        meta, raw_path = row.split(b"\t", 1)
        mode, kind, oid = meta.decode("ascii").split()
        out[raw_path.decode("utf-8", "surrogateescape")] = {"mode": mode, "kind": kind, "oid": oid}
    return out


def file_sha(p: Path) -> str:
    h = hashlib.sha256()
    with p.open("rb") as f:
        for chunk in iter(lambda: f.read(1024 * 1024), b""):
            h.update(chunk)
    return h.hexdigest()


def main() -> int:
    old, new = tree(BASE), tree("HEAD")
    paths = sorted(set(old) | set(new))
    changed = [{"path": p, "before": old.get(p), "after": new.get(p)} for p in paths if old.get(p) != new.get(p)]
    expected_changes = {
        "Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex",
        "docs/changes/2026-11-05-diffeq1-corrections.md",
        "archive/Archive.pdf",
    }
    change_paths = {row["path"] for row in changed}
    m_paths = sorted(p for p in paths if p.lower().endswith(".m"))
    asset_exts = (".pdf", ".png", ".jpg", ".jpeg", ".eps", ".tif", ".tiff", ".gif")
    asset_paths = sorted(p for p in paths if p.startswith(("Problems/", "ProblemsNew/")) and p.lower().endswith(asset_exts))
    arc3 = json.loads(ARC3_PROOF.read_text(encoding="utf-8"))
    product_records = arc3["product_worktree_records"]
    product_checks = []
    for rec in product_records:
        rel = rec["path"]
        path = SOURCE / rel
        blob = new[rel]
        current_sha = file_sha(path)
        current_mode = format(stat.S_IMODE(path.stat().st_mode), "04o")
        is_main = rel == "archive/Archive.pdf"
        product_checks.append({
            "path": rel,
            "was_main_pdf": is_main,
            "baseline_sha256": rec["sha256"],
            "current_sha256": current_sha,
            "expected_sha256": EXPECTED_PDF_SHA if is_main else rec["sha256"],
            "baseline_mode": rec["mode"],
            "current_mode": current_mode,
            "git_mode": blob["mode"],
            "git_blob": blob["oid"],
            "matches_contract": current_sha == (EXPECTED_PDF_SHA if is_main else rec["sha256"]) and current_mode == rec["mode"] and blob["mode"] == "100" + rec["mode"].lstrip("0"),
        })

    target = SOURCE / "Problems/10-Differential-Equations/001-diff-eq-1/diff-eq-1-solution.tex"
    output_hash = file_sha(OUT_PDF)
    status = subprocess.check_output(["git", "status", "--porcelain=v1"], cwd=SOURCE, text=True)
    payload = {
        "baseline": BASE,
        "teaching_commit": TEACHING,
        "production_pin": PRODUCTION,
        "saved_pdf_commit": PDF_COMMIT,
        "final_document_commit": subprocess.check_output(["git", "rev-parse", "HEAD"], cwd=SOURCE, text=True).strip(),
        "final_document_blob": new["docs/changes/2026-11-05-diffeq1-corrections.md"]["oid"],
        "final_addendum_sha256": file_sha(SOURCE / "docs/changes/2026-11-05-diffeq1-corrections.md"),
        "baseline_tracked_entries": len(old),
        "final_tracked_entries": len(new),
        "baseline_entries_unchanged": sum(old.get(p) == new.get(p) for p in set(old) & set(new)),
        "exact_three_changed_paths": change_paths == expected_changes,
        "changed_paths": changed,
        "all_140_M_files_identical": len(m_paths) == 140 and all(old.get(p) == new.get(p) for p in m_paths),
        "all_720_collection_figure_assets_identical": len(asset_paths) == 720 and all(old.get(p) == new.get(p) for p in asset_paths),
        "previously_reconciled_selected_assets": arc3["preservation_groups"]["selected_assets_439"],
        "previously_reconciled_selected_teaching_tex": arc3["preservation_groups"]["selected_teaching_tex_365"],
        "previously_reconciled_canonical_export_sources": arc3["preservation_groups"]["canonical_export_sources_40"],
        "saved_products_total": len(product_records),
        "saved_products_identical_except_main_pdf": sum(row["matches_contract"] for row in product_checks) == len(product_checks) and sum(row["was_main_pdf"] for row in product_checks) == 1,
        "saved_product_checks": product_checks,
        "current_main_pdf": {
            "path": str(SOURCE / "archive/Archive.pdf"),
            "sha256": file_sha(SOURCE / "archive/Archive.pdf"),
            "bytes": (SOURCE / "archive/Archive.pdf").stat().st_size,
            "mode": format(stat.S_IMODE((SOURCE / "archive/Archive.pdf").stat().st_mode), "04o"),
            "git_blob": new["archive/Archive.pdf"]["oid"],
            "matches_frozen_accepted_candidate": output_hash == EXPECTED_PDF_SHA == file_sha(SOURCE / "archive/Archive.pdf") and OUT_PDF.stat().st_size == EXPECTED_PDF_BYTES,
        },
        "unchanged_main_driver_inventory_staged_products": all(old.get(p) == new.get(p) for p in [
            "archive/Archive.tex", "archive/inventory.json", "archivenew/ArchiveNew.pdf", "archivenew/ArchiveNew.tex", "archivenew/inventory.json"]),
        "target_teaching_source_sha256": file_sha(target),
        "target_teaching_source_mode": format(stat.S_IMODE(target.stat().st_mode), "04o"),
        "source_worktree_status": status,
        "final_scope_status": "PASS" if change_paths == expected_changes and len(new) == len(old) + 1 and len(paths) and sum(row["matches_contract"] for row in product_checks) == len(product_checks) and len(product_checks) == 46 and len(m_paths) == 140 and len(asset_paths) == 720 and status == "" else "FAIL",
        "scope_note": "The 439 selected assets are the accepted Arc3 subset of all 720 tracked collection figure assets; all 720 remain blob-identical. The only of 46 accepted product paths intentionally changed here is archive/Archive.pdf.",
    }
    out = HERE / "source-tree-comparison-final.json"
    out.write_text(json.dumps(payload, indent=2, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in payload.items() if k != "saved_product_checks"}, indent=2, ensure_ascii=False))
    return 0 if payload["final_scope_status"] == "PASS" and payload["saved_products_identical_except_main_pdf"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
