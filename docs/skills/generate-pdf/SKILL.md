---
name: generate-pdf
description: Build and verify Problemarium's main PDF with the Rust command in the supplied 2.0 source checkout, or use the maintained Perl guide for the staged book and 1.1 workflow.
---

# Generate a Problemarium PDF

Use this guide when someone asks to generate or verify a Problemarium book. First
identify the requested collection and checkout. The Rust builder currently
supports the main book only; the maintained Perl workflow covers both the main
and staged books. The Rust command is available in the supplied unreleased 2.0
source checkout, not as a published download.

Read [BUILDING](../../BUILDING.md) for the output and inventory contract,
[CLI](../../CLI.md) for command/result behavior,
[CONFIGURATION](../../CONFIGURATION.md) for precedence and field values, and
[setup](setup.md) for the needed tools. Use [troubleshooting](troubleshooting.md)
if a command fails. For a staged-book request or a request to use the maintained
1.1 Perl workflow, follow [PERL.md](../../PERL.md).

## Choose and check the source

Preserve user edits. When the checkout has a `.git` file or directory, record the current branch,
commit, and status. When a supplied source snapshot has no Git metadata, record
its source/origin instead. Do not require Git or run it merely to invoke an
already compiled command, switch branches, or replace saved books unless
requested.

```sh
if test -e .git; then
  git branch --show-current
  git rev-parse HEAD
  git status --short
fi
```

For a Rust main-book request, use a supplied compiled `problemarium` command
when one is available; runtime invocation does not need Git or Cargo. Record its
source identity when Git metadata is present, or record the supplied source
origin when it is not. If the requester supplied a source checkout but no built
command, build it there:

```sh
cargo build --locked --release
```

Set `PROBLEMARIUM_BIN` to a supplied compiled command's absolute path when one
is available. Otherwise the following examples use the release executable
built from the supplied checkout. Run the read-only check before a requested
rendered build:

```sh
problemarium="${PROBLEMARIUM_BIN:-$PWD/target/release/problemarium}"
"$problemarium" check --source-root "$PWD"
```

A successful `check` validates the selected source and templates and verifies
the selected TeX version and required packages. It creates no workspace or
snapshot and does not render a PDF. A check is not a substitute for the
requested rendered build. Do not run Cargo or Git merely to invoke an already
compiled command.

## Build to a fresh output

Select a new path for every run. A local output in the source checkout must be
under `builds/` and disjoint from the selected input trees. Use `PROB_OUTPUT`
consistently as the shell variable passed to `--output`:

```sh
(
  set -e
  PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
  "$problemarium" build \
    --source-root "$PWD" \
    --output "$PROB_OUTPUT"
  test -s "$PROB_OUTPUT/archive/Archive.pdf"
  printf 'PDF: %s\n' "$PROB_OUTPUT/archive/Archive.pdf"
)
```

The compiled command uses the Rust and compiler versions embedded at build
time. Runtime does not require Cargo, Git, or Perl. A real rendered build needs
the selected `pdflatex`, adjacent `kpsewhich`, and the seven packages documented
in [setup](setup.md). Use `--pdflatex /absolute/path/to/pdflatex` when selection
by executable name is ambiguous. On macOS, bare-name lookup checks `PATH` first
and then `/Library/TeX/texbin`; an explicit path is authoritative.

Use `--generate-only` only when a PDF was not requested or TeX is unavailable.
It generates the driver, inventory, and attachments but no PDF. Report the
result's `rendered: false` accurately. Do not call it a PDF build.

The Rust builder uses a private snapshot of selected input files; it does not
leave a `Problems` symlink to the original checkout. A failed build can retain
a `.problemarium-build-*` stage and TeX logs. Preserve that stage while
troubleshooting. A failure before staging may have no retained workspace.

## Verify and hand off

Parse the command's result rather than inferring success from an output path.
For JSON mode, capture stdout as one JSON document and keep stderr separate.
Report the actual exit status, selected source identity, output path, `rendered`
value, counts, artifact hashes, and any diagnostic or retained stage. Keep the
PDF together with `archive/Auxfiles/`; include root `inventory.json` and
`build-record.json` when sharing provenance. Do not replace the saved products
under `books/` as part of ordinary generation.

For link verification, use the tested PDF.js relative-action configuration in
[BUILDING](../../BUILDING.md#moving-and-reading-the-pdf). This documents one
configured browser workflow, not Preview, `file://`, Firefox GUI, or every PDF
reader. Report visual, mathematical, and MATLAB checks only when actually
performed; they are separate from successful TeX rendering.

A request to edit teaching sources, replace saved books, commit, publish, or
send a file elsewhere needs that scope from the maintainer. Preserve attribution
and deferred content-owner questions in the existing source records.
