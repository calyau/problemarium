# Diagnose a PDF build

For the branch-local Rust candidate on `release/2.0.x`, see its
[CLI and result guide](../../CLI.md). That guide describes structured error
codes, retained staging evidence, exit statuses, and tool prerequisites. The
table below applies to the maintained Perl release workflow.

Keep the failing command, exit status, source identity, and relevant log.
Use the maintained public generator when retrying, with a fresh output path.
This keeps all three TeX passes and the final reference checks in the workflow.

| Symptom | Action |
| --- | --- |
| `brew: command not found` | Follow Homebrew's post-install shell setup, then start a new Terminal session. |
| Check reports an older Perl | The bootstrap could not find standard Homebrew Perl 5.44.0. Install it, or activate Perl 5.44.0 with perlbrew as in [setup.md](setup.md), then rerun `perl Archive.pl --check`. |
| Git reports the remote branch is missing | Ask Duncan for the published `release/1.1.x` branch or the maintained checkout. |
| Clone destination already exists | Inspect the existing checkout. Select a fresh clone path if another copy is needed. |
| `cannot find pdflatex` | Install MacTeX on macOS or TeX Live on Linux. For a nonstandard installation, pass `--pdflatex /absolute/path/to/pdflatex`. |
| Check reports missing `kpsewhich` or a LaTeX package | Use a complete TeX installation. Check expects `kpsewhich` beside the selected `pdflatex`. Install any named missing package, then repeat `--check`. |
| `output already exists` | Select a new output directory. Even an empty directory is already an output. |
| `output inside the source checkout must be below .../builds/` | From the checkout root, use `builds/<new-build>/`. External directories also work. Symlink and `..` components are resolved before the destination is checked. |
| `source symlink is not supported` | Inspect the reported path and obtain the intended real source file or directory from the maintainer. |
| Missing input, figure, malformed ID, or case ambiguity | Check the selected source and exact filenames. A source correction needs the maintainer's content scope. |
| `pdflatex pass N ...` | Open the retained pass log named in the diagnostic. Find the first TeX error and its context. |
| Final TeX pass has unresolved or duplicate references | Inspect the retained final log and offending source. Ambiguous title aliases need the stable problem/solution ID described in [BUILDING.md](../../BUILDING.md). |
| `generate-only` produced no PDF | Run a rendered build to a different fresh output directory, omitting `--generate-only`. |
| Text such as accented characters looks corrupted | The teaching sources and headers use Windows-1252. Inspect their original bytes and encoding before any edit. |
| PDF opens but script download does nothing | Keep the nested `Auxfiles/` beside the PDF and check the viewer's relative-action support. Use the documented PDF.js configuration for download verification. |

## Locate retained build evidence

A failed build can leave a sibling `.problemarium-build-XXXXXX/` directory
beside the requested output path. The error usually names the relevant log,
such as `archive/pdflatex-pass-1.log`. Failure before staging can leave no
workspace. Preserve the failed workspace while diagnosing the cause.

Read the relevant log directly. Find the first error such as a line beginning
with `!`, `LaTeX Error`, or an emergency stop, then inspect surrounding lines
and the named source. Missing TeX packages belong to environment setup.
Unsupported or incorrect source content belongs to a separately scoped source
fix. TeX diagnostics and filenames may wrap across lines.

The historical `ArchiveHeader.tex` comment says it is overwritten, but the
maintained generator actually reads and copies this file as an input. Treat
the headers under `books/main/` and `books/staged/` as source templates. A successful
build writes its generated driver and outputs into the new workspace.

## Compare a regenerated book

Compare inventories as parsed JSON, since JSON object key order can differ.
PDF metadata, fonts, page layout, and hashes can vary with TeX versions.
If a rebuild differs unexpectedly, compare source identity, driver, selected
filenames, population, references, attachment hashes, text, and page layout.
Use the checked-in inventory as a baseline only when building matching sources.

The last reviewed main product and its exact scope are recorded in
[the DiffEq1 correction record](../../changes/2026-11-05-diffeq1-corrections.md).
That record refers to its historical build environment. A current TeX release
needs its own execution and layout checks.

Use the same source and toolchain when isolating a regression. Report unresolved
warnings and the exact checks performed with the delivered PDF.
