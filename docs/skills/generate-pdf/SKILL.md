---
name: generate-pdf
description: Build and verify Problemarium's main or staged PDF with the Rust command in the supplied 2.0 source checkout.
---

# Generate a Problemarium PDF

Use this guide when someone asks to generate or verify a Problemarium book.
The Rust builder supports the `main` book and candidate additions to the main
collection in the supplied unreleased 2.0 source checkout; it is not a published
download. Use `main` by default or select candidate additions with
`--collection staged`.

Read [BUILDING](../../BUILDING.md) for the output and inventory contract,
[CLI](../../CLI.md) for command/result behavior,
[CONFIGURATION](../../CONFIGURATION.md) for precedence and field values, and
[setup](setup.md) for the needed tools. Use [troubleshooting](troubleshooting.md)
if a command fails.

## Choose and check the source

Preserve user edits. When the checkout has a `.git` file or directory, record
the current branch, commit, and status. When a supplied source snapshot has no
Git metadata, record its source/origin instead. Do not require Git or run it
merely to invoke an already compiled command, switch branches, or replace saved
books unless requested.

```sh
if test -e .git; then
  git branch --show-current
  git rev-parse HEAD
  git status --short
fi
```

Use a supplied compiled `problemarium` command when one is available; runtime
invocation does not need Git or Cargo. Record its source identity when Git
metadata is present, or record the supplied source origin when it is not. If
the requester supplied a source checkout but no built command, build it there:

```sh
cargo build --locked --release
```

Set `PROB_BIN` to a supplied compiled command's absolute path when one is
available. Otherwise the following examples use the release executable built
from the supplied checkout. Run the read-only check before a requested rendered
build:

```sh
problemarium="${PROB_BIN:-$PWD/target/release/problemarium}"
"$problemarium" check --source-root "$PWD"
```

A successful `check` validates the selected source and templates and verifies
the selected TeX version and required packages. It creates no workspace or
snapshot and does not render a PDF. A check is not a substitute for the
requested rendered build.

## Build to a fresh output

Select a new path for every run. A local output in the source checkout must be
under `builds/` and disjoint from the selected input trees. Use `PROB_OUTPUT`
consistently as the shell variable passed to `--output`:

```sh
(
  set -e
  problemarium="${PROB_BIN:-$PWD/target/release/problemarium}"
  PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
  "$problemarium" build \
    --source-root "$PWD" \
    --output "$PROB_OUTPUT"
  test -s "$PROB_OUTPUT/archive/Archive.pdf"
  printf 'PDF: %s\n' "$PROB_OUTPUT/archive/Archive.pdf"
)
```

For candidate additions, use the same pipeline with `--collection staged` and
its matching output path:

```sh
(
  set -e
  problemarium="${PROB_BIN:-$PWD/target/release/problemarium}"
  "$problemarium" check --collection staged --source-root "$PWD"
  PROB_OUTPUT="$PWD/builds/staged-$(date +%Y%m%d-%H%M%S)"
  "$problemarium" build --collection staged \
    --source-root "$PWD" --output "$PROB_OUTPUT"
  test -s "$PROB_OUTPUT/archivenew/ArchiveNew.pdf"
  printf 'PDF: %s\n' "$PROB_OUTPUT/archivenew/ArchiveNew.pdf"
)
```

The compiled command uses Rust and compiler versions embedded at build time.
A real rendered build needs the selected TeX executable, adjacent `kpsewhich`,
and the seven packages documented in [setup](setup.md). Use
`--pdflatex /absolute/path/to/pdflatex` when selection by executable name is
ambiguous. On macOS, bare-name lookup checks `PATH` first and then
`/Library/TeX/texbin`; an explicit path is authoritative.

Use `--generate-only` only when a PDF was not requested or the TeX tools are
unavailable. It generates the driver, inventory, and attachments but no PDF.
Report the result's `rendered: false` accurately. Do not call it a PDF build.

The builder uses a private snapshot of selected input files; it does not leave
a `Problems` symlink to the original checkout. A failed build can retain a
`.problemarium-build-*` stage and TeX logs. Preserve that stage while
troubleshooting. A failure before staging may have no retained workspace.

## Verify and hand off

Parse the command's result rather than inferring success from an output path.
For JSON mode, capture stdout as one JSON document and keep stderr separate.
Report the actual exit status, selected source identity, output path, `rendered`
value, counts, artifact hashes, and any diagnostic or retained stage. Keep the
PDF together with the selected profile's `archive/Auxfiles/` or
`archivenew/Auxfiles/`; include root `inventory.json` and
`build-record.json` when sharing provenance. Do not replace the saved products
under `books/` as part of ordinary generation.

For link verification, use the tested PDF.js relative-action configuration in
[BUILDING](../../BUILDING.md#moving-and-reading-the-pdf). This documents one
configured browser workflow, not Preview, `file://`, Firefox GUI, or every PDF
reader. Report visual, mathematical, and MATLAB checks only when actually
performed; they are separate from successful TeX rendering.

A request to edit teaching sources, replace saved books, commit, publish, or
send a file elsewhere needs that scope from the maintainer. Preserve
attribution and deferred content-owner questions in the existing source records.
