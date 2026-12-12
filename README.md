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

For more details on the project and its history, see [Project history](docs/PROJECT-HISTORY.md).

## Rust builder candidate

The `release/2.0.x` branch also contains a Rust command-line builder for the
main book. Its first slice preserves the frozen 408492d Perl behavior; the
current candidate is also checked against a fresh archive of `main` at fc63ef9
and real TeX output. The Perl command below remains the maintained release
workflow; the Rust candidate has separate [setup and CLI instructions](docs/CLI.md).

## Quick start for macOS

The maintained Perl script reads the problem collection, assembles the Problems
and Solutions chapters, copies the downloadable scripts, and runs LaTeX three
times to produce the book. Build results go under `builds/` in your clone.

1. Install [Homebrew](https://brew.sh/) if needed, following its displayed
   **Next steps** to enable `brew` in Terminal. Then install Git, Perl, and the
   full TeX distribution. Skip the MacTeX install if you already have a full
   working MacTeX installation. In Terminal, go to the folder where you want
   to keep the project before running these commands. Git creates a new
   `problemarium` directory there.

   ```sh
   brew install git perl
   brew install --cask mactex-no-gui
   git clone --branch release/1.1.x --single-branch https://github.com/calyau/problemarium.git
   cd problemarium
   ```

   Perl **5.44.0** is the tested version and the Homebrew version checked on
   2026-12-08. [Setup details](docs/skills/generate-pdf/setup.md) cover version
   checks and an exact-version alternative.

   Run each command after the preceding one succeeds. If you already have
   this checkout, use it instead of cloning again.

2. Check that everything is ready.

   ```sh
   perl Archive.pl --check
   ```

   The script finds Homebrew Perl and MacTeX automatically. It checks Perl,
   LaTeX, the required packages, and the main collection, then reports whether
   it is ready to build. A successful check looks like this.

   ```text
   Perl v5.44.0 (/opt/homebrew/Cellar/perl/5.44.0/bin/perl5.44.0)
   TeX /Library/TeX/texbin/pdflatex
   pdfTeX 3.14159265-2.6-1.40.21 (TeX Live 2020)
   LaTeX packages available
   Source /path/to/your/problemarium
   213 problems in Problems
   Ready to generate the PDF.
   ```

   Your tool paths, TeX version, and source path may differ. Review the output
   and continue to step 3 only when it ends with **“Ready to generate the PDF.”**
   If the check reports an error,
   stop and resolve it before continuing. The
   [troubleshooting guide](docs/skills/generate-pdf/troubleshooting.md) explains
   common failures.

3. Generate the main book and open it.

   ```sh
   PROB_OUTPUT="builds/$(date +%Y%m%d-%H%M%S)"
   perl Archive.pl --output "$PROB_OUTPUT" && \
     open "$PROB_OUTPUT/archive/Archive.pdf"
   ```

   This creates a timestamped output directory under `builds/` in your clone.
   Each run needs a new output path. Git ignores `builds/`.
   Keep `Archive.pdf` with its adjacent `Auxfiles/` directory when sharing the
   book and downloads.

### Subsequent builds

To rebuild later, open Terminal, return to the same clone directory you
created above, and run:

``` sh
PROB_OUTPUT="builds/$(date +%Y%m%d-%H%M%S)"
perl Archive.pl --output "$PROB_OUTPUT" && \
  open "$PROB_OUTPUT/archive/Archive.pdf"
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
| [books/staged](books/staged/) | Templates and saved PDF/driver/inventory for candidate additions to the main collection. |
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
