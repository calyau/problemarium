# Problemarium

[![][build-badge]][build]
[![][tag-badge]][tag]

[![][logo]][logo-large]

*A curated collection of engineering mathematics problems, with tools to
preserve, organise, and share them*

## About

Problemarium brings together decades of engineering mathematics problems used
and developed by David Trumper for his courses at MIT. The collection connects
mathematical methods with the modelling and analysis of physical systems,
offering exercises for students and examples for educators.

Topics range from first- and second-order systems and differential equations
to signals, transforms, frequency response, and control. Problems explore
mechanical, electrical, fluid, and thermal systems, alongside circuits, motors,
and engineering case studies.

The generated PDF organises the collection by topic, with problems and
available worked solutions in separate chapters. Diagrams, response plots,
and downloadable MATLAB scripts accompany relevant examples, supporting both
analytical reasoning and numerical exploration.

## Quick start for macOS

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

   Run each command after the preceding one succeeds. If you already have
   this checkout, use it instead of cloning again.

3. Generate the main book and open it.

   ```sh
   problemarium_output="$HOME/problemarium-builds/main-$(date +%Y%m%d-%H%M%S)"
   perl Archive.pl --output "$problemarium_output" && \
     open "$problemarium_output/archive/Archive.pdf"
   ```

   Each run needs a new output path outside the checkout. Keep `Archive.pdf`
   with its adjacent `Auxfiles/` directory when sharing the book and downloads.

### Subsequent builds

To rebuild later, open Terminal, repeat the `export PATH=...` command from
step 2, `cd "$HOME/problemarium"`, and repeat step 3:

``` sh
export PATH="$(brew --prefix perl)/bin:/Library/TeX/texbin:$PATH"
cd "$HOME/problemarium"

problemarium_output="$HOME/problemarium-builds/main-$(date +%Y%m%d-%H%M%S)"
perl Archive.pl --output "$problemarium_output" && \
  open "$problemarium_output/archive/Archive.pdf"
```

## SKILL.md

To ask an LLM for help, give it the repository and say:

> Read `docs/skills/generate-pdf/SKILL.md` and regenerate the main PDF.

The [LLM generation skill](docs/skills/generate-pdf/SKILL.md) includes the staged
book, verification, and troubleshooting.

## Build notes

- The PDF lives at `archive/Archive.pdf` (or `archivenew/ArchiveNew.pdf`) beside
  that book's nested `Auxfiles/<topic>/<problem>/<filename>` tree. 
- `inventory.json` uses source paths relative to the source checkout and attachment
  destinations relative to the output workspace; PDF download actions are relative to 
  the PDF itself.
- A rendered build also records per-figure fit geometry beside the PDF.
- Inventory distinguishes absent, placeholder, and nonempty solution files; nonempty
  does not certify an answer. `--source-root ROOT` selects another
  checkout; `--pdflatex EXECUTABLE` selects the TeX executable.
- `--generate-only` creates the driver, inventory, and attachments without claiming
  a PDF build.
- See [`docs/BUILDING.md`](docs/BUILDING.md) for saved-inventory path bases, active
  nested downloads, and the tested PDF.js relative-action configuration.
- Corrected generated books incorporate the approved editorial corrections and runtime,
  reference, solution-state, relative-link, and figure-fit repairs; the retained
  first-run books and audits remain comparison evidence. This describes generated
  outputs, not byte-for-byte preservation of every published page or certification
  of all mathematics.
- The scripts in `old/Old and Unused Files/` and EPS conversion helpers are historical
  and are not supported build commands.


## Repository layout

| Location | Contents |
| --- | --- |
| `Problems/` | Main collection of problem statements, solutions, figures and scripts. |
| `ProblemsNew/` | Staged collection of candidate additions. |
| [books/main](books/main/) | Main templates, saved PDF/driver/inventory and current downloads. |
| [books/staged](books/staged/) | Staged templates and saved PDF/driver/inventory. |
| [docs](docs/) | Current project documentation and LLM instructions. |
| [old](old/README.md) | Historical manuals, unused material, superseded book and build files. |

Both books are maintained. The old directory names `archive/` and
`archivenew/` referred to the main and staged book workspaces. Fresh Perl
builds still use those output paths, as shown above. In this checkout their
templates and saved products now live under `books/`.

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

[//]: ---Named-Links---

[logo]: assets/images/problemarium-y250.png
[logo-large]: assets/images/problemarium.png
[build]: https://github.com/calyau/problemarium/actions/workflows/ci.yml
[build-badge]: https://github.com/calyau/problemarium/actions/workflows/ci.yml/badge.svg
[crate]: https://crates.io/crates/tbd
[crate-badge]: https://img.shields.io/crates/v/tbd.svg
[docs]: https://docs.rs/tbd/
[docs-badge]: https://img.shields.io/badge/rust-documentation-blue.svg
[tag-badge]: https://img.shields.io/github/tag/calyau/problemarium.svg
[tag]: https://github.com/calyau/problemarium/tags
