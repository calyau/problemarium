#!/usr/bin/env python3
"""Safely import or verify one surviving archive snapshot.

Timestamp ordering records surviving-file metadata; it does not recover earlier
versions or the original development history. Import only into a new destination.
"""
from __future__ import annotations

import argparse
import collections
import datetime
import hashlib
import json
import os
from pathlib import Path
import re
import shutil
import stat
import subprocess
import sys
import tempfile
from typing import Any

DAVID = "David Trumper <trumper@mit.edu>"
PENDING = "Problemarium archive import <archive-import@problemarium.invalid>"
GENERATED_FILES = (
    ".git",
    ".gitattributes",
    "README.md",
    "docs/provenance/archive-manifest.json",
    "docs/provenance/import_archive.py",
    "docs/provenance/IMPORT.md",
)


class ImportFailure(RuntimeError):
    """A checked preflight, import, or integrity failure."""


def fail(message: str) -> None:
    raise ImportFailure(message)


def git_path_bytes(relative_path: str) -> bytes:
    raw = os.fsencode(relative_path)
    if b"\0" in raw:
        fail(f"NUL byte in Git path: {relative_path!r}")
    if not raw or raw.startswith(b"/"):
        fail(f"noncanonical Git path: {relative_path!r}")
    parts = raw.split(b"/")
    if any(part in (b"", b".", b"..") for part in parts):
        fail(f"noncanonical Git path components: {relative_path!r}")
    if os.fsencode(os.fsdecode(raw)) != raw:
        fail(f"filesystem path does not round-trip: {relative_path!r}")
    return raw


def quote_git_path(relative_path: str) -> bytes:
    raw = git_path_bytes(relative_path)
    result = bytearray(b'"')
    for byte in raw:
        if byte == 0x22:
            result.extend(b'\\"')
        elif byte == 0x5C:
            result.extend(b"\\\\")
        elif byte < 0x20 or byte >= 0x7F:
            result.extend(f"\\{byte:03o}".encode("ascii"))
        else:
            result.append(byte)
    result.append(0x22)
    return bytes(result)


def run_git(args: list[str], *, cwd: Path, env: dict[str, str],
            input_bytes: bytes | None = None) -> subprocess.CompletedProcess[bytes]:
    try:
        return subprocess.run(["git", *args], cwd=cwd, env=env, input=input_bytes,
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE,
                              check=False)
    except OSError as exc:
        fail(f"cannot run git {' '.join(args)}: {exc}")


def checked_git(args: list[str], *, cwd: Path, env: dict[str, str],
                input_bytes: bytes | None = None) -> bytes:
    result = run_git(args, cwd=cwd, env=env, input_bytes=input_bytes)
    if result.returncode != 0:
        detail = result.stderr.decode("utf-8", "backslashreplace").strip()
        fail(f"git {' '.join(args)} failed with exit {result.returncode}: {detail}")
    return result.stdout


def safe_identity(source: Path, env: dict[str, str]) -> tuple[str, str]:
    name_result = run_git(["config", "--get", "user.name"], cwd=source, env=env)
    email_result = run_git(["config", "--get", "user.email"], cwd=source, env=env)
    name = env.get("GIT_COMMITTER_NAME") or (name_result.stdout.decode("utf-8", "strict").strip()
                                                if name_result.returncode == 0 else "")
    email = env.get("GIT_COMMITTER_EMAIL") or (email_result.stdout.decode("utf-8", "strict").strip()
                                                 if email_result.returncode == 0 else "")
    if not name or not email:
        fail("safe Git committer identity unavailable; configure user.name/user.email locally or GIT_COMMITTER_NAME/GIT_COMMITTER_EMAIL")
    result = run_git(["var", "GIT_COMMITTER_IDENT"], cwd=source, env=env)
    if result.returncode != 0:
        fail("safe Git committer identity unavailable; configure GIT_COMMITTER_NAME and GIT_COMMITTER_EMAIL")
    identity = result.stdout.decode("utf-8", "strict").strip()
    match = re.fullmatch(r"(.+?) <([^<>]+)> [0-9]+ [+-][0-9]{4}", identity)
    if match is None or "\n" in identity or "\r" in identity:
        fail("Git committer identity is malformed")
    reported_name, reported_email = match.groups()
    if (reported_name, reported_email) != (name, email):
        fail("Git committer identity does not match the explicitly configured name and email")
    if not name.strip() or not email or any(ch in name + email for ch in "\r\n<>"):
        fail("Git committer identity contains unsafe characters")
    return name, email


def is_tooling(relative_path: str) -> bool:
    path = Path(relative_path)
    return (path.parts[0] == "Documentation"
            or path.suffix.lower() in {".pl", ".bat", ".txt"}
            or path.name == "Icon\r")


def digest_file(path: Path) -> str:
    hasher = hashlib.sha256()
    try:
        with path.open("rb") as stream:
            for block in iter(lambda: stream.read(1024 * 1024), b""):
                hasher.update(block)
    except OSError as exc:
        fail(f"cannot read {path}: {exc}")
    return hasher.hexdigest()


def canonical_source(path_arg: str) -> Path:
    supplied = Path(path_arg)
    try:
        if supplied.is_symlink():
            fail(f"source root must not be a symlink: {supplied}")
        source = supplied.resolve(strict=True)
    except OSError as exc:
        fail(f"cannot resolve source root {supplied}: {exc}")
    if not source.is_dir():
        fail(f"source root is not a directory: {source}")
    return source


def source_snapshot(source: Path) -> tuple[list[dict[str, Any]], list[str]]:
    files: list[dict[str, Any]] = []
    directories: list[str] = []
    reserved = GENERATED_FILES
    def walk_error(exc: OSError) -> None:
        fail(f"cannot enumerate source directory {exc.filename!r}: {exc}")

    for current, dirnames, filenames in os.walk(source, topdown=True, onerror=walk_error,
                                                followlinks=False):
        current_path = Path(current)
        kept_dirs: list[str] = []
        for name in sorted(dirnames):
            path = current_path / name
            rel = path.relative_to(source).as_posix()
            try:
                mode = path.lstat().st_mode
            except OSError as exc:
                fail(f"cannot inspect source directory {rel!r}: {exc}")
            if stat.S_ISLNK(mode):
                fail(f"source contains symlink: {rel!r}")
            if not stat.S_ISDIR(mode):
                fail(f"source contains a non-directory at directory path: {rel!r}")
            for generated in reserved:
                if rel == generated or rel.startswith(generated + "/"):
                    fail(f"source path collides with generated import metadata: {rel!r} / {generated!r}")
            git_path_bytes(rel)
            directories.append(rel)
            kept_dirs.append(name)
        dirnames[:] = kept_dirs
        for name in sorted(filenames):
            path = current_path / name
            rel = path.relative_to(source).as_posix()
            git_path_bytes(rel)
            for generated in reserved:
                if (rel == generated or rel.startswith(generated + "/")
                        or generated.startswith(rel + "/")):
                    fail(f"source path collides with generated import metadata: {rel!r} / {generated!r}")
            try:
                info = path.lstat()
            except OSError as exc:
                fail(f"cannot inspect source file {rel!r}: {exc}")
            if stat.S_ISLNK(info.st_mode):
                fail(f"source contains symlink: {rel!r}")
            if not stat.S_ISREG(info.st_mode):
                fail(f"source contains a special file: {rel!r}")
            files.append({
                "path": rel,
                "size": info.st_size,
                "mtime_ns": info.st_mtime_ns,
                "birthtime": getattr(info, "st_birthtime", None),
                "mode": stat.S_IMODE(info.st_mode),
                "sha256": digest_file(path),
                "git_author": PENDING if is_tooling(rel) else DAVID,
            })
    files.sort(key=lambda entry: git_path_bytes(entry["path"]))
    directories.sort(key=lambda value: git_path_bytes(value))
    if not files:
        fail(f"source contains no regular files: {source}")
    return files, directories


def prepare(source_arg: str, destination_arg: str, env: dict[str, str]
            ) -> tuple[Path, Path, list[dict[str, Any]], list[str], str, str]:
    source = canonical_source(source_arg)
    destination_input = Path(destination_arg)
    parent_arg = destination_input.parent
    try:
        parent = parent_arg.resolve(strict=True)
    except OSError as exc:
        fail(f"destination parent must already exist: {parent_arg}: {exc}")
    if not parent.is_dir():
        fail(f"destination parent is not a directory: {parent}")
    destination = parent / destination_input.name
    if destination.exists() or destination.is_symlink():
        fail(f"refusing to overwrite existing destination: {destination}")
    try:
        destination.relative_to(source)
    except ValueError:
        pass
    else:
        fail(f"destination must be outside source: {destination}")
    try:
        source.relative_to(destination)
    except ValueError:
        pass
    else:
        fail(f"destination must not contain source: {destination}")
    files, directories = source_snapshot(source)
    git_path = shutil.which("git", path=env.get("PATH"))
    if git_path is None:
        fail("git executable is unavailable")
    name, email = safe_identity(source, env)
    return source, destination, files, directories, name, email


def verify_manifest(source: Path, destination: Path, env: dict[str, str]
                   ) -> dict[str, Any]:
    manifest_path = destination / "docs/provenance/archive-manifest.json"
    try:
        manifest_bytes = manifest_path.read_bytes()
        manifest = json.loads(manifest_bytes)
    except (OSError, UnicodeDecodeError, json.JSONDecodeError) as exc:
        fail(f"cannot read destination archive manifest {manifest_path}: {exc}")
    if not isinstance(manifest, dict) or not isinstance(manifest.get("files"), list):
        fail(f"invalid archive manifest structure: {manifest_path}")
    expected = manifest["files"]
    if manifest.get("source") != str(source):
        fail(f"archive manifest source mismatch: expected {str(source)!r}, got {manifest.get('source')!r}")
    expected_directories = manifest.get("directories")
    if not isinstance(expected_directories, list) or any(not isinstance(item, str) for item in expected_directories):
        fail(f"archive manifest has a malformed directory list: {manifest_path}")
    for rel in expected_directories:
        git_path_bytes(rel)
    expected_by_path: dict[str, dict[str, Any]] = {}
    for entry in expected:
        if not isinstance(entry, dict) or not isinstance(entry.get("path"), str):
            fail("archive manifest has a malformed file entry")
        rel = entry["path"]
        git_path_bytes(rel)
        if type(entry.get("size")) is not int or entry["size"] < 0:
            fail(f"archive manifest has an invalid size for {rel!r}")
        if type(entry.get("mtime_ns")) is not int:
            fail(f"archive manifest has an invalid nanosecond mtime for {rel!r}")
        if type(entry.get("mode")) is not int or not 0 <= entry["mode"] <= 0o7777:
            fail(f"archive manifest has an invalid permission mode for {rel!r}")
        if not isinstance(entry.get("sha256"), str) or re.fullmatch(r"[0-9a-f]{64}", entry["sha256"]) is None:
            fail(f"archive manifest has an invalid SHA-256 for {rel!r}")
        if rel in expected_by_path:
            fail(f"archive manifest repeats path: {rel!r}")
        expected_by_path[rel] = entry
    if type(manifest.get("file_count")) is not int or manifest["file_count"] != len(expected):
        fail(f"archive manifest file_count mismatch: expected {len(expected)}, got {manifest.get('file_count')!r}")
    expected_total_bytes = sum(entry["size"] for entry in expected)
    if type(manifest.get("total_bytes")) is not int or manifest["total_bytes"] != expected_total_bytes:
        fail(f"archive manifest total_bytes mismatch: expected {expected_total_bytes}, got {manifest.get('total_bytes')!r}")

    actual_source: list[str] = []
    actual_source_directories: list[str] = []
    actual_destination: list[str] = []
    actual_destination_directories: list[str] = []
    def source_walk_error(exc: OSError) -> None:
        fail(f"cannot enumerate source during verification at {exc.filename!r}: {exc}")

    for root, dirnames, filenames in os.walk(source, topdown=True, onerror=source_walk_error,
                                             followlinks=False):
        root_path = Path(root)
        for name in dirnames:
            path = root_path / name
            if path.is_symlink():
                fail(f"source verification found symlink: {path.relative_to(source).as_posix()!r}")
            actual_source_directories.append(path.relative_to(source).as_posix())
        for name in filenames:
            path = root_path / name
            rel = path.relative_to(source).as_posix()
            if path.is_symlink() or not path.is_file():
                fail(f"source verification found non-regular file: {rel!r}")
            actual_source.append(rel)
    def destination_walk_error(exc: OSError) -> None:
        fail(f"cannot enumerate destination during verification at {exc.filename!r}: {exc}")

    for root, dirnames, filenames in os.walk(destination, topdown=True,
                                             onerror=destination_walk_error, followlinks=False):
        root_path = Path(root)
        dirnames[:] = [name for name in dirnames if name != ".git"]
        for name in dirnames:
            path = root_path / name
            if path.is_symlink():
                fail(f"destination verification found symlink directory: {path.relative_to(destination).as_posix()!r}")
            actual_destination_directories.append(path.relative_to(destination).as_posix())
        for name in filenames:
            path = root_path / name
            if path.is_symlink() or not path.is_file():
                fail(f"destination verification found non-regular file: {path.relative_to(destination).as_posix()!r}")
            actual_destination.append(path.relative_to(destination).as_posix())
    if set(actual_source) != set(expected_by_path):
        missing = sorted(set(expected_by_path) - set(actual_source))
        extra = sorted(set(actual_source) - set(expected_by_path))
        fail(f"source population differs from manifest; missing={missing[:5]!r}, extra={extra[:5]!r}")
    if set(actual_source_directories) != set(expected_directories):
        missing = sorted(set(expected_directories) - set(actual_source_directories))
        extra = sorted(set(actual_source_directories) - set(expected_directories))
        fail(f"source directory population differs from manifest; missing={missing[:5]!r}, extra={extra[:5]!r}")
    expected_destination_directories = set(expected_directories) | {"docs", "docs/provenance"}
    if set(actual_destination_directories) != expected_destination_directories:
        missing = sorted(expected_destination_directories - set(actual_destination_directories))
        extra = sorted(set(actual_destination_directories) - expected_destination_directories)
        fail(f"destination directory population differs from manifest; missing={missing[:5]!r}, extra={extra[:5]!r}")
    actual_destination_set = set(actual_destination)
    for metadata in (".gitattributes", "README.md", "docs/provenance/archive-manifest.json",
                     "docs/provenance/import_archive.py", "docs/provenance/IMPORT.md"):
        if metadata not in actual_destination_set:
            fail(f"destination metadata is missing: {metadata}")
    for rel, entry in expected_by_path.items():
        source_path, target_path = source / rel, destination / rel
        try:
            source_info, target_info = source_path.stat(), target_path.stat()
        except OSError as exc:
            fail(f"cannot stat source or copied file {rel!r}: {exc}")
        expected_hash = entry.get("sha256")
        for label, path, info in (("source", source_path, source_info),
                                  ("copy", target_path, target_info)):
            if not path.is_file() or path.is_symlink():
                fail(f"{label} file is missing or not regular: {rel!r}")
            if info.st_size != entry.get("size"):
                fail(f"{label} size mismatch for {rel!r}: expected {entry.get('size')}, got {info.st_size}")
            if info.st_mtime_ns != entry.get("mtime_ns"):
                fail(f"{label} nanosecond mtime mismatch for {rel!r}")
            if stat.S_IMODE(info.st_mode) != entry.get("mode"):
                fail(f"{label} permission mode mismatch for {rel!r}")
            if digest_file(path) != expected_hash:
                fail(f"{label} SHA-256 mismatch for {rel!r}")
        if source_info.st_mtime_ns != target_info.st_mtime_ns:
            fail(f"source/copy mtime mismatch for {rel!r}")

    tree = checked_git(["ls-tree", "-r", "-z", "HEAD"], cwd=destination, env=env)
    git_entries: dict[str, tuple[str, str]] = {}
    for record in tree.split(b"\0"):
        if not record:
            continue
        try:
            metadata, raw_path = record.split(b"\t", 1)
            mode, object_type, oid = metadata.split(b" ", 2)
            rel = os.fsdecode(raw_path)
        except (ValueError, UnicodeError) as exc:
            fail(f"cannot decode git ls-tree record: {exc}")
        if git_path_bytes(rel) != raw_path:
            fail(f"Git path fails filesystem-byte round-trip: {rel!r}")
        if rel in git_entries:
            fail(f"Git tree repeats path: {rel!r}")
        git_entries[rel] = (mode.decode("ascii"), oid.decode("ascii"))
    cat_data: dict[str, bytes] = {}
    missing_git = sorted(set(expected_by_path) - set(git_entries))
    if missing_git:
        fail(f"committed Git tree is missing archive path: {missing_git[0]!r}")
    expected_tree = set(expected_by_path) | {
        ".gitattributes", "README.md", "docs/provenance/archive-manifest.json",
        "docs/provenance/import_archive.py", "docs/provenance/IMPORT.md",
    }
    if set(git_entries) != expected_tree:
        missing = sorted(expected_tree - set(git_entries))
        extra = sorted(set(git_entries) - expected_tree)
        fail(f"committed Git tree population differs from manifest; missing={missing[:5]!r}, extra={extra[:5]!r}")
    with tempfile.TemporaryFile() as stderr_file:
        try:
            process = subprocess.Popen(["git", "cat-file", "--batch"], cwd=destination,
                                       env=env, stdin=subprocess.PIPE, stdout=subprocess.PIPE,
                                       stderr=stderr_file)
        except OSError as exc:
            fail(f"cannot start git cat-file --batch: {exc}")
        if process.stdin is None or process.stdout is None:
            process.kill()
            process.wait()
            fail("git cat-file --batch did not provide its required input/output streams")

        def abort_cat_file(message: str) -> None:
            try:
                if process.poll() is None:
                    process.kill()
            except OSError:
                pass
            for stream in (process.stdin, process.stdout):
                try:
                    if stream is not None:
                        stream.close()
                except OSError:
                    pass
            try:
                process.wait()
            except OSError as exc:
                message += f"; cannot wait for git cat-file: {exc}"
            stderr_file.seek(0)
            stderr = stderr_file.read().decode("utf-8", "backslashreplace").strip()
            if stderr:
                message += f"; git cat-file stderr: {stderr}"
            fail(message)

        for rel, entry in expected_by_path.items():
            oid = git_entries[rel][1].encode("ascii")
            request = oid + b"\n"
            try:
                written = process.stdin.write(request)
                if written != len(request):
                    abort_cat_file(
                        f"git cat-file --batch accepted {written} of {len(request)} request bytes for {rel!r}")
                process.stdin.flush()
                header = process.stdout.readline()
            except (OSError, ValueError) as exc:
                abort_cat_file(f"git cat-file request/read failed for {rel!r}: {exc}")
            if not header.endswith(b"\n"):
                abort_cat_file(f"git cat-file returned an incomplete blob header for {rel!r}: {header!r}")
            parts = header[:-1].split(b" ")
            if len(parts) != 3 or parts[0] != oid or parts[1] != b"blob":
                abort_cat_file(f"git cat-file returned invalid blob header for {rel!r}: {header!r}")
            if re.fullmatch(rb"[0-9]+", parts[2]) is None:
                abort_cat_file(f"git cat-file returned invalid blob size for {rel!r}: {parts[2]!r}")
            size = int(parts[2])
            if size != entry["size"]:
                abort_cat_file(
                    f"git cat-file blob size mismatch for {rel!r}: expected {entry['size']}, got {size}")
            try:
                data = process.stdout.read(size)
                separator = process.stdout.read(1)
            except (OSError, ValueError) as exc:
                abort_cat_file(f"git cat-file blob read failed for {rel!r}: {exc}")
            if len(data) != size or separator != b"\n":
                abort_cat_file(f"git cat-file framing failure for {rel!r}")
            cat_data[rel] = data
        try:
            process.stdin.close()
            trailing = process.stdout.read()
            exit_code = process.wait()
        except (OSError, ValueError) as exc:
            abort_cat_file(f"git cat-file completion failed: {exc}")
        stderr_file.seek(0)
        stderr = stderr_file.read().decode("utf-8", "backslashreplace").strip()
    if exit_code != 0 or trailing:
        fail(f"git cat-file process/framing failed (exit {exit_code}): {stderr}")
    for rel, entry in expected_by_path.items():
        data = cat_data[rel]
        if hashlib.sha256(data).hexdigest() != entry.get("sha256"):
            fail(f"committed blob SHA-256 mismatch for {rel!r}")
        expected_mode = "100755" if int(entry.get("mode", 0)) & 0o111 else "100644"
        actual_mode = git_entries[rel][0]
        if actual_mode != expected_mode:
            fail(f"committed executable mode mismatch for {rel!r}: expected {expected_mode}, got {actual_mode}")

    checked_git(["fsck", "--full"], cwd=destination, env=env)
    status = checked_git(["--no-optional-locks", "status", "--porcelain", "--untracked-files=all"],
                         cwd=destination, env={**env, "GIT_OPTIONAL_LOCKS": "0"})
    if status:
        fail(f"destination Git worktree is not clean: {status.decode('utf-8', 'backslashreplace')}")
    return {"files": len(expected), "bytes": sum(int(entry["size"]) for entry in expected),
            "committed_blobs": len(cat_data), "git_status": "clean", "git_fsck": "passed"}


def write_fast_import(source: Path, destination: Path, entries: list[dict[str, Any]],
                      directories: list[str], committer_name: str, committer_email: str,
                      env: dict[str, str]) -> None:
    groups: dict[tuple[int, str], list[dict[str, Any]]] = collections.defaultdict(list)
    for entry in entries:
        groups[(entry["mtime_ns"] // 1_000_000_000, entry["git_author"])].append(entry)
    protocol = destination / ".git/archive-import.fi"
    try:
        with protocol.open("xb") as stream:
            mark = 0
            for (seconds, author), group in sorted(groups.items()):
                date = datetime.datetime.fromtimestamp(seconds, datetime.timezone.utc).isoformat()
                message = (f"Import surviving archive files at {date}\n\n"
                           "Reconstructed from file modification timestamps; not a recovered original commit.\n")
                data = message.encode("utf-8")
                stream.write(f"commit refs/heads/main\nmark :{mark + 1}\n".encode("ascii"))
                stream.write(f"author {author} {seconds} +0000\n".encode("utf-8"))
                stream.write(f"committer {committer_name} <{committer_email}> {seconds} +0000\n".encode("utf-8"))
                stream.write(f"data {len(data)}\n".encode("ascii"))
                stream.write(data + b"\n")
                mark += 1
                for entry in group:
                    rel = entry["path"]
                    source_file = source / rel
                    payload = source_file.read_bytes()
                    if hashlib.sha256(payload).hexdigest() != entry["sha256"]:
                        fail(f"source changed after preflight: {rel!r}")
                    mode = "100755" if int(entry["mode"]) & 0o111 else "100644"
                    stream.write(b"M " + mode.encode("ascii") + b" inline "
                                 + quote_git_path(rel) + b"\n")
                    stream.write(f"data {len(payload)}\n".encode("ascii"))
                    stream.write(payload + b"\n")
                stream.write(b"\n")
            stream.flush()
            os.fsync(stream.fileno())
    except OSError as exc:
        fail(f"cannot create fast-import protocol {protocol}: {exc}")
    with protocol.open("rb") as stream:
        result = subprocess.run(["git", "fast-import", "--quiet"], cwd=destination,
                                env=env, stdin=stream, stdout=subprocess.PIPE,
                                stderr=subprocess.PIPE, check=False)
    if result.returncode != 0:
        fail(f"git fast-import failed with exit {result.returncode}; protocol retained at {protocol}: "
             + result.stderr.decode("utf-8", "backslashreplace").strip())
    try:
        protocol.unlink()
    except OSError as exc:
        fail(f"import committed but transient protocol cleanup failed; inspect {protocol}: {exc}")
    checked_git(["reset", "--mixed", "HEAD"], cwd=destination, env=env)


def write_generated_metadata(source: Path, destination: Path, entries: list[dict[str, Any]],
                             directories: list[str], env: dict[str, str]) -> None:
    provenance = destination / "docs/provenance"
    provenance.mkdir(parents=True, exist_ok=True)
    captured = datetime.datetime.now(datetime.timezone.utc).isoformat()
    manifest = {
        "source": str(source),
        "captured_at": captured,
        "file_count": len(entries),
        "total_bytes": sum(int(entry["size"]) for entry in entries),
        "directories": directories,
        "historical_commit_count": len({(entry["mtime_ns"] // 1_000_000_000, entry["git_author"])
                                        for entry in entries}),
        "files": entries,
    }
    (provenance / "archive-manifest.json").write_text(
        json.dumps(manifest, ensure_ascii=True, indent=2) + "\n", encoding="utf-8")
    shutil.copy2(Path(__file__), provenance / "import_archive.py")
    (destination / ".gitattributes").write_text(
        "# Preserve imported bytes, including original line endings.\n* -text\n", encoding="utf-8")
    (destination / "README.md").write_text(
        f"""# Problemarium

A preserved source snapshot imported by the maintenance helper.

- Source: {source}
- Captured at (UTC): {captured}
- Regular files: {len(entries)}
- Source directories: {len(directories)}

The file contents and timestamps are retained. Git commits are reconstructed
from surviving file modification timestamps; they are not recovered original
history. Mathematical and teaching material remains credited to
{DAVID}. Tooling attribution follows the source inventory.
See docs/provenance/IMPORT.md for this generated import's exact facts.
""", encoding="utf-8")
    (provenance / "IMPORT.md").write_text(
        f"""# Throwaway archive import provenance

Source: {source}
Captured at (UTC): {captured}

This import contains {len(entries)} regular files and {len(directories)} source
directories totaling {sum(int(entry['size']) for entry in entries)} bytes.
Modification-time groups reconstruct one surviving snapshot; they do not recover
original development history. See archive-manifest.json for per-file hashes,
permissions and nanosecond modification times. The helper used is the maintained
explicit-interface tool copied here; the original 1.0.0 run is retained unchanged
in the Problemarium release history.
""", encoding="utf-8")
    checked_git(["add", "--", ".gitattributes", "README.md",
                 "docs/provenance/archive-manifest.json", "docs/provenance/import_archive.py",
                 "docs/provenance/IMPORT.md"], cwd=destination, env=env)
    checked_git(["-c", "commit.gpgsign=false", "commit", "-m",
                 "Document archive import provenance"], cwd=destination, env=env)


def import_archive(source_arg: str, destination_arg: str) -> dict[str, Any]:
    env = os.environ.copy()
    try:
        source, destination, entries, directories, name, email = prepare(
            source_arg, destination_arg, env)
    except ImportFailure:
        raise
    except Exception as exc:
        raise ImportFailure(f"preflight failed before destination creation: {exc}") from exc
    # Destination creation is intentionally after all read-only preflight checks.
    try:
        destination.mkdir()
        for rel in directories:
            (destination / rel).mkdir(parents=True, exist_ok=True)
        for entry in entries:
            source_file, target_file = source / entry["path"], destination / entry["path"]
            target_file.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(source_file, target_file)
            if digest_file(target_file) != entry["sha256"]:
                fail(f"copied bytes mismatch for {entry['path']!r}")
            info = target_file.stat()
            if info.st_mtime_ns != entry["mtime_ns"]:
                fail(f"copied nanosecond mtime mismatch for {entry['path']!r}")
            if stat.S_IMODE(info.st_mode) != entry["mode"]:
                fail(f"copied mode mismatch for {entry['path']!r}")
        checked_git(["init", "--initial-branch=main"], cwd=destination, env=env)
        checked_git(["config", "core.autocrlf", "false"], cwd=destination, env=env)
        checked_git(["config", "user.name", name], cwd=destination, env=env)
        checked_git(["config", "user.email", email], cwd=destination, env=env)
        write_fast_import(source, destination, entries, directories, name, email, env)
        write_generated_metadata(source, destination, entries, directories, env)
        # The same production verifier is the final success gate for imports and verify-only.
        result = verify_manifest(source, destination, env)
        return {"destination": str(destination), "verified": result}
    except Exception as exc:
        raise ImportFailure(f"import failed; destination retained for inspection at {destination}: {exc}") from exc


def verify_only(source_arg: str, destination_arg: str) -> dict[str, Any]:
    env = os.environ.copy()
    source = canonical_source(source_arg)
    dest_input = Path(destination_arg)
    try:
        destination = dest_input.resolve(strict=True)
    except OSError as exc:
        fail(f"verification destination does not exist: {dest_input}: {exc}")
    if not destination.is_dir():
        fail(f"verification destination is not a directory: {destination}")
    if destination == source or destination.is_relative_to(source):
        fail(f"verification destination must be separate from source: {destination}")
    if not shutil.which("git", path=env.get("PATH")):
        fail("git executable is unavailable")
    result = verify_manifest(source, destination, env)
    return {"destination": str(destination), "verified": result}


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--source", required=True, help="source snapshot directory")
    parser.add_argument("--destination", required=True, help="new import or existing verification directory")
    parser.add_argument("--verify-only", action="store_true", help="verify an existing import without writing")
    args = parser.parse_args(argv)
    try:
        result = (verify_only(args.source, args.destination) if args.verify_only
                  else import_archive(args.source, args.destination))
    except ImportFailure as exc:
        print(f"import_archive.py: {exc}", file=sys.stderr)
        return 1
    print(json.dumps(result, ensure_ascii=True, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
