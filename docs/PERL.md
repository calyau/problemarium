# Maintained Perl book workflow

The Perl wrappers are the maintained 1.1 release workflow for the main and
staged books. They are separate from the Rust command, which currently builds
the main profile only. Use this guide when a maintainer asks specifically for
the Perl workflow, or when building the staged `ProblemsNew/` collection.

From the repository root, inspect the available options and check the selected
inputs and TeX environment:

```sh
perl Archive.pl --help
perl Archive.pl --check
perl ArchiveNew.pl --help
perl ArchiveNew.pl --check
```

Each wrapper accepts `--source-root ROOT` and `--pdflatex EXECUTABLE` with
`--check` or `--output NEW_DIR`; each also supports `--generate-only` with an
output. The staged wrapper selects `ProblemsNew/`. The actual help text is the
authority for the supported spelling and combinations. Check mode creates no
output and cannot be combined with `--output` or `--generate-only`.

## Build the main book

Choose a previously nonexistent output path. A checkout-local Perl output
belongs under `builds/`:

```sh
PROB_OUTPUT="$PWD/builds/perl-main-$(date +%Y%m%d-%H%M%S)"
perl Archive.pl --output "$PROB_OUTPUT"
test -s "$PROB_OUTPUT/archive/Archive.pdf"
printf 'PDF: %s\n' "$PROB_OUTPUT/archive/Archive.pdf"
```

## Build the staged book

```sh
PROB_OUTPUT="$PWD/builds/perl-staged-$(date +%Y%m%d-%H%M%S)"
perl ArchiveNew.pl --output "$PROB_OUTPUT"
test -s "$PROB_OUTPUT/archivenew/ArchiveNew.pdf"
printf 'PDF: %s\n' "$PROB_OUTPUT/archivenew/ArchiveNew.pdf"
```

For either book, `--source-root` selects another source checkout and
`--pdflatex` selects the TeX executable. Relative `--source-root` and
`--output` paths resolve from the caller's current working directory. Relative
checkout-local outputs belong below that checkout's `builds/`; absolute external
outputs are also supported. `PROB_OUTPUT` is a shell variable passed to
`--output`; it is not read automatically by either wrapper. A fresh output is
required for each build. `--generate-only` copies the driver, inventory, and
attachments without rendering a PDF; report that result as generation only.

The Perl workflow uses Perl 5.44.0 and a TeX Live installation with the book's
required packages. On macOS, the wrappers add standard Homebrew Perl and
`/Library/TeX/texbin` locations as fallbacks for their own process and restart
under Homebrew Perl 5.44.0 when needed. Existing PATH entries take priority for
TeX; an explicit `--pdflatex` path is authoritative. On Linux, provide the
selected Perl and TeX tools directly. Official installation references include
[Homebrew Perl](https://formulae.brew.sh/formula/perl),
[MacTeX](https://www.tug.org/mactex/), and
[TeX Live](https://www.tug.org/texlive/acquire.html).

## Perl output and source-link limits

Perl output workspaces use `archive/` for the main book or `archivenew/` for
the staged book, with the PDF, driver, logs and nested `Auxfiles/` beneath the
book directory. The workspace also contains `inventory.json`. The generated
`Problems` or `ProblemsNew` entry is a symlink to the selected source checkout,
so a moved workspace cannot rebuild from that link after its source checkout is
unavailable. Rebuild from a usable source checkout instead. Symlinks in the
selected collection or template paths are rejected by the Perl builder.

The Perl publication path checks that the requested output does not exist,
then later publishes by rename. A competing process that creates that output
between the check and rename can race with publication on systems where rename
replaces an existing destination. Do not run concurrent Perl builds for the
same output name; choose distinct fresh paths. This documented Perl limitation
does not describe the Rust builder's separate no-replace publication path.

Keep the PDF together with its matching nested `Auxfiles/` directory when
sharing a workspace. Saved books and their inventories under `books/main/` and
`books/staged/` describe their original build workspaces; they are historical
records, not automatically updated by a fresh run. See
[BUILDING.md](BUILDING.md) for current inventory meanings and the tested
relative-link reader configuration.

The Rust main-book command and its setup are described in the
[CLI guide](CLI.md) and [setup guide](skills/generate-pdf/setup.md). The
replacement and import utilities are separate maintenance tools described in
[MAINTENANCE.md](MAINTENANCE.md); they are not Perl book-builder subcommands.
