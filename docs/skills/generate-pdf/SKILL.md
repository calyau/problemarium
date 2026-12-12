---
name: generate-pdf
description: Regenerate and verify Problemarium's main or staged PDF with the maintained Perl release builders or the branch-local Rust CLI. Use for local book generation, setup checks, and build failure diagnosis.
---

# Generate a Problemarium PDF

## Rust builder candidate

If the selected checkout is on `release/2.0.x`, read the
[Rust CLI guide](../../CLI.md) before building. That branch has a Rust
candidate for the main book. S1 preserved the frozen 408492d Perl behavior; S2
also checks the candidate against current `main` at fc63ef9. Run its
read-only readiness command with `cargo run --locked -- --format json check
--source-root ROOT`, then use
`cargo run --locked -- --format json build --source-root ROOT --output NEW_DIR`
for a rendered build. Use `--generate-only` only when a PDF is not requested.
Checkout-local Rust outputs must be new children below `ROOT/builds/` and
disjoint from selected inputs; external output is also supported. Report its
`rendered` field accurately. Do not describe this branch-local candidate as the
maintained Perl release workflow or as a published release.

For the maintained Perl release checkout, continue with the instructions
below.

Use this skill when David or another maintainer asks you to regenerate a book.
Resolve paths relative to the checkout containing this file. The public scripts
find their shared builder through `FindBin` and can run from any working directory.

Read [the build contract](../../BUILDING.md) before generation. Use
[setup.md](setup.md) for a new machine or missing dependencies and
[troubleshooting.md](troubleshooting.md) when a command fails.

## Establish the source and tools

Run from the intended checkout and retain the results for the final report.

```sh
git branch --show-current
git rev-parse HEAD
git status --short
perl Archive.pl --check
```

The check reports the Perl and TeX actually used by the builder. On macOS,
the scripts add the standard Homebrew Perl and MacTeX directories as PATH
fallbacks for their own process and restart under Homebrew Perl 5.44.0 when
the initial interpreter is older. This also happens during ordinary builds.
The invoking shell's PATH stays as it was. For the staged book, use
`perl ArchiveNew.pl --check`.

Use the maintained `release/1.1.x` checkout with Perl 5.44.0. If working from an
explicitly supplied snapshot or different branch, record its identity and check
that it contains these maintained entrypoints before proceeding. The published
`1.0.0` snapshot contains historical generators. A missing remote branch is a
handoff problem; see [setup.md](setup.md).

Retain existing source edits and report that they are part of the build.
An output directory must be new. Use the selected checkout's top-level
`builds/` directory for local outputs; external output directories also work.
Other destinations inside the selected source checkout are rejected.
Run one build at a time per destination. The Perl builder still has a known
publication race if another process creates that destination during a build.

Use `Archive.pl` for the main `Problems/` collection or `ArchiveNew.pl` for the
staged `ProblemsNew/` collection. A request for “the PDF” normally means the main
book. Both builders include Problems and Solutions chapters. Whole-collection
generation is the maintained interface.

## Generate

After setup, run these commands from the checkout. `set -e` in the subshell
stops this sequence if a prerequisite or the builder fails. The relative
output paths create timestamped directories inside the checkout's ignored
`builds/` directory. For subsequent runs,
return to the same checkout directory first.

```sh
(
  set -e
  problemarium_output="builds/$(date +%Y%m%d-%H%M%S)"
  test ! -e "$problemarium_output" && test ! -L "$problemarium_output"
  perl Archive.pl --output "$problemarium_output"
  test -s "$problemarium_output/archive/Archive.pdf"
  printf '%s\n' "$problemarium_output/archive/Archive.pdf"
)
```

For the staged book, use the corresponding sequence.

```sh
(
  set -e
  problemarium_output="builds/staged/$(date +%Y%m%d-%H%M%S)"
  test ! -e "$problemarium_output" && test ! -L "$problemarium_output"
  perl ArchiveNew.pl --output "$problemarium_output"
  test -s "$problemarium_output/archivenew/ArchiveNew.pdf"
  printf '%s\n' "$problemarium_output/archivenew/ArchiveNew.pdf"
)
```

The builder makes missing output parents, creates a sibling staging directory,
writes the driver/inventory/downloads, and invokes `pdflatex` three times with
`-no-shell-escape -halt-on-error -interaction=nonstopmode`. After final reference
checks, it publishes the completed workspace. Existing output paths are rejected
at startup. Source symlinks in the selected collection or template paths are
rejected before staging.

Use the exact output path printed by the sequence for verification. The variable
above is scoped to its subshell. To use the examples below, set
`problemarium_output` to that printed path's workspace directory in your shell.

| Option | Use |
| --- | --- |
| `--check` | Check the selected environment and sources without writing output. Accepts `--source-root` and `--pdflatex`; rejects `--output` and `--generate-only`. |
| `--output NEW_DIR` | Required fresh workspace. Inside the selected checkout, use a path below `builds/`. External directories also work. |
| `--source-root ROOT` | Read a different source checkout. Record that checkout's Git identity and edits as well. |
| `--pdflatex EXECUTABLE` | Select TeX explicitly, including an absolute path containing spaces. |
| `--generate-only` | Produce driver, inventory, and downloads without rendering a PDF. Label this result as generation only. |
| `--help` | Inspect the public command syntax. |

## Verify the result

The public command must exit zero and the expected PDF must be nonempty.
For the main book, the paths below resolve from the output workspace.

| Artifact | Main | Staged |
| --- | --- | --- |
| PDF | `archive/Archive.pdf` | `archivenew/ArchiveNew.pdf` |
| Generated driver | `archive/Archive.tex` | `archivenew/ArchiveNew.tex` |
| Inventory | `inventory.json` | `inventory.json` |
| Fit geometry | `archive/figure-geometry.tsv` | `archivenew/figure-geometry.tsv` |
| TeX pass logs | `archive/pdflatex-pass-{1,2,3}.log` | `archivenew/pdflatex-pass-{1,2,3}.log` |
| Downloads | `archive/Auxfiles/<topic>/<problem>/` | `archivenew/Auxfiles/<topic>/<problem>/` |

Parse the inventory with Perl's bundled JSON module to check the population.

```sh
perl -MJSON::PP -e '
  local $/;
  open my $fh, "<:raw", $ARGV[0] or die "$ARGV[0]: $!";
  my $inventory = decode_json(<$fh>);
  printf "%s: %d topics, %d problems, %d attachments\n",
    $inventory->{collection}, $inventory->{topics}, $inventory->{problems},
    scalar @{$inventory->{attachments}};
' "$problemarium_output/inventory.json"
```

The reviewed baseline at `3eb0f94` has 213 main problems in 20 topics and 40
downloads, plus one staged problem in one topic with zero downloads. Its main
book has 683 pages and its staged book has six. Check discrepancies against
the selected source and TeX version, including authorized additions or edits.

For attachment verification, parse `inventory.json` and hash each
`attachments[].destination` with SHA-256. Resolve destinations from the workspace
root and compare against `attachments[].sha256`. Each corresponding
`attachments[].source` resolves from the selected source checkout.
For filenames, solution states, reference IDs, and saved-inventory path bases,
use [BUILDING.md](../../BUILDING.md).

Review the final TeX pass log. The builder rejects undefined references,
multiply defined labels, and duplicate PDF destinations, but a successful
build can retain other TeX warnings. On a new TeX installation, inspect page
layout and affected figures. If Poppler is available, use `pdfinfo` for page
count and `pdftotext -layout` for content checks. Open or render the PDF when
visual inspection is available, and state any visual check you could not do.

Compare Git status with the initial status. Report the source commit/edits,
Perl and TeX versions reported by `--check`, command and exit status, PDF path, inventory totals,
warnings, and the verification actually performed. PDF hashes can differ with
TeX versions, timestamps, and platforms. Complete mathematical review and
MATLAB execution are separate assessments.

## Handoff

Share the PDF and its adjacent nested `Auxfiles/` tree together. Include
`inventory.json` at the workspace root if sharing verification metadata. The
workspace's `Problems` or `ProblemsNew` symlink still points to the original
checkout and is used for rebuilding. Rebuild from the repository on a new
machine rather than relying on that symlink in a moved workspace.

PDF download actions are relative to the PDF. Use the tested PDF.js setup in
[BUILDING.md](../../BUILDING.md#reader-configuration-and-verification-limits)
when checking downloads. Opening the PDF in Preview establishes readability;
check download behavior separately in a supported viewer.

Ordinary regeneration writes fresh external output. Replacing the checked-in
books, changing teaching sources, committing, and publishing require the scope
of the maintainer's actual request. Preserve credits and deferred David-owned
questions in [the source records](../../provenance/HISTORICAL-ISSUES.md).
