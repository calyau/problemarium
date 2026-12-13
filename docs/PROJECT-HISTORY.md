# Project history

Problemarium grew out of David Trumper's wish to share a career's worth of
engineering mathematics problems with students and educators, wherever they
are. This page follows the collection from its MIT teaching roots through the
maintained books and the unreleased Rust main-book builder.

## The original archive and book generator

The surviving archive already contained a substantial publishing system.
Individual LaTeX problem files were organized by topic, with related figures,
solutions, and scripts kept alongside them. Programs assembled those files into
a book. A separate `ProblemsNew/` collection provided a place for candidate
additions to the main collection.

The surviving archive credits Ross Hatton, whose name also appears as Ross
Hatten, with the original publishing tools and documentation, and Larry Hawe
with subsequent modifications. The historical documentation described the
move to a topic-based book and the use of fixed problem identifiers when new
material was added. Those materials remain in the archive. See
[contributor records](provenance/CONTRIBUTORS.md).

## Preserving the collection in 1.0

The modern repository began with a November 2, 2026 import of David's surviving
archive. The import retained all 1,854 original files, including source material,
generated books, earlier tools, and working files. The `1.0.0` snapshot,
prepared on November 4, preserved their original directory structure and bytes.
The repository then treated the original tools as preserved archive material
while a new command remained a future goal. The original README remains
available at that tag:
[the 1.0.0 README](https://github.com/calyau/problemarium/blob/1.0.0/README.md).

The reconstructed Git history places surviving file versions in modification-
time order. It records the preserved snapshot chronologically; it does not
recover the original sequence of development edits. Modification times are
ordering evidence, not proof of original creation, authorship, or unavailable
intermediate revisions.

David confirmed the contributor list, as relayed by Duncan on November 4. The
repository credits the teaching material to David and the respective
contributors. Surviving notices supplied individual tooling credits, and
`.mailmap` provides a consistent display for Hatton/Hatten name variants. The
detailed record explains the attribution corrections made before the initial
publication. See [copyright and credits](../README.md#copyright-and-credits)
and [contributor provenance](provenance/CONTRIBUTORS.md).

## Restoring the publishing workflow in 1.1

The next step made the existing collection reliably usable before replacing
its tools. An assessment of the publishing system, typesetting sources, problem
files, and numerical examples identified software defects and editorial
questions. The 1.1 series restored book generation on macOS and Linux.

The repairs covered source and output boundaries, filename and encoding
handling, scoped references, figure fitting, and downloadable script paths.
Missing, placeholder, and nonempty solutions gained distinct representations
in the inventory and book. Selected MATLAB examples received runtime fixes and
GNU Octave checks. The maintained main book includes Problems and Solutions
chapters, and a separate saved book represents the candidate collection. See
[current building guidance](BUILDING.md) and
[MATLAB and Octave checks](MATLAB.md).

Targeted teaching-source corrections were authorized and applied in this
period. Both higher-order-system statements now include the first-derivative
coefficient term in their fourth-order equations. Differential Equations 2 and
3 plot titles now use `10000` rather than `1000` for the final equation
coefficient, matching their stated models. Differential Equations 2 has five
unique ordered part labels, the figure annotation is `t=0.1 s`, and the absent
envelope-bound answer is explicitly identified rather than invented. Differential Equations 1 restores the missing plus sign in the
solution substitution and identifies the existing plot script by its correct
name, `diffplot1sol.m`. These were scoped corrections; they do not certify all
mathematics or imply that David personally made or reviewed them. Their detailed
dated proof remains in historical revisions and planning records.

The Windows launchers were retired as the maintained platform set settled on
macOS and Linux. Their original versions remain recoverable from `1.0.0`. The
main and candidate books were rebuilt with their associated downloads, and the
published instructions became clearer for maintainers and readers.

## Clearer organization

In December 2026, the repository layout was simplified. Maintained templates
and saved products moved to `books/main/` and `books/staged/`. The latter holds
candidate additions to the main collection. Historical manuals, unused
material, a superseded book, and old build files moved into `old/`, while
`docs/` became the home for current project documentation.

Historical saved workspaces use the established `archive/` name for the main
book and `archivenew/` for candidate additions. The Rust builder uses these
profile-specific output trees. In the repository, current templates and saved
products live under `books/`; see the [layout and move record](../old/README.md).

## Maintenance and source records

The current Rust commands check and build from teaching-source inputs without
editing them. Tools for creating or editing problem and topic sources are not
yet implemented. See [maintenance boundaries](MAINTENANCE.md).

Two historical issue-register questions and an absent-solution entry remain
open for clarification with David. Source labels, acknowledgements, and
original source terms also have retained records. These distinguish the
repository's software-license statement, surviving notices, and questions
awaiting content-owner clarification. See [historical questions](provenance/HISTORICAL-ISSUES.md)
and [source notices](provenance/SOURCE-NOTICES.md).

## Rust main-book builder in 2.0 development

The supplied 2.0 development source checkout includes an unreleased Rust
command that builds the current main book and candidate additions to the main
collection through one pipeline. Its `build` command supports real TeX rendering or explicit
generate-only output, and its read-only `check` command verifies selected
source and TeX readiness. Select candidate additions with `--collection
staged`; that profile uses `ProblemsNew` and defaults to `archivenew/`. There is
no published 2.0 binary or install package. The command and its
result/configuration contracts are documented in
the [CLI guide](CLI.md) and [BUILDING guide](BUILDING.md).

Substantially alternate TeX and snapshot layouts, distributable builds, and
problem/topic maintenance commands remain future work. These boundaries
describe software delivery, not a change to the teaching material or its
ownership.
