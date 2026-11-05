import hashlib
import importlib.util
import json
import os
from pathlib import Path
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import unittest

REPO = Path(__file__).resolve().parents[1]
SCRIPT = REPO / "docs/provenance/import_archive.py"
SPEC = importlib.util.spec_from_file_location("problemarium_import_archive", SCRIPT)
IMPORTER = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = IMPORTER
SPEC.loader.exec_module(IMPORTER)


class ImportArchiveTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory(prefix="problemarium importer tests ")
        self.root = Path(self.temp.name)
        self.env = os.environ.copy()
        self.env["PYTHONDONTWRITEBYTECODE"] = "1"
        self.env["GIT_CONFIG_COUNT"] = "2"
        self.env["GIT_CONFIG_KEY_0"] = "user.name"
        self.env["GIT_CONFIG_VALUE_0"] = "Throwaway Import Tester"
        self.env["GIT_CONFIG_KEY_1"] = "user.email"
        self.env["GIT_CONFIG_VALUE_1"] = "tester@example.invalid"
        self.env["GIT_CONFIG_NOSYSTEM"] = "1"
        self.source = self.root / "source with spaces"
        self.destination = self.root / "destination with spaces"
        self.source.mkdir()
        case_probe = self.root / "CaseProbe"
        case_probe.mkdir()
        upper = case_probe / "Probe"
        lower = case_probe / "probe"
        upper.write_text("upper")
        self.case_sensitive = not lower.exists()
        if self.case_sensitive:
            lower.write_text("lower")

    def tearDown(self):
        self.temp.cleanup()

    def write_source(self, rel, data=b"fixture bytes\n", mode=0o644, mtime_ns=1_700_000_000_123_456_789):
        path = self.source / rel
        path.parent.mkdir(parents=True, exist_ok=True)
        path.write_bytes(data)
        path.chmod(mode)
        os.utime(path, ns=(mtime_ns, mtime_ns))
        return path

    def cli(self, source=None, destination=None, *, verify=False, optimized=False):
        cmd = [sys.executable]
        if optimized:
            cmd.append("-O")
        cmd.extend([str(SCRIPT)])
        if verify:
            cmd.append("--verify-only")
        cmd.extend(["--source", str(source or self.source), "--destination", str(destination or self.destination)])
        return subprocess.run(cmd, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)

    def bounded_cli(self, *, verify=False, optimized=False, timeout=30):
        cmd = [sys.executable]
        if optimized:
            cmd.append("-O")
        cmd.append(str(SCRIPT))
        if verify:
            cmd.append("--verify-only")
        cmd.extend(["--source", str(self.source), "--destination", str(self.destination)])
        process = subprocess.Popen(cmd, env=self.env, stdout=subprocess.PIPE,
                                   stderr=subprocess.PIPE, text=True, start_new_session=True)
        try:
            stdout, stderr = process.communicate(timeout=timeout)
        except subprocess.TimeoutExpired:
            if os.name == "posix":
                try:
                    os.killpg(process.pid, signal.SIGKILL)
                except ProcessLookupError:
                    pass
            else:
                process.kill()
            stdout, stderr = process.communicate()
            self.fail(f"public importer command exceeded {timeout}s and its process group was terminated; "
                      f"stdout={stdout[-500:]!r}, stderr={stderr[-1000:]!r}")
        return subprocess.CompletedProcess(cmd, process.returncode, stdout, stderr)

    def git(self, destination, *args):
        return subprocess.run(["git", *args], cwd=destination,
                              env={**self.env, "GIT_OPTIONAL_LOCKS": "0"},
                              stdout=subprocess.PIPE, stderr=subprocess.PIPE, check=True)

    def fixture_population(self):
        paths = [
            ("plain.tex", b"ASCII and CP1252 \xe9\r\n", 0o644, 1_700_000_000_123_456_789),
            ("caf\u00e9-\u65e5\u672c.tex", b"utf8-name\n", 0o755, 1_700_000_001_123_456_789),
            ("tab\tname.tex", b"tab-name\n", 0o644, 1_700_000_001_123_456_789),
            ("cr\rname.tex", b"cr-name\n", 0o644, 1_700_000_002_123_456_789),
            ('quote"name.tex', b"quote-name\n", 0o644, 1_700_000_002_123_456_789),
            ("back\\slash.tex", b"backslash-name\n", 0o644, 1_700_000_002_123_456_789),
            ("line\nbreak.tex", b"lf-name\n", 0o644, 1_700_000_002_123_456_789),
            ("Documentation/source.txt", b"neutral tooling\n", 0o755, 1_700_000_000_123_456_789),
            ("Icon\r", b"finder icon bytes", 0o644, 1_700_000_001_123_456_789),
            ("docs/provenance/other.tex", b"noncolliding source under metadata parents\n", 0o644,
             1_700_000_000_123_456_789),
        ]
        if self.case_sensitive:
            paths.extend([
                ("CaseProbe/Probe.tex", b"upper case path\n", 0o644, 1_700_000_000_123_456_789),
                ("CaseProbe/probe.tex", b"lower case path\n", 0o644, 1_700_000_000_123_456_789),
            ])
        for rel, data, mode, mtime in paths:
            self.write_source(rel, data, mode, mtime)
        (self.source / "empty directory").mkdir()
        return paths

    def test_case_sensitive_filesystem_fixture(self):
        if not self.case_sensitive:
            self.skipTest("host temporary filesystem is not case-sensitive")
        upper = self.root / "CaseProbe/Probe"
        lower = self.root / "CaseProbe/probe"
        self.assertNotEqual(upper.read_text(), lower.read_text())
        self.assertNotEqual(os.path.samefile(upper, lower), True)

    @staticmethod
    def records(tree):
        result = {}
        for record in tree.split(b"\0"):
            if not record:
                continue
            metadata, path = record.split(b"\t", 1)
            mode, kind, oid = metadata.split(b" ", 2)
            result[path] = (mode, kind, oid)
        return result

    @staticmethod
    def snapshot(root):
        snapshot = {}
        for base, dirs, files in os.walk(root):
            base_path = Path(base)
            rel_base = base_path.relative_to(root).as_posix()
            if rel_base != ".":
                info = base_path.stat()
                snapshot[rel_base + "/"] = (stat.S_IMODE(info.st_mode), info.st_mtime_ns)
            for name in dirs + files:
                path = base_path / name
                rel = path.relative_to(root).as_posix()
                info = path.lstat()
                if stat.S_ISREG(info.st_mode):
                    snapshot[rel] = (hashlib.sha256(path.read_bytes()).hexdigest(),
                                     stat.S_IMODE(info.st_mode), info.st_mtime_ns)
                else:
                    snapshot[rel] = ("directory", stat.S_IMODE(info.st_mode), info.st_mtime_ns)
        return snapshot

    def test_git_path_bytes_are_quoted_as_exact_filesystem_bytes(self):
        self.assertEqual(IMPORTER.quote_git_path("caf\u00e9"), b'"caf\\303\\251"')
        self.assertEqual(IMPORTER.quote_git_path("tab\tname"), b'"tab\\011name"')
        self.assertEqual(IMPORTER.quote_git_path("cr\rname"), b'"cr\\015name"')
        self.assertEqual(IMPORTER.quote_git_path('a"b'), b'"a\\"b"')
        self.assertEqual(IMPORTER.quote_git_path("a\\b"), b'"a\\\\b"')
        self.assertEqual(IMPORTER.quote_git_path("line\nbreak"), b'"line\\012break"')
        with self.assertRaisesRegex(IMPORTER.ImportFailure, "NUL"):
            IMPORTER.git_path_bytes("bad\0path")
        with self.assertRaisesRegex(IMPORTER.ImportFailure, "components"):
            IMPORTER.git_path_bytes("../bad")

    def test_import_module_is_side_effect_free(self):
        before = self.snapshot(self.root)
        imported = subprocess.run([sys.executable, "-c",
            "import importlib.util; p=%r; s=importlib.util.spec_from_file_location('quiet_import',p); m=importlib.util.module_from_spec(s); s.loader.exec_module(m)" % str(SCRIPT)],
            cwd=self.root, env=self.env, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertEqual(imported.returncode, 0, imported.stderr)
        self.assertEqual(self.snapshot(self.root), before)
        self.assertFalse(self.destination.exists())

    def test_real_throwaway_import_and_read_only_verification(self):
        population = self.fixture_population()
        source_before = self.snapshot(self.source)
        created = self.cli()
        self.assertEqual(created.returncode, 0, created.stderr)
        result = json.loads(created.stdout)
        self.assertEqual(result["verified"]["files"], len(population))
        manifest = json.loads((self.destination / "docs/provenance/archive-manifest.json").read_text())
        self.assertEqual(manifest["file_count"], len(population))
        self.assertEqual(manifest["historical_commit_count"], 5)
        expected_dirs = ["Documentation", "docs", "docs/provenance", "empty directory"]
        if self.case_sensitive:
            expected_dirs.insert(0, "CaseProbe")
        self.assertEqual(manifest["directories"], expected_dirs)
        self.assertIn(str(self.source), (self.destination / "README.md").read_text())
        self.assertIn(f"{len(population)} regular files", (self.destination / "docs/provenance/IMPORT.md").read_text())
        self.assertEqual(self.snapshot(self.source), source_before)

        tree = self.git(self.destination, "ls-tree", "-r", "-z", "HEAD").stdout
        records = self.records(tree)
        for rel, data, mode, _mtime in population:
            raw_path = os.fsencode(rel)
            self.assertIn(raw_path, records)
            git_mode, kind, oid = records[raw_path]
            self.assertEqual(kind, b"blob")
            self.assertEqual(git_mode, b"100755" if mode & 0o111 else b"100644")
            blob = self.git(self.destination, "cat-file", "blob", oid.decode("ascii")).stdout
            self.assertEqual(blob, data, rel)
            copied = self.destination / rel
            self.assertEqual(copied.read_bytes(), data, rel)
            self.assertEqual(stat.S_IMODE(copied.stat().st_mode), mode, rel)
            self.assertEqual(copied.stat().st_mtime_ns, (self.source / rel).stat().st_mtime_ns, rel)

        commits = self.git(self.destination, "rev-list", "--count", "HEAD").stdout.decode().strip()
        self.assertEqual(commits, "6")  # five timestamp/attribution groups plus current metadata commit
        authors = self.git(self.destination, "log", "--format=%an <%ae>").stdout.decode()
        self.assertIn(IMPORTER.DAVID, authors)
        self.assertIn(IMPORTER.PENDING, authors)

        before_source = self.snapshot(self.source)
        before_status = self.git(self.destination, "status", "--porcelain", "--untracked-files=all").stdout
        before_destination = self.snapshot(self.destination)
        for optimized in (False, True):
            verified = self.cli(verify=True, optimized=optimized)
            self.assertEqual(verified.returncode, 0, verified.stderr)
            self.assertIn('"git_status": "clean"', verified.stdout)
            self.assertEqual(self.snapshot(self.source), before_source)
            after_destination = self.snapshot(self.destination)
            changed = {key: (before_destination.get(key), after_destination.get(key))
                       for key in set(before_destination) | set(after_destination)
                       if before_destination.get(key) != after_destination.get(key)}
            self.assertEqual(changed, {}, f"verification changed destination entries: {changed}")
            self.assertEqual(self.git(self.destination, "status", "--porcelain", "--untracked-files=all").stdout,
                             before_status)

    def test_large_public_import_streams_blobs_and_verifies_read_only(self):
        count = 1800
        size = 4096
        mtime_ns = 1_700_000_123_000_000_000
        large_dir = self.source / "large"
        large_dir.mkdir()
        expected = {}
        source_bytes = 0
        payload_hashes = set()
        for index in range(count):
            payload = hashlib.sha256(f"Problemarium streaming fixture {index:04d}".encode()).digest() * 128
            self.assertEqual(len(payload), size)
            rel = f"large/{index:04d}.tex"
            path = self.source / rel
            path.write_bytes(payload)
            path.chmod(0o644)
            os.utime(path, ns=(mtime_ns, mtime_ns))
            digest = hashlib.sha256(payload).hexdigest()
            payload_hashes.add(digest)
            blob_oid = hashlib.sha1(b"blob " + str(size).encode("ascii") + b"\0" + payload).hexdigest()
            expected[rel] = (digest, blob_oid)
            source_bytes += len(payload)
        self.assertEqual(count, len(expected))
        self.assertEqual(count, len(payload_hashes), "all generated 4 KiB payloads must be distinct")
        self.assertEqual(source_bytes, count * size)

        source_before = self.snapshot(self.source)
        imported = self.bounded_cli(timeout=30)
        self.assertEqual(imported.returncode, 0, imported.stderr)
        import_result = json.loads(imported.stdout)
        self.assertEqual(import_result["verified"]["files"], count)
        self.assertEqual(import_result["verified"]["bytes"], source_bytes)
        self.assertEqual(import_result["verified"]["committed_blobs"], count)
        manifest = json.loads((self.destination / "docs/provenance/archive-manifest.json").read_text())
        self.assertEqual(manifest["file_count"], count)
        self.assertEqual(manifest["total_bytes"], source_bytes)
        self.assertEqual(manifest["historical_commit_count"], 1)
        self.assertTrue(all(entry["mtime_ns"] == mtime_ns for entry in manifest["files"]))
        self.assertEqual(self.snapshot(self.source), source_before)

        tree = self.git(self.destination, "ls-tree", "-r", "-z", "HEAD").stdout
        records = self.records(tree)
        metadata = {b".gitattributes", b"README.md", b"docs/provenance/archive-manifest.json",
                    b"docs/provenance/import_archive.py", b"docs/provenance/IMPORT.md"}
        self.assertEqual(set(records), {os.fsencode(rel) for rel in expected} | metadata)
        self.assertEqual(sum(1 for raw in records if raw.endswith(b".tex")), count)
        self.assertEqual(sum(len(self.source.joinpath(os.fsdecode(raw)).read_bytes())
                             for raw in records if raw.endswith(b".tex")), source_bytes)
        for rel, (expected_sha256, expected_oid) in expected.items():
            raw = os.fsencode(rel)
            mode, kind, oid = records[raw]
            self.assertEqual((mode, kind), (b"100644", b"blob"), rel)
            self.assertEqual(oid.decode("ascii"), expected_oid, rel)
            source_file, copied_file = self.source / rel, self.destination / rel
            self.assertEqual(hashlib.sha256(source_file.read_bytes()).hexdigest(), expected_sha256, rel)
            self.assertEqual(hashlib.sha256(copied_file.read_bytes()).hexdigest(), expected_sha256, rel)
            self.assertEqual(stat.S_IMODE(copied_file.stat().st_mode), 0o644, rel)
            self.assertEqual(copied_file.stat().st_mtime_ns, mtime_ns, rel)

        before_source = self.snapshot(self.source)
        before_destination = self.snapshot(self.destination)
        before_status = self.git(self.destination, "status", "--porcelain", "--untracked-files=all").stdout
        for optimized in (False, True):
            verified = self.bounded_cli(verify=True, optimized=optimized, timeout=30)
            self.assertEqual(verified.returncode, 0, verified.stderr)
            verified_result = json.loads(verified.stdout)["verified"]
            self.assertEqual(verified_result["files"], count)
            self.assertEqual(verified_result["bytes"], source_bytes)
            self.assertEqual(verified_result["committed_blobs"], count)
            self.assertEqual(self.snapshot(self.source), before_source)
            self.assertEqual(self.snapshot(self.destination), before_destination)
            self.assertEqual(self.git(self.destination, "status", "--porcelain", "--untracked-files=all").stdout,
                             before_status)

        tampered = self.destination / "large/0000.tex"
        original_payload = hashlib.sha256(b"Problemarium streaming fixture 0000").digest() * 128
        tampered.write_bytes(b"X" * size)
        os.utime(tampered, ns=(mtime_ns, mtime_ns))
        self.git(self.destination, "add", "--", "large/0000.tex")
        self.git(self.destination, "commit", "-m", "tamper large streaming verifier fixture")
        tampered.write_bytes(original_payload)
        os.chmod(tampered, 0o644)
        os.utime(tampered, ns=(mtime_ns, mtime_ns))
        before_rejected_source = self.snapshot(self.source)
        before_rejected_destination = self.snapshot(self.destination)
        for optimized in (False, True):
            rejected = self.bounded_cli(verify=True, optimized=optimized, timeout=30)
            self.assertNotEqual(rejected.returncode, 0, rejected.stdout)
            self.assertIn("committed blob SHA-256 mismatch for 'large/0000.tex'", rejected.stderr)
            self.assertNotIn('"verified"', rejected.stdout)
            self.assertEqual(self.snapshot(self.source), before_rejected_source)
            self.assertEqual(self.snapshot(self.destination), before_rejected_destination)

    def fail_both_modes(self, reason):
        outcomes = []
        for optimized in (False, True):
            result = self.cli(verify=True, optimized=optimized)
            self.assertNotEqual(result.returncode, 0, result.stdout)
            self.assertIn(reason, result.stderr)
            self.assertNotIn('"verified"', result.stdout)
            outcomes.append(result.stderr)
        self.assertEqual(outcomes[0], outcomes[1])

    def test_copy_mismatch_fails_normal_and_optimized_verification(self):
        self.fixture_population(); self.assertEqual(self.cli().returncode, 0)
        path = self.destination / "plain.tex"; mtime = path.stat().st_mtime_ns
        path.write_bytes(b"X" * len(path.read_bytes())); os.utime(path, ns=(mtime, mtime))
        self.fail_both_modes("copy SHA-256 mismatch for 'plain.tex'")

    def test_source_mismatch_fails_normal_and_optimized_verification(self):
        self.fixture_population(); self.assertEqual(self.cli().returncode, 0)
        source = self.source / "plain.tex"; mtime = source.stat().st_mtime_ns
        source.write_bytes(b"X" * len(source.read_bytes())); os.utime(source, ns=(mtime, mtime))
        self.fail_both_modes("source SHA-256 mismatch for 'plain.tex'")

    def test_manifest_mismatch_fails_normal_and_optimized_verification(self):
        self.fixture_population(); self.assertEqual(self.cli().returncode, 0)
        path = self.destination / "docs/provenance/archive-manifest.json"
        manifest = json.loads(path.read_text())
        manifest["file_count"] += 1
        path.write_text(json.dumps(manifest))
        self.fail_both_modes("archive manifest file_count mismatch")

    def test_empty_directory_population_mismatch_fails_verification(self):
        self.fixture_population(); self.assertEqual(self.cli().returncode, 0)
        (self.destination / "empty directory").rmdir()
        self.fail_both_modes("destination directory population differs from manifest")

    def test_committed_blob_mismatch_fails_normal_and_optimized_verification(self):
        self.fixture_population(); self.assertEqual(self.cli().returncode, 0)
        path = self.destination / "plain.tex"; path.write_bytes(b"X" * len(path.read_bytes()))
        self.git(self.destination, "add", "plain.tex")
        self.git(self.destination, "commit", "-m", "tamper fixture blob")
        path.write_bytes(b"ASCII and CP1252 \xe9\r\n")
        os.utime(path, ns=(1_700_000_000_123_456_789, 1_700_000_000_123_456_789))
        self.fail_both_modes("committed blob SHA-256 mismatch for 'plain.tex'")

    def test_preflight_refuses_destinations_and_source_collisions_before_creation(self):
        self.write_source("ok.tex")
        existing = self.root / "existing"
        existing.mkdir()
        result = self.cli(destination=existing)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("refusing to overwrite", result.stderr)
        nested = self.source / "nested"
        result = self.cli(destination=nested)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(nested.exists())
        dangling = self.root / "dangling"
        dangling.symlink_to(self.root / "absent")
        result = self.cli(destination=dangling)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("refusing to overwrite", result.stderr)
        collision_source = self.root / "collision-source"
        collision_source.mkdir()
        (collision_source / "README.md").write_text("source README")
        collision_dest = self.root / "collision-destination"
        result = self.cli(source=collision_source, destination=collision_dest)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("collides with generated import metadata", result.stderr)
        self.assertFalse(collision_dest.exists())
        directory_collision_source = self.root / "directory-collision-source"
        (directory_collision_source / "docs/provenance/archive-manifest.json").mkdir(parents=True)
        (directory_collision_source / "ordinary.tex").write_text("input")
        directory_collision_dest = self.root / "directory-collision-destination"
        result = self.cli(source=directory_collision_source, destination=directory_collision_dest)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("collides with generated import metadata", result.stderr)
        self.assertFalse(directory_collision_dest.exists())

    def test_symlink_and_special_source_files_fail_before_destination_creation(self):
        self.write_source("ok.tex")
        target = self.root / "target.tex"; target.write_text("outside")
        (self.source / "symlink.tex").symlink_to(target)
        result = self.cli()
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("source contains symlink", result.stderr)
        self.assertFalse(self.destination.exists())

        shutil.rmtree(self.source)
        self.source.mkdir()
        self.write_source("ok.tex")
        fifo = self.source / "pipe"
        os.mkfifo(fifo)
        result = self.cli(destination=self.root / "special-destination")
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("special file", result.stderr)
        self.assertFalse((self.root / "special-destination").exists())

    def test_missing_source_and_unavailable_identity_fail_before_destination_creation(self):
        absent = self.root / "missing-source"
        result = self.cli(source=absent)
        self.assertNotEqual(result.returncode, 0)
        self.assertFalse(self.destination.exists())
        self.fixture_population()
        env = self.env.copy()
        for key in list(env):
            if key.startswith("GIT_CONFIG_") or key.startswith("GIT_COMMITTER_"):
                env.pop(key, None)
        env["GIT_CONFIG_GLOBAL"] = str(self.root / "nonexistent-global-config")
        env["GIT_CONFIG_NOSYSTEM"] = "1"
        result = subprocess.run([sys.executable, str(SCRIPT), "--source", str(self.source),
                                 "--destination", str(self.destination)], env=env,
                                stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
        self.assertNotEqual(result.returncode, 0)
        self.assertIn("safe Git committer identity unavailable", result.stderr)
        self.assertFalse(self.destination.exists())


if __name__ == "__main__":
    unittest.main()
