# C2 — Complete configured input and document paths

status: open; assigned after committed packet
created: 2026-12-13
plan-version: 1.0
source-entry: d65da858335e402b03553108e2a6286147463ea1
reference: fc63ef9fc03a65a6cf740666341f5c5db5be926f
assignment: cc-prompt.md

## Usable increment and authority

A configured archive can change nesting, physical prefixes and filenames,
separate text/figures/scripts/movies, supply exceptional input paths, relocate
source snapshots/templates/driver/PDF/downloads/inventory/geometry, and render
correct books without editing teaching bytes or Rust. Logical topic/problem
keys and reference namespace stay independent of physical directories/titles.
Both default books remain usable. This is the already-authorized Arc2 second
increment, not M2 authored-ID storage or a writer API. Same selected CDC/CC,
worktrees/index ownership and exactly-one Unix adapter. No new dependency,
unsafe, public command/maintenance API, CI-oracle retirement or remote action.
All11 C2 rows start open; independent CDC acceptance, no new Operator slice gate.

## Source-confirmed defects and consumers

Current discover_inner enumerates exactly two levels and requires captured topic
to equal its physical directory; discover_problem selects all roles from that
same directory. Config allows only six capture names and filename templates.
for_snapshot rewrites collection.root, so equal source bytes get different
attachment.source strings; the full original40-export case still fails at
accepted d65 (artifacts/entry-snapshot-root-failure.json). Inventory source
provenance is affected by the same rebasing. This is OPEN A2-02/P3-05, not an
accepted unsupported configuration or actual source mutation.

Source/copy/readiness censuses and local-output overlap cover only collection
and selected templates. Separated declared assets must join every boundary.
Validation rereads text independently and must use the same held source view.
latex.rs and maintained headers reconstruct Problems/Auxfiles paths; display,
IDs, filenames and URI strings currently share insufficient escaping. Rendering
assumes driver below book_dir and engine PDF already at configured pdf path.
write_build_record explicitly serializes selected fields. These consumers all
belong to this slice; a root rename or snapshot-only patch cannot close it.

## Additive version-1 declarative schema

Preserve all existing names/values/default behavior and presence-based overlays.
Both shipped profiles remain complete common defaults; staged overlay output-
only. New optional fields have backward-compatible typed defaults and strict
unknown-field/type checking, including unselected profiles.

| Field under collections.KEY | Default | Contract |
| --- | --- | --- |
| discovery | "two-level" | Closed named policy: current exact two levels, or "recursive" full-relative-path matching. |
| input_roots | [] | Additional static source-root-relative real directories. Selected collection.root is always included. These are data boundaries, not scripts/globs or permission to read outside source-root. |
| locations.text/figures/scripts/movies | "{root}/{relative}" each | Directory templates anchored at source-root, not the process cwd. root is configured collection.root; relative is the physical problem directory below it. Existing six logical captures are also available. |
| problem_overrides | {} | Table keyed by exactly logical "topic/problem". Optional literal source-root-relative primary/solution FILE paths and figures/scripts/movies DIRECTORY paths override conventions. |

Existing primary_template/solution_template retain their single-safe-filename
meaning, expanded once from the existing six logical captures; locations.text
supplies their directory. No silent grammar reinterpretation. All path templates
use existing brace escaping ({{/}}) and parsed TemplatePart expansion once.
locations additionally allow root/relative; downloads retains its current seven
captures, including filename. Reject unknown/unavailable/malformed captures.
Expanded/literal configured paths are nonempty normalized relative paths, with
no absolute path, parent/dot escape, NUL/control bytes or backslash-as-separator.
No configured code execution. Actual UTF-8 filesystem paths can contain spaces,
Windows-1252 characters, non-CP1252 characters and supported metacharacters;
unsupported representational boundaries get precise E_ENCODING, never lossy
replacement, path rewriting or successful false claims.

An override for a convention-discovered key inherits its six captured metadata
values and changes only the specified paths. To include an otherwise unmatched
physical problem directory, its override additionally supplies directory
(source-root-relative, within collection.root), stem, topic_order, topic_name
and problem_order. The table key supplies logical topic/problem. These four
metadata strings are required for such an explicit record; no title/identity
is guessed from a filename. Existing discovered records may repeat metadata
only identically. Reject unknown overrides that lack an explicit directory,
duplicate physical directories/logical keys, conflicting topic display/order,
or duplicate order captures where the selected policy requires uniqueness.
Explicit primary/solution paths must exist; omission of solution follows the
ordinary optional convention/classifier, not a new solution-authoring policy.
All resolved files/directories must lie under the selected root or a declared
input_root. Overrides do not bypass case ambiguity, symlink, decoding, reference
or preservation validation. Additional roots need not lie under collection.root,
but stay inside source-root and are selected only for the active profile.

Recursive traversal prunes excluded components, matches the entire slash-
normalized path below collection.root, and stops descending once a problem
record matches (or an explicit directory owns that node). Unmatched intermediate
directories are traversed; a nonexcluded unmatched terminal directory is an
honest input error. Two-level retains existing malformed/empty-topic behavior.
All six named captures remain required; topic/problem are logical components,
not required to equal physical components. Reject empty/dot/separator logical
keys. Group/order by logical topic/problem byte order, preserving defaults;
order fields validate identifiers, not a newly invented numerical sort. Captured
metadata for the same logical topic must agree. Topics remain populated and
new records/populated topics grow read-only discovery without population lists.

## Resolved inputs, provenance and coherent private reads

Introduce a small private resolved-input/source-view structure rather than a
new public framework. Keep original source-root-relative provenance separate
from private stage-relative paths. Resolve once from config/captures/overrides;
use that same mapping for discovery, validation, readiness, snapshot copying,
figure/script/movie reads, hash comparison, TeX emission and output records.
A snapshot view maps original paths to held-stage paths; it must not mutate
logical collection.root/namespace just to locate private files. Discovery and
validation on the held snapshot reread actual bytes through this mapped view;
never simply trust/copy a previously parsed inventory after the census.

Copy the collection tree to output.snapshot_root as before. Additional disjoint
input roots may be copied under a reserved private output subtree (for example
.problemarium-inputs/ordinal), recorded in the input map; normalize redundant
covered roots deterministically and prevent map/destination overlap. Selected
header/placeholder remain exact selected files, copied once, not the entire
books tree. Every private read/write/enumeration goes through held Directory
operations; no display-path reopen, procfd magic, global cwd, extra unsafe or
spawn exception. Original reads/copy checks preserve the established source-
change detection model. Original vs snapshot comparisons use original logical
provenance plus observed bytes/roles/destinations, not unequal private prefixes.
Inventory source/solution and Attachment.source stay original source-root-
relative; add distinct documented resolved-path metadata only if needed.

Census and before/after comparisons cover all declared selected roots plus the
two selected templates during copy, check probes and rendering. Inspect every
root ancestor and reject symlinks/unreadable/unsupported entries. Output overlap
checks cover all physical selected roots/templates, including local builds/ and
aliased paths. A symlink or asset change never publishes a mixed output. Existing
atomic no-replace destination publication, retained real-stage identity, original
parent-retarget reproducer, error/artifact truth, INT/TERM and descendant cleanup
remain unchanged. No arbitrary same-UID namespace serialization claim.

## TeX and generated-output contract

All generated physical paths derive from resolved inputs, book cwd and configured
output locations. Adapt maintained main/staged headers' tooling macros without
changing teaching body bytes, credits, title/author or figure-fit algorithm.
Support selected older-layout headers through an emitted compatibility adapter,
not source mutation or mixed template selection. Source user macros (fig,
figref, probref, fileref), stable IDs/aliases, scoped labels and distinct solution
states retain their semantics. Supply selected namespace, source/solution/
placeholder/figure/script paths and exported relative targets; no embedded
Problems/ProblemsNew/Auxfiles reconstruction in the active generated adapter.
Figure geometry continues to identify original selected filenames and logical
scope, not an opaque private snapshot prefix.

Separate display/label keys, filesystem byte tokens and URI percent encoding.
ASCII hex of UTF-8 path bytes expanded by pdfunescapehex was proved with real
Mac/Linux TeX for spaces,%/#/{}/é/Ω in text, verbatim script and figure paths;
exact encoded URI is retained in artifacts/tex-path-feasibility.json. This is
feasibility, not full-product acceptance. Official primary reference:
https://mirrors.mit.edu/CTAN/systems/doc/pdftex/manual/pdftex-a.pdf section4.15.4
(expandable hex-to-byte conversion; current manual1.40.29, actual tested engines
1.40.21/1.40.24). Never route physical UTF-8 bytes through the CP1252 teaching
text encoder or treat TeX display escaping as path/URI escaping. Verify actual
supported boundaries on both OS. Encoding a URI means percent-encode UTF-8
bytes outside URI unreserved characters, preserving computed slash/dot segments;
percent,hash,braces,spaces/Unicode in names must identify the exact exported file.
Relative URI base is configured PDF's parent, which may differ from book_dir.
fileref maps the known logical attachment target to that same resolved export.
Ambiguous/unresolved local attachment references fail honestly; external teaching
URLs remain unchanged and are not fetched by verification.

book_dir is the held TeX working directory. driver and pdf may each be arbitrary
normal workspace-relative paths (not necessarily same parent/stem); create safe
parents and validate all role/internal-path collisions before writes/render.
Invoke TeX with an ASCII inline input expression containing the hex-resolved
relative driver path, explicit safe jobname, argument list, no-shell-escape and
held cwd. A safe ASCII configured PDF stem may be the jobname; otherwise use a
private fixed safe name. Validate/transfer the engine-produced PDF through held
exclusive operations to output.pdf, without replacing a different configured
artifact. Generate-only never creates/claims PDF. Keep logs and final-reference
checks descriptor-bound. Internal TeX products are explicitly reserved/checked,
not user input or a new configurable public API.

Default driver bytes will deliberately change to carry resolved paths. Historical
teaching/header inputs are not rewritten; tests preserve original reference
runs. Replace ONLY raw historical driver-byte equality with a meaningful
structured comparison of ordered declarations/problem/solution/attachment calls
and explicit expected path/URI mappings. Retain exact ordered inventory/content,
all PDF text/page/figure geometry/export/action comparisons; do not ignore whole
drivers or relax PDF/reference checks. Assert new driver mappings independently
of the production expansion helper. Record this mechanical format adaptation
in the affected test and return; fixture/oracle conversion remains next slice.

## Tests, docs and exact source allowance

New tests/layouts.rs covers configured positive/negative paths through library
and public CLI, with genuine renderer-free discovery/generate-only and real TeX
for rendered results. Reuse common exact two real teaching specimens plus the
actual candidate input, without editing their source bytes. Make a materially
relocated fixture: optional-depth wrapper directories, physical prefix changes
with preserved logical keys, renamed primary/solution files, separate declared
figure/script/movie roots, relocated complete templates and a nonconforming
explicit problem override. Include multi-topic refs, all solution states,
opposing roles/mixed-case candidates, CP1252/line endings and input growth.
Compare base vs alternate logical semantics, refs/states, source hashes, geometry,
page/text and exported bytes. Assert original provenance separately from new
physical paths. Include configured namespace distinct from selection key.

Turn the exact snapshot_root40-export failure into public generate-only AND
real-render positives with original source fields; missing TeX gen-only and
read-only check remain true. Exercise book/driver/pdf distinct parent/stem,
download/inventory/geometry changes, brace grammar, spaces/%/#/{}/é/Ω path
components and changed cwd. Inspect actual PDF actions and all exported targets;
CDC independently follows every relocated local action for both native-generated
configured specimens using the documented PDF.js docBaseUrl setup. Zero actions
in the real candidate remain stated honestly. Full current main683 and candidate6
same-engine reference comparisons remain mandatory on both OS.

Negatives: unknown/malformed/incomplete/unused-profile new schema, escaping/
undeclared roots/colliding maps, missing explicit files, duplicate IDs/physical
records/topic metadata, bad capture/stem and ambiguous case; linked collection/
external-root ancestor/asset/template; local output into any selected input or
private-output collision. Synchronized external-asset change during check and
render/copy must yield E_SOURCE_CHANGED/no publication with preserved sentinel
products. Rerun retarget, competing-publisher, failure, INT/TERM/descendant and
source census tests on the configured paths as well as inherited defaults.
No test-only production hooks, sleeps as assumed proof, ignored skips or fake PDF
used to satisfy real rendering. Adapt controlled process fixtures only to actual
new renderer arguments/jobname, preserving what each lifecycle test proves.

Allowed source paths: src/{config,collection,discovery,validation,check,output,
latex,render,lib,directory}.rs; optional new private src/layout.rs and embedded
rendering adapter templates/resolved-paths.tex (declare module/include explicitly);
config/{default,staged}.toml; tests/{layouts,build,candidate,cli,output}.rs and
tests/common/mod.rs; books/main/ArchiveHeader.tex and
books/staged/ArchiveNewHeader.tex ONLY tooling macros/path adapter (preserve
credits/body/figure-fit); README.md,docs/{BUILDING,CLI,CONFIGURATION,PROJECT-HISTORY}.md,
docs/skills/generate-pdf/{SKILL,setup,troubleshooting}.md,old/README.md.
No Cargo/lock/toolchain/dependency/spawn/CI changes, source teaching/resource
bytes, placeholders/saved PDFs/drivers/inventories, old helpers/history payloads
or fixture migration/purge. If source-informed inspection finds a genuinely
necessary outside consumer, report its exact path/reason to CDC before editing.
No source/index ownership transfer; CDC reviews after committed CC candidate.

Docs land with behavior: working alternate-layout TOML/example and full new
field/default/anchor/constraint reference, actual diagnostics, honest current
dev selector, readable product guidance without iteration/pin mechanics in
quickstart. Remove now-repaired snapshot-root unsupported warning, retain actual
limits. All active14docs/local/reference links/anchors and exact people/rights/
README credit suffix checked. No actual retired-language references in active
docs and no new advertised maintenance/staged limits that contradict delivery.

## Execution, proof and close

Implement coherent small steps: (1) compile resolved model/schema+discovery,
(2) mapped snapshot/readiness/provenance and exact old failing regression,
(3) configured real-PDF paths+downloads, then diagnostics/docs/lifecycle and
complete native gates. Report concrete compiler/regression checkpoints. Do not
wait for all docs/tests before first core compile. Source-check actual pinned
Rust1.95/regex1.12.3/rustix1.1.4/serde/toml/encoding APIs used; no recollected new
crate API or latest-version claim. Private helper names are CC discretion;
consequential grammar/state/order/path/safety/output decisions above are fixed.

Read current prompt/plan/ledger fully, arc current capability/sequence+open gap,
project Configuration/retirement scope and design47–170/391–397/current C1 close.
Apply collaboration-framework, PM guides README first and required-load set,
Autonomous contract, work-verification independence, actual Rust relevant TD02/03/04,
EH01/12, CLI31 and AP09/25, testing discipline/gates. Reuse already-read unchanged
material with exact section receipts; source-read all changed consumers named
above and relevant tests/default/header shapes. Concise intake before edits in
existing artifacts/execution-log.md; missing required text must be loaded,
no receipt-only readiness stop. No new artifact bureaucracy/inquiry/agent.

Run locked offline fmt/check-all/strictClippy/test/rustdoc-Dwarnings/release
on Mac and native case-sensitive UID1000 Linux, same immutable gates image
(d9f8e1...), copied source/targets/fixtures in native /tmp, network none and
casefold search off. Keep actual versions/counts/logs and complete reference
history available until next-slice conversion; no hidden oracle prerequisite.
Commit exact tested source locally BEFORE report expansion/CDC reproduction;
stop source mutations, return SHA/clean state, all11row walk, actual test/artifact
inventory, failures/corrections and bubble-up. CDC independently reproduces,
checks scope/artifacts, writes verification/retrospective and updates arc/project.
C2 closes A2-02 and configured-input portion A2-03; final composition remains.

## Assignment history

| Prompt | Date | Predecessor/reason | State |
| --- | --- | --- | --- |
| cc-prompt.md | 2026-12-13 | Accepted C1 d65da85; full approved configured-path increment | Issued after canonical commit |
