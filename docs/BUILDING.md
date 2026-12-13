# Build the main book with Rust

The current Rust builder creates the main Problemarium book on macOS and Linux.
The Rust command is available from the supplied unreleased 2.0 source checkout;
there is no published binary or package. Rust support currently covers the
`main` collection profile. The staged `ProblemsNew/` workflow remains a separate
maintained Perl command; see [PERL.md](PERL.md).

## Build and check

Building the command from source requires the pinned Rust/Cargo 1.95 toolchain.
A compiled command does not require Rust, Cargo, or Git at runtime. A readiness
check and a rendered build need `pdflatex`, the adjacent `kpsewhich`, and the
seven TeX packages `geometry`, `graphicx`, `amssymb`, `verbatim`, `float`,
`amsmath`, and `hyperref`. Generate-only builds do not need TeX. See
[setup](skills/generate-pdf/setup.md) for the three prerequisite routes.

From the repository root, build and check the command, then choose a fresh
output path. The shell stops after the first unsuccessful step.

```sh
(
  set -e
  cargo build --locked --release
  ./target/release/problemarium check --source-root "$PWD"
  PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
  ./target/release/problemarium build \
    --source-root "$PWD" \
    --output "$PROB_OUTPUT"
  printf 'PDF: %s\n' "$PROB_OUTPUT/archive/Archive.pdf"
)
```

`check` discovers and validates the selected source and templates, observes the
TeX version, and verifies the required packages. It does not create an output
directory, snapshot, inventory, build record, or log. It confirms build
readiness; only a rendered build exercises TeX on the document.

A normal `build` creates the driver, snapshot, inventory, attachments and build
record, then renders the PDF. `--generate-only` creates the non-PDF build inputs
and sets `rendered` false. It must not be reported as a completed PDF build.
The exact flags, JSON envelope and exit behavior are in the [CLI guide](CLI.md).

## Output workspace and source safety

Every output must be new. Existing paths, including symlinks, are not replaced.
A competing destination created during the build also remains protected. A
checkout-local output must resolve physically to a new child below
`source/builds/` and must not overlap the selected collection or template inputs.
The builder rejects an unsafe local location before creating its parent. An
external output directory is also supported. Relative `--output` paths resolve
from the command's current working directory.

Rust builds stage output privately, copy the selected collection and required
header/placeholder into that stage, and rediscover from that snapshot before
rendering. The selected source census is checked around the copy. This is not a
`Problems` symlink back to the source checkout. Symlinks in selected collection
inputs and template paths are rejected. If source inputs change while a build
is being copied or checked, the build reports a source-change error and retains
available failure evidence.

A full output workspace normally contains:

- `archive/Archive.tex` and, after a successful rendered build,
  `archive/Archive.pdf`;
- `inventory.json` and `build-record.json` at the workspace root;
- `archive/Auxfiles/<topic>/<problem>/<filename>` download files;
- `archive/figure-geometry.tsv` after rendering; and
- TeX pass logs under `archive/`.

The inventory describes the workspace that produced it. Source filenames and
source-relative paths refer to the selected checkout; generated destinations
refer to the output workspace, and PDF download actions are relative to the
PDF's directory. A checked-in inventory under `books/main/` is a historical
record of its original output workspace: do not resolve its attachment paths
from the inventory file's current parent. Its recorded sources remain relative
to the source checkout. The accompanying build record identifies the effective
configuration and input census for that output.

## Main collection records

The default configuration key is `main`; the current source identity namespace
is `Problems`. In an inventory, stable problem and solution references use IDs
such as `id:Problems/<topic>/<problem>/P` and
`id:Problems/<topic>/<problem>/S`. These stable IDs are distinct from legacy
title aliases. A title alias is emitted only when it is unique across the
problem and solution candidates in the selected book; ambiguous title matches
must use a stable ID.

Each problem records whether a solution is `absent`, `placeholder`, or
`nonempty`. An absent solution gets a “no written solution included” message;
a placeholder is identified separately. `nonempty` means only that the file
contains material, not that the solution is complete or correct. Solution
headings and associated solution-script listings remain in all three states.

The selected profile controls the source directory pattern, file templates,
encoding, script and movie extensions, exclusions, and display-name
normalization. The default current layout discovers `Problems/<topic>/<problem>`.
Figures referenced by the document are selected from that source tree and
included in the generated driver. Rendered builds write `figure-geometry.tsv`
with each figure's measured graphic and caption height, page limits, and any
scale reduction. The fit policy preserves aspect ratio and checks the combined
figure and caption against 0.8 of the text height; an arbitrarily long future
caption may need a different layout.

For field defaults, accepted values, path bases, overlays, and a runnable
configuration example, see [CONFIGURATION.md](CONFIGURATION.md).

## Moving and reading the PDF

Move the PDF with its matching nested `Auxfiles/` tree. Each local download
action is relative to the PDF. For the tested PDF.js 6.5.438 workflow, set
`docBaseUrl` to the loaded PDF URL on `webviewerloaded` and serve the PDF and
bundle over loopback HTTP. Generic PDF.js without that configuration leaves
these relative actions unbound. This is evidence for that configured viewer
workflow, not a promise about Preview, `file://`, Firefox GUI, or every PDF
reader. The two historical MIT URLs in the current book are preserved citations,
not downloadable local attachments.

## The Perl workflow

The maintained Perl wrappers continue to build the main and staged books from
the 1.1 workflow. They have separate behavior and source/output boundaries;
see [PERL.md](PERL.md) rather than applying those details to the Rust snapshot
builder.
