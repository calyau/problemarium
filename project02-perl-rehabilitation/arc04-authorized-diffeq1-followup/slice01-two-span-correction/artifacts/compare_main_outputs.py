#!/usr/bin/env python3
"""Compare the Arc4 generated main against the accepted 4b main outputs."""
from __future__ import annotations

import difflib
import hashlib
import json
import os
from pathlib import Path
import stat
import subprocess
import unicodedata

BASE_SOURCE = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/release-1.1.x")
OLD_OUTPUT = Path("/private/tmp/problemarium-arc3-mac-4b51208-run01/main-output")
NEW_OUTPUT = Path("/private/tmp/problemarium arc4 diffeq1 9bf7f13 main run01")
HERE = Path(__file__).resolve().parent / "actual-main-run"
OLD_PDF = BASE_SOURCE / "archive/Archive.pdf"
NEW_PDF = NEW_OUTPUT / "archive/Archive.pdf"
OLD_GENERATED = Path("/Users/oubiwann/lab/calyau/problemarium/.worktrees/planning/project02-perl-rehabilitation/arc03-unix-only-workflow/slice01-retire-windows-launchers/artifacts/actual-mac-build/main")
NEW_GENERATED = NEW_OUTPUT / "archive"


def digest(data: bytes) -> str:
    return hashlib.sha256(data).hexdigest()


def manifest(root: Path) -> dict[str, dict]:
    rows = {}
    for current, dirs, files in os.walk(root, followlinks=False):
        dirs.sort()
        files.sort()
        here = Path(current)
        for name in dirs + files:
            p = here / name
            rel = p.relative_to(root).as_posix()
            st = p.lstat()
            row = {"mode": oct(stat.S_IMODE(st.st_mode)), "size": st.st_size}
            if stat.S_ISLNK(st.st_mode):
                row.update(kind="symlink", target=os.readlink(p))
            elif stat.S_ISDIR(st.st_mode):
                row["kind"] = "directory"
            elif stat.S_ISREG(st.st_mode):
                row.update(kind="file", sha256=digest(p.read_bytes()))
            else:
                row["kind"] = "other"
            rows[rel] = row
    return dict(sorted(rows.items()))


def jload(path: Path):
    return json.loads(path.read_text(encoding="utf-8"))


def pdf_pages(path: Path):
    from pypdf import PdfReader
    reader = PdfReader(str(path))
    pages = [(p.extract_text() or "") for p in reader.pages]
    return reader, pages


def save_jsonl(path: Path, pages: list[str]):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for n, text in enumerate(pages, 1):
            f.write(json.dumps({"page": n, "text": text}, ensure_ascii=False) + "\n")


def main() -> int:
    HERE.mkdir(parents=True, exist_ok=True)
    old_tree = manifest(OLD_OUTPUT)
    new_tree = manifest(NEW_OUTPUT)
    (HERE / "accepted-main-output-tree.json").write_text(json.dumps(old_tree, indent=2, ensure_ascii=False) + "\n")
    (HERE / "new-main-output-tree.json").write_text(json.dumps(new_tree, indent=2, ensure_ascii=False) + "\n")
    all_rel = sorted(set(old_tree) | set(new_tree))
    tree_changes = []
    for rel in all_rel:
        if old_tree.get(rel) != new_tree.get(rel):
            tree_changes.append({"path": rel, "old": old_tree.get(rel), "new": new_tree.get(rel)})

    old_inv_path = BASE_SOURCE / "archive/inventory.json"
    new_inv_path = NEW_OUTPUT / "inventory.json"
    old_inv, new_inv = jload(old_inv_path), jload(new_inv_path)
    inventory_equal = old_inv == new_inv
    old_attach = {a["destination"]: a for a in old_inv["attachments"]}
    new_attach = {a["destination"]: a for a in new_inv["attachments"]}
    attachment_rows = []
    for dest in sorted(set(old_attach) | set(new_attach)):
        old_rec, new_rec = old_attach.get(dest), new_attach.get(dest)
        old_file = OLD_OUTPUT / dest if old_rec else None
        new_file = NEW_OUTPUT / dest if new_rec else None
        old_sha = digest(old_file.read_bytes()) if old_file and old_file.is_file() else None
        new_sha = digest(new_file.read_bytes()) if new_file and new_file.is_file() else None
        attachment_rows.append({
            "destination": dest,
            "old_filename": old_rec.get("filename") if old_rec else None,
            "new_filename": new_rec.get("filename") if new_rec else None,
            "old_role": old_rec.get("role") if old_rec else None,
            "new_role": new_rec.get("role") if new_rec else None,
            "inventory_hash": new_rec.get("sha256") if new_rec else None,
            "old_file_sha256": old_sha,
            "new_file_sha256": new_sha,
            "same_bytes": old_sha == new_sha,
            "record_equal": old_rec == new_rec,
        })
    (HERE / "attachment-comparison.json").write_text(json.dumps(attachment_rows, indent=2, ensure_ascii=False) + "\n")

    inventory = {
        "semantic_equal": inventory_equal,
        "old_sha256": digest(old_inv_path.read_bytes()),
        "new_sha256": digest(new_inv_path.read_bytes()),
        "problems": new_inv["problems"],
        "topics": new_inv["topics"],
        "inputs": len(new_inv["inputs"]),
        "attachments": len(new_inv["attachments"]),
        "attachment_records_equal": all(r["record_equal"] for r in attachment_rows),
        "attachment_files_equal": all(r["same_bytes"] for r in attachment_rows),
    }

    old_pages_reader, old_pages = pdf_pages(OLD_PDF)
    new_pages_reader, new_pages = pdf_pages(NEW_PDF)
    save_jsonl(HERE / "accepted-main-pages.jsonl", old_pages)
    save_jsonl(HERE / "new-main-pages.jsonl", new_pages)
    page_count_equal = len(old_pages) == len(new_pages)
    page_diffs = []
    for n, (old, new) in enumerate(zip(old_pages, new_pages), 1):
        if old != new:
            page_diffs.append({
                "physical_page": n,
                "old_sha256": digest(old.encode("utf-8")),
                "new_sha256": digest(new.encode("utf-8")),
                "old_text": old,
                "new_text": new,
                "unified_diff": "".join(difflib.unified_diff(old.splitlines(True), new.splitlines(True), fromfile=f"old-page-{n}", tofile=f"new-page-{n}")),
            })
    (HERE / "page-text-differences.json").write_text(json.dumps(page_diffs, indent=2, ensure_ascii=False) + "\n")

    def page_annots(reader, pages, wanted):
        out = []
        for n in wanted:
            if n > len(pages):
                out.append({"physical_page": n, "error": "outside page count"})
                continue
            found = []
            page = reader.pages[n-1]
            for item in page.get("/Annots", []):
                annot = item.get_object()
                action = annot.get("/A")
                if action:
                    action = action.get_object()
                    uri = action.get("/URI")
                    if uri is not None:
                        found.append({"uri": str(uri), "subtype": str(action.get("/S"))})
            out.append({"physical_page": n, "actions": found, "text_sha256": digest(pages[n-1].encode("utf-8")), "text": pages[n-1]})
        return out

    page_ids = [427, 428, 429, 430]
    pages_focus = {
        "old": page_annots(old_pages_reader, old_pages, page_ids),
        "new": page_annots(new_pages_reader, new_pages, page_ids),
    }
    import unicodedata
    old_427 = unicodedata.normalize("NFKC", old_pages[426]) if len(old_pages) >= 427 else ""
    new_427 = unicodedata.normalize("NFKC", new_pages[426]) if len(new_pages) >= 427 else ""
    old_diff2_pages = [n for n, text in enumerate(old_pages, 1) if "diff2sol.m" in unicodedata.normalize("NFKC", text)]
    new_diff2_pages = [n for n, text in enumerate(new_pages, 1) if "diff2sol.m" in unicodedata.normalize("NFKC", text)]
    targeted_filename = {
        "normalization_scope": "NFKC applied only for targeted filename assertions; complete raw page text remains preserved and compared without normalization",
        "old_page_427_contains_diff2sol_m": "diff2sol.m" in old_427,
        "new_page_427_contains_diffplot1sol_m": "diffplot1sol.m" in new_427,
        "new_page_427_still_contains_diff2sol_m": "diff2sol.m" in new_427,
        "old_diff2sol_m_occurrence_pages": old_diff2_pages,
        "new_diff2sol_m_occurrence_pages": new_diff2_pages,
        "legitimate_diff2sol_m_outside_changed_page_retained": [n for n in new_diff2_pages if n != 427],
        "old_page_430_raw_unchanged": len(old_pages) >= 430 and len(new_pages) >= 430 and old_pages[429] == new_pages[429],
    }
    (HERE / "affected-pages-427-430.json").write_text(json.dumps(pages_focus, indent=2, ensure_ascii=False) + "\n")

    # Preserve whole-book Poppler text with no normalization and its raw diff.
    old_txt = HERE / "accepted-main-layout.txt"
    new_txt = HERE / "new-main-layout.txt"
    for src, dest in ((OLD_PDF, old_txt), (NEW_PDF, new_txt)):
        p = subprocess.run(["/opt/homebrew/bin/pdftotext", "-layout", "-enc", "UTF-8", str(src), str(dest)], stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=False)
        if p.returncode:
            raise SystemExit(f"pdftotext failed for {src}: {p.stderr.decode('utf-8','replace')}")
    old_raw, new_raw = old_txt.read_text(encoding="utf-8"), new_txt.read_text(encoding="utf-8")
    (HERE / "whole-book-layout.diff").write_text("".join(difflib.unified_diff(old_raw.splitlines(True), new_raw.splitlines(True), fromfile="accepted-main-layout", tofile="new-main-layout")), encoding="utf-8")

    # Compare generated drivers and preserved TeX bookkeeping/output contracts.
    driver = {
        "accepted_generated_sha256": digest((OLD_GENERATED / "Archive.tex").read_bytes()),
        "new_generated_sha256": digest((NEW_GENERATED / "Archive.tex").read_bytes()),
        "accepted_saved_sha256": digest((BASE_SOURCE / "archive/Archive.tex").read_bytes()),
        "generated_driver_bytes_equal": (OLD_GENERATED / "Archive.tex").read_bytes() == (NEW_GENERATED / "Archive.tex").read_bytes(),
        "saved_driver_unchanged_from_baseline_commit": subprocess.run(["git", "diff", "--quiet", "4b51208eea7a47f1772775b5aab9b857270cac08", "HEAD", "--", "archive/Archive.tex"], cwd=BASE_SOURCE, stderr=subprocess.DEVNULL, check=False).returncode == 0,
    }
    driver_diff = difflib.unified_diff(
        (OLD_GENERATED / "Archive.tex").read_text(encoding="utf-8").splitlines(True),
        (NEW_GENERATED / "Archive.tex").read_text(encoding="utf-8").splitlines(True),
        fromfile="accepted-generated-Archive.tex", tofile="new-generated-Archive.tex")
    (HERE / "generated-driver.diff").write_text("".join(driver_diff), encoding="utf-8")

    equality_files = {}
    for name in ("Archive.aux", "Archive.out", "Archive.toc", "figure-geometry.tsv", "pdflatex-pass-1.log", "pdflatex-pass-2.log", "pdflatex-pass-3.log"):
        old_p, new_p = OLD_GENERATED / name, NEW_GENERATED / name
        if old_p.is_file() and new_p.is_file():
            old_b, new_b = old_p.read_bytes(), new_p.read_bytes()
            equality_files[name] = {"equal": old_b == new_b, "old_sha256": digest(old_b), "new_sha256": digest(new_b), "old_bytes": len(old_b), "new_bytes": len(new_b)}

    log_names = ["Archive.log", "pdflatex-pass-1.log", "pdflatex-pass-2.log", "pdflatex-pass-3.log"]
    log_diagnostics = {}
    for name in log_names:
        p = NEW_GENERATED / name
        if p.is_file():
            text = p.read_text(encoding="utf-8", errors="replace")
            log_diagnostics[name] = {
                "sha256": digest(p.read_bytes()),
                "undefined_reference_lines": [line for line in text.splitlines() if "undefined references" in line.lower() or "undefined reference" in line.lower()],
                "duplicate_label_lines": [line for line in text.splitlines() if "multiply defined" in line.lower() or "duplicate destination" in line.lower()],
            }

    git_changes = subprocess.check_output(["git", "diff", "--name-status", "4b51208eea7a47f1772775b5aab9b857270cac08", "HEAD"], cwd=BASE_SOURCE, text=True).splitlines()
    summary = {
        "baseline_source_pin": "4b51208eea7a47f1772775b5aab9b857270cac08",
        "candidate_source_pin": "f213c60b304c3ef799f6cd1a566a82df3fa8996a",
        "source_changes_since_baseline": git_changes,
        "old_pdf": {"path": str(OLD_PDF), "sha256": digest(OLD_PDF.read_bytes()), "bytes": OLD_PDF.stat().st_size, "pages": len(old_pages)},
        "new_pdf": {"path": str(NEW_PDF), "sha256": digest(NEW_PDF.read_bytes()), "bytes": NEW_PDF.stat().st_size, "pages": len(new_pages)},
        "page_count_equal": page_count_equal,
        "raw_extracted_page_text_equal_count": sum(a == b for a, b in zip(old_pages, new_pages)),
        "raw_extracted_page_text_changed_pages": [p["physical_page"] for p in page_diffs],
        "page_text_differences_file": "page-text-differences.json",
        "full_raw_page_text_files": ["accepted-main-pages.jsonl", "new-main-pages.jsonl"],
        "targeted_filename_assertion": targeted_filename,
        "affected_pages_file": "affected-pages-427-430.json",
        "whole_book_raw_layout_text": {"old_sha256": digest(old_raw.encode()), "new_sha256": digest(new_raw.encode()), "equal": old_raw == new_raw, "diff_file": "whole-book-layout.diff"},
        "output_path_set_equal": set(old_tree) == set(new_tree),
        "output_changed_paths": tree_changes,
        "inventory": inventory,
        "attachment_rows": len(attachment_rows),
        "attachments_all_bytes_and_records_equal": all(r["same_bytes"] and r["record_equal"] for r in attachment_rows),
        "generated_driver": driver,
        "bookkeeping_file_comparisons": equality_files,
        "new_final_log_diagnostics": log_diagnostics,
        "interpretation": "This is doer comparison evidence. PDF/output acceptance and affected-page review remain with root and fresh reviewer; no saved PDF was copied.",
    }
    (HERE / "comparison-summary.json").write_text(json.dumps(summary, indent=2, ensure_ascii=False) + "\n")
    print(json.dumps(summary, indent=2, ensure_ascii=False))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
