#!/usr/bin/env python3
"""Run the assigned parse-only census against a committed Problemarium tree."""
from __future__ import annotations

import argparse
import hashlib
import importlib.util
import json
import os
from pathlib import Path
import stat
import subprocess
import sys

sys.dont_write_bytecode = True


def digest(path: Path) -> str:
    h = hashlib.sha256()
    with path.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            h.update(block)
    return h.hexdigest()


def snapshot(paths: list[str], source: Path) -> list[dict]:
    result = []
    for name in paths:
        path = source / name
        st = path.stat()
        result.append({"path": name, "sha256": digest(path), "bytes": st.st_size,
                       "mode": stat.S_IMODE(st.st_mode)})
    return result


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--source", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--octave", default="/opt/homebrew/bin/octave-cli")
    parser.add_argument("--baseline", default="6ea89292546a5dc8bf4137fcce57c6aba9a8ec47")
    parser.add_argument("--phase-a-packet", type=Path, required=True)
    args = parser.parse_args()

    helper_path = args.source / "t/test_matlab_runtime.py"
    spec = importlib.util.spec_from_file_location("problemarium_matlab_runtime", helper_path)
    if spec is None or spec.loader is None:
        raise RuntimeError(f"cannot import existing helper: {helper_path}")
    helper = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(helper)

    source, out = helper.validate_workspace(args.source, args.output)
    if out.exists() and any(out.iterdir()):
        raise RuntimeError(f"output must be fresh and empty: {out}")
    out.mkdir(parents=True, exist_ok=True)
    (out / "command.json").write_text(json.dumps({
        "argv": [sys.executable, "-B", str(Path(__file__).resolve()),
                 "--source", str(source), "--output", str(out),
                 "--octave", args.octave, "--baseline", args.baseline,
                 "--phase-a-packet", str(args.phase_a_packet.resolve())],
        "cwd": str(source), "mode": "parse-only", "module_main_called": False,
        "numerical_model_runs": 0}, indent=2) + "\n", encoding="utf-8")

    version = subprocess.run([args.octave, "--version"], cwd=out, capture_output=True,
                             text=True, errors="replace", check=False)
    (out / "octave-version.stdout.txt").write_text(version.stdout, encoding="utf-8")
    (out / "octave-version.stderr.txt").write_text(version.stderr, encoding="utf-8")
    if version.returncode:
        raise RuntimeError(f"Octave --version failed ({version.returncode})")

    paths = helper.tracked_paths(source)
    inventory = helper.inventory(source, paths)
    suffixes = {".m", ".mnot", ".mfile", ".asv"}
    snapshot_paths = [p for p in paths if Path(p).suffix.lower() in suffixes]
    zip_paths = [p for p in paths if Path(p).suffix.lower() == ".zip"]
    before = snapshot(snapshot_paths + zip_paths, source)
    (out / "source-snapshot-before.json").write_text(
        json.dumps(before, indent=2) + "\n", encoding="utf-8")

    packet = json.loads(args.phase_a_packet.read_text(encoding="utf-8"))
    main_output = next(row for row in packet["outputs"] if row["name"] == "main")
    attachment_rows = main_output["attachments"]
    if len(attachment_rows) != 40:
        raise AssertionError(f"expected 40 frozen exports, got {len(attachment_rows)}")
    copy_checks = []
    for record in attachment_rows:
        src = source / record["source"]
        dst = source / record["destination"]
        source_hash = digest(src)
        destination_hash = digest(dst)
        if (source_hash != record["sha256"] or destination_hash != record["sha256"]
                or src.name != record["filename"] or dst.name != record["filename"]):
            raise AssertionError(f"nested export mismatch: {record['destination']}")
        copy_checks.append({"source": record["source"], "destination": record["destination"],
                            "filename": record["filename"], "role": record["role"],
                            "sha256": source_hash, "bytes": src.stat().st_size})

    ordinary = [p for p in paths if Path(p).suffix.lower() == ".m"]
    baseline_list = subprocess.check_output(
        ["git", "ls-tree", "-r", "-z", "--name-only", args.baseline], cwd=source)
    baseline_paths = [p.decode("utf-8", "surrogateescape")
                      for p in baseline_list.split(b"\0") if p]
    baseline_m = [p for p in baseline_paths if Path(p).suffix.lower() == ".m"]
    if len(baseline_m) != 100:
        raise AssertionError(f"expected 100 accepted baseline M paths, got {len(baseline_m)}")
    baseline_rows = []
    for name in baseline_m:
        old = subprocess.check_output(["git", "show", f"{args.baseline}:{name}"], cwd=source)
        current = (source / name).read_bytes()
        if old != current:
            raise AssertionError(f"original M source changed: {name}")
        baseline_rows.append({"path": name, "sha256": hashlib.sha256(old).hexdigest(),
                              "bytes": len(old)})
    unique_baseline = {row["sha256"] for row in baseline_rows}
    if len(ordinary) != 140 or inventory["unique_m_contents"] != 54 or len(unique_baseline) != 54:
        raise AssertionError({"ordinary": len(ordinary), "unique_current": inventory["unique_m_contents"],
                              "unique_baseline": len(unique_baseline)})
    if len(inventory["alternate_paths"]) != 13 or len(inventory["zip_m_members"]) != 1:
        raise AssertionError({"alternates": len(inventory["alternate_paths"]),
                              "zip_members": len(inventory["zip_m_members"])})
    if "Old and Unused Files/Working Files/hw2_prob1.asv" not in inventory["asv_paths"]:
        raise AssertionError("the sole expected damaged autosave is absent from tracked inventory")

    scratch = out / "scratch"
    scratch.mkdir()
    records = helper.snapshot_inputs(source, scratch / "tracked", snapshot_paths)
    zip_records = helper.zip_member_records(source, scratch, paths)
    ordinary_records = [r for r in records if Path(r["path"]).suffix.lower() == ".m"]
    alternate_records = [r for r in records if Path(r["path"]).suffix.lower() in {".mnot", ".mfile", ".asv"}]
    parser_records = ordinary_records + alternate_records + zip_records
    if (len(ordinary_records), len(alternate_records), len(zip_records), len(parser_records)) != (140, 13, 1, 154):
        raise AssertionError((len(ordinary_records), len(alternate_records), len(zip_records), len(parser_records)))
    parsed = helper.octave_parse(args.octave, parser_records, out)
    damaged = "Old and Unused Files/Working Files/hw2_prob1.asv"
    failures = [r for r in parsed if not r["ok"]]
    ordinary_failures = [r for r in failures if Path(r["path"].split("::", 1)[0]).suffix.lower() == ".m"]
    unexpected = [r for r in failures if r not in ordinary_failures and r["path"] != damaged]
    expected = [r for r in failures if r["path"] == damaged]
    if ordinary_failures or unexpected or len(expected) != 1:
        raise AssertionError({"ordinary_failures": ordinary_failures, "unexpected": unexpected,
                              "expected_damaged_asv": expected})

    after = snapshot(snapshot_paths + zip_paths, source)
    (out / "source-snapshot-after.json").write_text(
        json.dumps(after, indent=2) + "\n", encoding="utf-8")
    if before != after:
        raise AssertionError("source .m/.mnot/.mfile/.asv/zip paths changed during parse-only census")

    report = {
        "runtime": args.octave,
        "version_stdout": version.stdout.splitlines()[:3],
        "helper": str(helper_path), "helper_sha256": digest(helper_path),
        "source": str(source), "source_head": subprocess.check_output(
            ["git", "rev-parse", "HEAD"], cwd=source, text=True).strip(),
        "source_population": inventory,
        "ordinary_m_paths": len(ordinary_records), "baseline_original_m_paths": len(baseline_m),
        "baseline_unique_m_contents": len(unique_baseline),
        "current_unique_m_contents": inventory["unique_m_contents"],
        "alternate_paths": len(alternate_records), "zip_m_members": len(zip_records),
        "parser_inputs": len(parser_records), "parser_successes": len(parsed) - len(failures),
        "expected_negative": expected, "all_other_parse_failures": [],
        "canonical_nested_exports": copy_checks,
        "source_snapshot_count_before_after": len(before),
        "source_unchanged": True, "population_models_executed": 0,
        "module_main_called": False, "evidence_directory": str(out),
    }
    (out / "census-summary.json").write_text(json.dumps(report, indent=2) + "\n", encoding="utf-8")
    print(json.dumps({k: report[k] for k in ["ordinary_m_paths", "baseline_original_m_paths",
        "baseline_unique_m_contents", "current_unique_m_contents", "alternate_paths",
        "zip_m_members", "parser_inputs", "parser_successes", "expected_negative",
        "source_snapshot_count_before_after", "source_unchanged", "population_models_executed",
        "evidence_directory"]}, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
