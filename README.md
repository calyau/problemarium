# Problemarium

A curated collection of engineering mathematics problems, with tools to
preserve, organise, and share them.

This repository starts with David Trumper's surviving MIT problem archive.
The published **1.0.0** snapshot preserves that archive's original directory
structure and file contents as a foundation for future work. This maintained
branch includes reviewed repairs to the root generators and selected book
content; historical generator variants remain preserved as archive material
and are not supported build commands. A downloadable binary CLI for maintaining
and exploring the collection remains a separate future goal.

## Quick start for David on macOS

The maintained Perl script reads the problem collection, assembles the Problems
and Solutions chapters, copies the downloadable scripts, and runs LaTeX three
times to produce the book. Build results go in a separate directory.

1. Install [Homebrew](https://brew.sh/) if needed, following its displayed
   **Next steps** to enable `brew` in Terminal. Then install Git, Perl, and the
   full TeX distribution. Skip the MacTeX install if you already have a full
   working MacTeX installation.

   ```sh
   brew install git perl
   brew install --cask mactex-no-gui
   ```

   Perl **5.44.0** is the tested version and the Homebrew version checked on
   2026-12-08. [Setup details](docs/skills/generate-pdf/setup.md) cover version
   checks and an exact-version alternative.

2. In Terminal, enable the tools for this session and get the Perl branch.

   ```sh
   export PATH="$(brew --prefix perl)/bin:/Library/TeX/texbin:$PATH"
   perl -e 'die "Expected Perl 5.44.0, got $^V\n" unless $^V eq v5.44.0; print "Perl $^V ready\n"'
   pdflatex --version
   git clone --branch release/1.1.x --single-branch https://github.com/calyau/problemarium.git "$HOME/problemarium"
   cd "$HOME/problemarium"
   ```

   Run each command after the preceding one succeeds. This checkout command
   requires Duncan to publish `release/1.1.x` to GitHub first. If Git reports
   that the branch is missing, ask Duncan for that branch before continuing.
   If you already have this checkout, use it instead of cloning again.

3. Generate the main book and open it.

   ```sh
   problemarium_output="$HOME/problemarium-builds/main-$(date +%Y%m%d-%H%M%S)"
   perl Archive.pl --output "$problemarium_output" &&
     open "$problemarium_output/archive/Archive.pdf"
   ```

   Each run needs a new output path outside the checkout. Keep `Archive.pdf`
   with its adjacent `Auxfiles/` directory when sharing the book and downloads.

To rebuild later, open Terminal, repeat the `export PATH=...` command from
step 2, `cd "$HOME/problemarium"`, and repeat step 3.

To ask an LLM for help, give it the repository and say
“Read `docs/skills/generate-pdf/SKILL.md` and regenerate the main PDF.”
The [LLM generation skill](docs/skills/generate-pdf/SKILL.md) includes the staged
book, verification, and troubleshooting.

## Copyright and credits

Copyright © David Trumper and the respective contributors.

The mathematics, problems, solutions, figures, MATLAB models and other teaching
material are credited to **David Trumper <trumper@mit.edu>**, with contributions
from his students and **MIT mechanical engineering faculty**. We also acknowledge
a **succession of teaching assistants** for their fixes and improvements to the
problem sets over the years.

The historical archive also credits:

- **Ross Hatton** (also spelled **Ross Hatten** in the original files), for
  creating the original archive scripts and documentation.
- **Larry Hawe**, for modifications to the archive scripts and documentation,
  and contributions to MATLAB teaching material.
- **Justin Verdirame**, for MATLAB solution material.
- **David Cuff**, for contributions to the historical archive workflow; the
  Windows launchers preserved in the published `1.0.0` snapshot refer to his
  working environment.
- **Rainer Hillebrand**, for the replacement utilities included in the archive.
  Their original notices and usage terms are preserved in the source files.

David Trumper confirmed the contributor list, as relayed by Duncan McGreggor
on 2026-11-04. Historical source credits remain intact; [.mailmap](.mailmap)
normalises the Hatton/Hatten spelling in Git's contributor display.
See [contributor provenance](docs/provenance/CONTRIBUTORS.md) for the evidence
and the scope of the reconstructed Git credits.

## License

The repository includes an [MIT License](LICENSE). Imported material also retains
its original copyright notices, source acknowledgements and any separately stated
terms, including those in `replace.pl` and `larryreplace.pl`.

## Archive provenance

See [import provenance](docs/provenance/IMPORT.md) for the timestamp reconstruction,
file manifest and preservation checks. The Git history reconstructs the surviving
snapshot from file modification times; it is not recovered original history.

## Rebuilding the books

The maintained entrypoints are `Archive.pl` for `Problems/` and `ArchiveNew.pl`
for the staged `ProblemsNew/` collection. The supported build targets are macOS
and Linux; the Windows launchers from the published 1.0.0 snapshot are retired
from this branch. Use Perl 5.44.0 and a TeX installation with `pdflatex` available
on `PATH`:

```sh
perl Archive.pl --output /path/to/new-main-build
perl ArchiveNew.pl --output /path/to/new-staged-build
```

Each output path must be new. The builder reads sources without changing them.
The PDF lives at `archive/Archive.pdf` (or `archivenew/ArchiveNew.pdf`) beside
that book's nested `Auxfiles/<topic>/<problem>/<filename>` tree. `inventory.json`
uses source paths relative to the source checkout and attachment destinations
relative to the output workspace; PDF download actions are relative to the PDF
itself. A rendered build also records per-figure fit geometry beside the PDF.
Inventory distinguishes absent, placeholder, and nonempty solution files;
nonempty does not certify an answer. `--source-root ROOT` selects another
checkout; `--pdflatex EXECUTABLE` selects the TeX executable. `--generate-only`
creates the driver, inventory, and attachments without claiming a PDF build. See
[`docs/BUILDING.md`](docs/BUILDING.md) for saved-inventory path bases, active
nested downloads, and the tested PDF.js relative-action configuration. Corrected
generated books incorporate the approved editorial corrections and runtime,
reference, solution-state, relative-link, and figure-fit repairs; the retained
first-run books and audits remain comparison evidence. This describes generated
outputs, not byte-for-byte preservation of every published page or certification
of all mathematics. The scripts in `Old and Unused Files/` and EPS conversion
helpers are historical and are not supported build commands.

## Maintenance and source records

The literal replacement utilities default to a diff-only dry run and require an
explicit recovery directory to apply changes. The archive import helper has an
explicit source/destination interface and a read-only verification mode; this
project exercised it only on throwaway snapshots. See
[`docs/MAINTENANCE.md`](docs/MAINTENANCE.md) for commands and safety boundaries,
[`docs/provenance/HISTORICAL-ISSUES.md`](docs/provenance/HISTORICAL-ISSUES.md)
for deferred David-owned questions, and
[`docs/provenance/SOURCE-NOTICES.md`](docs/provenance/SOURCE-NOTICES.md) for
retained source labels and notices.
