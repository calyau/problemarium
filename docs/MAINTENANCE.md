# Maintenance tools

These are separate Perl replacement and Python import tools for maintaining
or verifying a local archive. They are not commands in the Rust book builder,
which currently provides `build` and `check` for the main book. The replacement
tools default to a dry run and show unified differences; no source file is
written unless `--apply` is given.
The temporary diff workspace uses the platform temporary-directory setting
(including `TMPDIR` where supported) and must resolve outside the selected
source tree. The command rejects an inside-source temporary parent before
creating the workspace.

## Literal TeX replacements

From the repository root, inspect the existing pattern list:

```sh
perl replace.pl . pattern.txt
```

The pattern file uses one literal `find#%#replacement` pair per line. Lines may
end with LF, CRLF, or CR; blank lines are ignored, and a replacement may be
empty. Patterns run in listed order, replacing every occurrence without trimming
or interpreting the text as a regular expression. The current `pattern.txt`
contains TeX commands whose backslashes are preserved literally.

To apply the inspected pattern set, choose a new recovery directory outside the
selected source tree; its parent must already exist:

```sh
perl replace.pl . pattern.txt --apply --backup-dir /path/to/new-recovery
```

For one literal pair, the matching utility is:

```sh
perl larryreplace.pl . 'old literal' 'new literal'
perl larryreplace.pl . 'old literal' 'new literal' --apply --backup-dir /path/to/another-new-recovery
```

Quote arguments containing spaces or shell punctuation. Use `--` before source
arguments that begin with an option marker. Apply requires both `--apply` and a
new `--backup-dir`; the recovery directory contains only changed originals and
a manifest with their relative paths, permission modes, and SHA-256 values.
Manifest `source` and file `path` fields contain readable Unicode when the
filesystem bytes are valid UTF-8, and null otherwise. The accompanying
`source_bytes_hex` and `files[].path_bytes_hex` fields preserve the exact
filesystem bytes in either case; use those hex fields as the authority when
reconstructing a path. A later write failure attempts checked rollback from
those retained originals.
Successful rollback and rollback failure are reported separately. No-match
apply does not create a recovery directory or rewrite files. Symlinks are
reported and skipped, and hidden directories are pruned. A `builds/` directory
at the selected scan root is also excluded so generated books are left alone.

## Throwaway archive import and read-only verification

The original initial import and its captured manifest remain preserved. The
maintained helper has an explicit interface and refuses an existing destination:

```sh
python3 docs/provenance/import_archive.py \
  --source '/path/to/source snapshot' \
  --destination '/path/to/new import'
```

To recheck a previously imported copy without writing its source, destination,
or Git metadata:

```sh
python3 docs/provenance/import_archive.py --verify-only \
  --source '/path/to/source snapshot' \
  --destination '/path/to/existing import'
```

The helper captures file hashes, modes, and nanosecond modification times,
copies with those properties, imports byte-quoted filesystem paths into Git,
and verifies source, copy, committed blobs, executable modes, Git framing,
repository integrity, and clean status. Import history is reconstructed from
surviving modification-time groups; it is not recovered original history.
Failures after destination creation retain that destination for inspection.
This documentation does not direct a rerun against the original Dropbox source
or rewrite the published `1.0.0` history.

See [the original import record](provenance/IMPORT.md),
[historical clarification questions](provenance/HISTORICAL-ISSUES.md), and
[source notices](provenance/SOURCE-NOTICES.md) for preservation and attribution
boundaries.
