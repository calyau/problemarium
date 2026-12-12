#!/usr/bin/env python3
"""Independent actual-CLI parent-retarget lifecycle probe; no PDF acceptance."""
import argparse
import hashlib
import json
import os
from pathlib import Path
import shutil
import stat
import subprocess
import time


def census(root):
    rows = {}
    def visit(path):
        info = path.lstat()
        rel = str(path.relative_to(root))
        row = {"mode": stat.S_IMODE(info.st_mode), "mtime_ns": info.st_mtime_ns}
        if stat.S_ISDIR(info.st_mode):
            row["kind"] = "directory"
            rows[rel] = row
            for child in sorted(path.iterdir(), key=lambda x: os.fsencode(x.name)):
                visit(child)
        elif stat.S_ISREG(info.st_mode):
            row.update(kind="file", size=info.st_size,
                       sha256=hashlib.sha256(path.read_bytes()).hexdigest())
            rows[rel] = row
        elif stat.S_ISLNK(info.st_mode):
            row.update(kind="symlink", target=os.readlink(path))
            rows[rel] = row
        else:
            row["kind"] = "other"
            rows[rel] = row
    visit(root)
    return rows


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--binary", required=True, type=Path)
    parser.add_argument("--fixture-root", required=True, type=Path)
    parser.add_argument("--workdir", required=True, type=Path)
    parser.add_argument("--phase", required=True, choices=["version", "pass"])
    args = parser.parse_args()
    binary = args.binary.resolve(strict=True)
    root = args.workdir.absolute()
    root.mkdir(parents=False, exist_ok=False)
    source = root / "source"
    shutil.copytree(args.fixture_root, source)
    parent = root / "parent"
    parent.mkdir()
    moved = root / "original-parent"
    control = root / "control"
    control.mkdir()
    engine = control / "pdflatex"
    engine.write_text("#!/usr/bin/env python3\n" +
        "import os,sys,time\nfrom pathlib import Path\n" +
        "control=Path(" + repr(str(control)) + ")\n" +
        "phase=" + repr(args.phase) + "\n" +
        "def barrier():\n" +
        " (control/'ready').write_text(str(os.getpid()))\n" +
        " deadline=time.monotonic()+20\n" +
        " while not (control/'release').exists():\n" +
        "  if time.monotonic()>deadline:sys.exit(97)\n" +
        "  time.sleep(.01)\n" +
        "if '--version' in sys.argv:\n" +
        " if phase=='version':barrier()\n" +
        " print('pdfTeX parent-retarget lifecycle fixture');sys.exit(0)\n" +
        "Path('Archive.pdf').write_bytes(b'nonempty lifecycle fixture; not a real PDF')\n" +
        "Path('builder-wrote-here.txt').write_text(os.getcwd())\n" +
        "if phase=='pass' and not (control/'ready').exists():barrier()\n")
    engine.chmod(0o755)
    command = [str(binary), "--format=json", "build", "--source-root", str(source),
               "--output", str(parent / "completed"), "--pdflatex", str(engine)]
    environment = {k: v for k, v in os.environ.items() if not k.startswith("PROBLEMARIUM_")}
    process = subprocess.Popen(command, stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                               env=environment, start_new_session=True)
    deadline = time.monotonic() + 15
    while not (control / "ready").exists():
        if process.poll() is not None or time.monotonic() > deadline:
            process.terminate()
            out, err = process.communicate(timeout=25)
            raise RuntimeError("renderer barrier not reached: " + repr((out, err)))
        time.sleep(.01)
    stages = list(parent.glob(".problemarium-build-*"))
    if len(stages) != 1:
        (control / "release").touch()
        process.terminate()
        process.communicate(timeout=25)
        raise RuntimeError("expected exactly one real private stage")
    stage_name = stages[0].name
    parent.rename(moved)
    parent.symlink_to(source, target_is_directory=True)
    shutil.copytree(moved / stage_name, source / stage_name)
    before = census(source)
    (control / "release").touch()
    out, err = process.communicate(timeout=25)
    after = census(source)
    changed = sorted(key for key in before.keys() | after.keys()
                     if before.get(key) != after.get(key))
    document = json.loads(out)
    retained = document.get("retained_stage")
    actual_stage = moved / stage_name
    retained_matches = bool(retained) and Path(retained).exists() and (
        Path(retained).resolve() == actual_stage.resolve()) and (
        Path(retained).stat().st_dev, Path(retained).stat().st_ino) == (
        actual_stage.stat().st_dev, actual_stage.stat().st_ino)
    checks = {
        "replacement_source_unchanged_after_attacker_preparation": not changed,
        "nonzero_error": process.returncode != 0 and document.get("outcome") == "error",
        "no_destination_published": not (moved / "completed").exists() and
                                    not (source / "completed").exists(),
        "verified_retained_path_names_real_moved_stage": retained_matches,
        "failure_claims_no_artifacts": document.get("artifacts") == [],
    }
    result = {
        "purpose": __doc__, "phase": args.phase, "command": command,
        "binary_sha256": hashlib.sha256(binary.read_bytes()).hexdigest(),
        "exit": process.returncode, "stdout": out.decode("utf8"),
        "stderr": err.decode("utf8"), "changed_source_entries": changed,
        "actual_moved_stage": str(actual_stage), "retained_stage": retained,
        "checks": checks, "pass": all(checks.values()),
        "limits": "Configured renderer is only a lifecycle oracle; no real-PDF correctness claim.",
    }
    (root / "result.json").write_text(json.dumps(result, indent=2) + "\n")
    print(json.dumps(result, indent=2))
    return 0 if result["pass"] else 1


if __name__ == "__main__":
    raise SystemExit(main())
