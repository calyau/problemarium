# Building the Problemarium books

## Supported platforms

The maintained book builders support macOS and Linux. `Archive.bat` and
`Autorunperl.bat` have been retired from this branch; their exact original
bytes remain recoverable from the published `1.0.0` snapshot. Historical
manuals may describe that earlier Windows environment; those descriptions
are not current build instructions.

The `release/2.0.x` branch includes a Rust builder candidate for the main book.
Its command syntax, prerequisites, configuration layers, JSON result contract,
and development checks are described in the [Rust CLI guide](CLI.md). The
remainder of this document describes the maintained Perl release workflow.

## Prerequisites

Use Perl 5.44.0 and `pdflatex` from a TeX Live installation. The maintained
headers decode the preserved teaching-source bytes as Windows-1252 (`cp1252`);
no source recoding is performed.

On macOS, the root scripts add the standard Homebrew Perl directories and
`/Library/TeX/texbin` as fallbacks to their own process PATH. An older running
Perl is automatically restarted under the installed Homebrew `perl5.44.0`.
Existing PATH entries retain priority for TeX, and `--pdflatex` still selects
an explicit executable. This bootstrap applies to both checks and builds.
The focused rendered-reference test uses Poppler's `pdftotext` as a verification
tool; it is not a production builder dependency.

## Repository templates and saved books

`books/main/` contains the main book's source templates and saved products.
`books/staged/` does the same for the staged collection. Both are active.
The builder prefers these template directories and also accepts source
snapshots with the earlier `archive/` and `archivenew/` layout. It selects
one complete template directory for each collection.

Fresh output workspaces retain `archive/` and `archivenew/` as their book
directory names. Their paths and relative PDF downloads follow the command
contract below. Generate fresh drivers through the wrappers.

The previous flat attachment copies are historical and live under
`old/archive/Auxfiles/`. The superseded `ArchiveWithSolutions` book and
old TeX auxiliary/log files are under `old/archive/`. See the
[historical layout record](../old/README.md).

## Commands

On `release/2.0.x`, the Rust candidate also provides a read-only main-book
readiness check. It validates the selected inputs and templates, queries the
selected TeX version, and verifies the seven required packages without making
an output workspace. See [CLI.md](CLI.md) for its JSON/text result and Rust
build commands. Rust checkout-local output is limited to a new physical child
below `source/builds/`, disjoint from the selected collection and template
inputs; external output remains supported.

To check the main or staged build environment and source inputs without
creating output, run the corresponding command.

```sh
perl Archive.pl --check
perl ArchiveNew.pl --check
```

A check requires Perl 5.44.0, runs `pdflatex --version`, uses the adjacent
`kpsewhich` to find the required LaTeX packages, and validates the selected
collection and templates. It exits zero on success and nonzero with a
diagnostic on failure. Use `--source-root` and `--pdflatex` to check explicit
selections. Check mode cannot be combined with `--output` or
`--generate-only`. Actual PDF rendering remains the full build's validation.

From the checkout root, generate either book with the following commands.
Each command creates a timestamped directory under the ignored `builds/` folder.

```sh
perl Archive.pl --output "builds/$(date +%Y%m%d-%H%M%S)"
perl ArchiveNew.pl --output "builds/staged/$(date +%Y%m%d-%H%M%S)"
```

Both commands require a previously nonexistent output path. Outputs inside the
selected source checkout must be below its top-level `builds/` directory,
which Git ignores. Paths outside the checkout remain supported. Relative output
paths resolve from the calling directory. To run from another directory, use
an absolute path to the script and choose the output path accordingly. Paths
with spaces are supported. The builder resolves symlink and `..` components
before checking the destination.
Optional flags are
`--source-root ROOT` (defaults to the wrapper's repository),
`--pdflatex EXECUTABLE` (defaults to `pdflatex` on `PATH`), and
`--generate-only` (write the driver, inventory and attachments without rendering
or claiming a PDF). A build uses a sibling staging directory; after all checked
steps succeed, it renames that directory to the requested output. Failed staging
and pass logs are retained for diagnosis. Existing output is never replaced.

The workspace contains `archive/Archive.tex` or `archivenew/ArchiveNew.tex`,
the PDF after a rendered build, a workspace-root `inventory.json`, per-pass TeX
logs, and
`archive/Auxfiles/<topic>/<problem>/<filename>` (or the staged equivalent)
attachment copies. A `Problems` or `ProblemsNew` symlink points back to the
read-only source for the driver and script listings. Source symlinks in the
selected collection or in the paths to the book templates below the checkout
root are rejected before staging. This prevents links in the source tree from
silently supplying external files. Download actions use
`Auxfiles/...` relative to the PDF's directory, so the PDF and its attachment
tree remain together when the workspace is moved.

The generator discovers canonical source files under the selected checkout's
`Problems/` or `ProblemsNew/` collection. It does not use the historical flat
`old/archive/Auxfiles/` copies as inputs. Current generated
downloads live in the nested `Auxfiles/<topic>/<problem>/` tree beside each
book PDF. The historical flat copies are retained for provenance; they are not
the active downloadable export tree.

The fresh workspace-root `inventory.json` describes that generated workspace.
Checked inventories saved as `books/main/inventory.json` and
`books/staged/inventory.json` retain their exact generated bytes and describe
their original build workspaces. Their source paths resolve against the source
checkout. Their attachment destinations resolve against the original output
workspace root, with `archive/` or `archivenew/` as the book directory.
For the saved main PDF, the corresponding files are now in
`books/main/Auxfiles/<topic>/<problem>/`. Do not resolve recorded output paths
relative to the saved inventory's own parent. Each
attachment record includes its exact filename, role, and SHA-256. Input records
retain exact selected primary and solution filenames,
stable `prob:id:<collection>/<topic>/<problem>/<P-or-S>` references, and any
unique legacy title aliases. Ambiguous title aliases are omitted; a source
reference to one fails preflight and must use a stable ID.

Solution state is recorded as `absent`, `placeholder`, or `nonempty`. Absent
solutions receive a message that no written solution is included. Placeholder
files receive a separate message identifying the placeholder. Nonempty means
only that a file contains material; it does not certify completeness or
correctness. Solution headings and associated solution-script listings remain
present in all three states.

Rendered builds also write `figure-geometry.tsv` beside the PDF. It records
each figure after caller options and intrinsic PDF rotation, including the
graphic and caption total height, the line/page limits, and whether the graphic
was reduced. The renderer preserves aspect ratio and limits the combined figure
and caption height to 0.8 of the text height. This is a fit check for the
current caption and page layout, not a guarantee for arbitrarily long future
captions.

## Maintained and historical books

A fresh main build contains both Problems and Solutions chapters from the
current `Problems/` collection. The retained `old/archive/ArchiveWithSolutions.tex`
and `old/archive/ArchiveWithSolutions.pdf` are earlier collection snapshots,
superseded by this maintained main build. They remain for provenance and are
not supported build entrypoints or current-population oracles.

The staged workflow regenerates from `ProblemsNew/` through `ArchiveNew.pl`;
the saved staged driver is not an input to generation. Use the maintained
commands above to create current drivers in a fresh output workspace. Corrected
generated books incorporate the approved editorial corrections and the
runtime, reference, solution-state, relative-link, and figure-fit repairs. The
retained first-run PDFs and inventories remain comparison evidence; the final
reader and layout review applies to frozen corrected outputs before saved
products are replaced.

## Supported and historical tools

`Archive.pl` and `ArchiveNew.pl` are the maintained public entrypoints. Perl
files under `old/Old and Unused Files/` and EPS conversion helpers are historical;
their syntax compatibility does not make them supported or safe build commands.
The root replacement utilities are separate historical tools, not part of book
building.

## Reader configuration and verification limits

For the tested PDF.js 6.5.438 loopback-HTTP configuration, set its supported
`docBaseUrl` to the loaded PDF URL from the `webviewerloaded` event. Move the PDF
and its matching nested `Auxfiles/` tree together. Generic PDF.js without that
configuration leaves these relative actions unbound. This describes the tested
configuration, not a universal Preview, `file://`, or arbitrary-reader promise;
actual click and download checks remain a separate review of the frozen final
books.

The retained first-run build and its audit remain comparison baselines; corrected
generated outputs contain the approved editorial changes plus runtime,
reference, solution-state, relative-link, and figure-fit repairs. Neither a
successful TeX run nor the editorial correction certifies all mathematics or
MATLAB/Simulink execution. The two ActivLab citations are retained as historical
absolute URLs; they are not local attachment links. The builder resolves
case-only figure names in generated input scope and records the actual filename;
it does not rename teaching files. For strict exact-case verification, use a
case-sensitive Linux filesystem and set `texmf_casefold_search=0` for the build;
TeX may otherwise perform its own case-folded fallback lookup. macOS alone
cannot expose every filename collision.
