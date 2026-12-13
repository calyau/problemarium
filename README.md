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

## Quick start

The supplied Rust source checkout includes an unreleased builder for the main
book on macOS and Linux. There is no published Rust binary or install package.
The project pins Rust and Cargo; setup instructions explain how to build from
source and how a compiled command uses TeX.

Replace `/path/to/problemarium` with the path to your supplied source checkout.
The `check` command must succeed before the build step continues. The output
path is new for each run and keeps the PDF beside its downloads.

```sh
(
  set -e
  cd /path/to/problemarium
  cargo build --locked --release
  ./target/release/problemarium check --source-root "$PWD"
  PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
  ./target/release/problemarium build \
    --source-root "$PWD" \
    --output "$PROB_OUTPUT"
  printf 'PDF: %s\n' "$PROB_OUTPUT/archive/Archive.pdf"
)
```

The source build needs Rust/Cargo 1.95. A built command does not need Cargo,
Rust, or Git at runtime. Read [setup](docs/skills/generate-pdf/setup.md) for
the source-build, TeX-runtime, and development-comparison prerequisites. Use
[`docs/CLI.md`](docs/CLI.md) for commands and results,
[`docs/CONFIGURATION.md`](docs/CONFIGURATION.md) for supported settings, and
[`docs/BUILDING.md`](docs/BUILDING.md) for output and inventory details.
`--generate-only` prepares the driver and downloads without producing a PDF;
`check` validates readiness without creating a build workspace.

The checked-in [main book](books/main/) and
[candidate-additions book](books/staged/) are saved products. A fresh Rust
build writes to a new output workspace; it does not replace those saved books.
For the maintained Perl main and staged workflows, see the separate
[Perl guide](docs/PERL.md).

## Ask an LLM to build the main book

Give the LLM the source checkout and ask it to read
[`docs/skills/generate-pdf/SKILL.md`](docs/skills/generate-pdf/SKILL.md). The
skill covers readiness, safe output selection, verification, and the information
to include when handing back a PDF.

## Build notes

- A Rust output workspace contains `archive/Archive.tex`, a rendered
  `archive/Archive.pdf` when rendering was requested and succeeded, a
  workspace-root `inventory.json`, `build-record.json`, TeX logs and nested
  `archive/Auxfiles/<topic>/<problem>/<filename>` downloads.
- Keep the PDF with its adjacent `Auxfiles/` directory when sharing it. The
  tested PDF.js relative-link configuration and its limits are described in
  [`docs/BUILDING.md`](docs/BUILDING.md).
- Inventory records distinguish absent, placeholder, and nonempty solution
  files. Nonempty means material is present; it does not certify an answer.
  Stable problem/solution IDs are separate from unique legacy title aliases.
- A Rust `--generate-only` result contains no PDF claim. A successful TeX run
  and figure-fit record do not certify all mathematics or MATLAB execution.
- Corrected books incorporate the authorized editorial, runtime, reference,
  solution-state, relative-link, and figure-fit changes. Retained first-run books
  and audits remain comparison evidence. This does not claim byte-for-byte
  preservation of every published page.
- The Perl replacement and archive-import tools are separate maintenance tools;
  they are not subcommands of the Rust book builder.

## Repository layout

| Location | Contents |
| --- | --- |
| `Problems/` | Main collection of problem statements, solutions, figures, and scripts. |
| `ProblemsNew/` | Candidate additions, used by the maintained Perl staged-book workflow. |
| [books/main](books/main/) | Main templates and saved PDF/driver/inventory/downloads. |
| [books/staged](books/staged/) | Templates and saved PDF/driver/inventory for candidate additions to the main collection. |
| [docs](docs/) | Current project documentation and usage guides. |
| [old](old/README.md) | Historical manuals, unused material, and superseded products. |

Fresh build workspaces continue to use `archive/` for the main book and
`archivenew/` for the staged Perl book. In the repository, current templates
and saved products live under `books/`; see the
[layout history](old/README.md).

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
