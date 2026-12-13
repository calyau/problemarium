# S3 iteration02 — Restore the approved download-template grammar

assignment: arc01-main-book/slice03-portable-main/cc-prompt-iteration02.md
predecessor: cc-prompt-iteration01.md (separate Rust-first docs candidate)
issued: 2026-12-12
source: 95cdb17118ac2441c904acf238a0635b3c16279f on release/2.0.x; runtime parent2e5ec83
reviewer: CDC /root/project03_cdc, gpt-6.1-sol High
implementer: existing CC /root/project03_cdc/cc_slice01, gpt-6-luna High

## Authority, finding and exact outcome

Execute this bounded runtime correction and return a committed candidate for
independent CDC verification. Standing user Arc1 authority includes corrections
and local commits. The approved S1 grammar is unambiguous: slice-plan:249 names
seven interpolation keys (including filename); :258–260 defines literal text,
{capture}, {{ and }}; :269 applies output.downloads. Design:131–134 includes
output interpolation/escaping. This is restoration of that approved grammar,
not a new layout capability or an Operator policy exception.

CDC reproduced current2e with public generate-only: downloads =
"archive/Auxfiles/{{topic}}/{problem}/{filename}" succeeds but produces
"archive/Auxfiles/{03-Higher-Order-Systems}/002-structure-higher/structurehighersol.m".
Correct grammar requires literal "{topic}", then actual problem and filename.
config.rs validates downloads through parse_template but discards its parts;
discovery.rs attachment_records instead chains replace, also allowing later
substitution to rewrite text inserted by an earlier capture. This is a real
accepted-contract gap, not approved deferral. Reopen A1-03/S3-07/DOD until proof.

Docs candidate is kept separate; iteration01 commands/text/link proof remains
proposed and CDC will verify final integration. Original2e regression/native/
consumer evidence and exact80-click-tested delivery bytes keep their pins.
Do not regenerate/replace that consumer or relabel it produced by this repair.
Arc final Duncan gate remains open. No Arc2/M2/remote action/new agent/model.

## Required reading and compact intake

Read the full prompt and current sibling slice-plan.md/ledger.md; planning
AGENTS.md current execution and correction authority. Append exact source,
loaded extents and source-cited readback to existing artifacts/execution-log.md.
Recover truncated outputs. Do not reread unrelated history as current work.

Required-section, source at 95cdb17118ac2441c904acf238a0635b3c16279f (runtime identical to2e):

- src/config.rs: imports and complete Config/TemplatePart definitions and getters
  through Config::for_snapshot (1–201); complete validate_config and parse_template
  (roughly350–611). Resolve actual symbol boundaries rather than trusting offsets.
- src/discovery.rs: imports; discover_one's template call sites/capture values;
  complete capture_values/interpolate (roughly353–414); complete attachment_records
  (859–EOF). Inspect all references to affected symbols with rg; no external call
  or second substitution path may be missed.
- src/output.rs: imports and complete build_after_discovery (435–637), including
  BOTH original and snapshot attachment_records consumers, layout validation and
  source comparison; complete validate_output_layout (688–750). Existing held
  Directory operations, raw-byte copies, source census and publication stay fixed.
- tests/common/mod.rs full (pinned fixture and clean CLI); tests/build.rs imports,
  source_census, real_perl_and_rust_builds_match_the_408_two_specimen_pdf, current
  main full comparison, and attachment-role ordering test; use their actual
  complete functions/setup. Existing tests are oracles, not permission to edit
  teaching witnesses or skip real TeX.
- Source docs/CONFIGURATION.md full and relevant current BUILDING/CLI path and
  result sections, plus S1 slice-plan template grammar248–279 and snapshot/
  generation sequence314–339. S1 expressly assigns path-dependent TeX macro
  adaptation for alternative layouts to Arc2; do not expand that boundary.
- Installed rust-guidelines: complete TD-02/TD-05 in guides/05-type-design.md;
  EH-01/EH-08 in guides/03-error-handling.md. Skills root remains
  /Users/oubiwann/Library/Application Support/ChatGPT-Profiles/personal/codex-home/skills.
  TD-02 SHOULD: retain typed parsed parts rather than reinterpreting raw strings;
  TD-05 MUST: private derived Config state/accessor, no public surface expansion;
  EH-01/EH-08 MUST: existing recoverable error/Result propagation, no new panic.
- Required-section engineering-methods prompt guide Required reading/intake and
  Corrective iterations; work-verification Evidence During Correction Review;
  testing Proportionate Proof. Prior framework/Rust entry contracts remain;
  reload any binding input no longer reliably available. No new API/crate use
  requires guessed signatures; this uses existing TemplatePart/BTreeMap/Vec.

## Binding implementation and recommended shape

1. Config already stores parsed primary/solution Vec<TemplatePart>. Retain a
   private serde-skipped parsed-download vector too, populated by the SAME
   parse_template/allowed-capture validation already used in validate_config.
   Add a pub(crate) slice accessor; for_snapshot clone retains it. Do not change
   public ConfigRequest/BuildRequest, schema, environment overlays or defaults.
2. In discovery.rs, extract the existing one-pass TemplatePart fold from
   interpolate into a private reusable expansion helper. Literal appends literal
   text; Capture appends the bound string exactly once. Captured values are
   never parsed/substituted again. Missing values preserve the current E_CONFIG
   Result error. The existing filename interpolation wrapper still enforces
   nonempty, single safe filename/no absolute/separator/dot/dotdot restriction.
   Keep filename behavior and diagnostics, not a weaker generic path wrapper.
3. Change private attachment_records to consume the validated parsed parts.
   Construct its values from existing topic/problem/stem/topic_name/topic_order/
   problem_order/filename, using existing owned BTreeMap shape. Expand once;
   remove chained .replace. Keep per-problem P scripts ->S scripts ->movies and
   byte ordering/roles/filename/source/hash data unchanged. Keep original and
   held-snapshot byte reads, all destination/path/collision checks and exclusive
   writes exactly as currently required; do not introduce process cwd changes.
4. Migrate BOTH src/output.rs call sites (original inventory and snapshot
   inventory) to the same Config parsed parts. Their equality/census check must
   remain; using different expansion rules would violate coherence. No latex.rs
   or teaching header change is assigned. No unsafe/dep/helper executable/hook.
5. Update docs/CONFIGURATION.md from the interim limitation to truthful supported
   one-pass grammar for filename/download expansion after tests. Keep its explicit
   current-main TeX-template boundary: this repair does NOT make alternate output
   layouts produce working rendered relative download links. Main headers still
   use current paths; Arc2 owns macro adaptation. Do not claim full custom/staged
   layout acceptance, add runtime restrictions, or silently defer the grammar gap.

Also correct the product helper variable in docs/skills/generate-pdf/SKILL.md:
use PROB_BIN (with selected command variable reused by check/build), not the
reserved PROBLEMARIUM_BIN spelling. There are exactly four accepted exported
PROBLEMARIUM_* keys; a convenient executable-path shell variable should not
collide with that strict configuration namespace if a reader exports it. This
is a docs-only consistency correction, not a fifth environment option. Check
an exported PROB_BIN + compiled command invocation succeeds without Cargo/Git.

Private helper names/test organization are local discretion. Reusing existing
parsed enum and separating expansion from filename/path validation is the
recommended design; explain equivalent alternatives before consequential edits.
Binding behavior and original typed errors/ownership/source/publication safety
must survive. This adds no performance budget or speculative abstraction.

## Concrete tests and review oracles

Use existing two-real-specimen fixture, temporary external outputs/configs,
public CLI/library and existing real-TeX tools. No production test hooks/newdeps.

- Public generate-only with downloads:
  archive/Auxfiles/{{topic}}/{topic}/{problem}/prefix-{{filename}}-{filename}
  must export exactly
  archive/Auxfiles/{topic}/10-Differential-Equations/001-diff-eq-1/prefix-{filename}-diffplot1sol.m
  for its single fixture script. Assert exact inventory destination, actual file
  exists with frozen script bytes/SHA/role/filename/source, counts2topics/2problems/
  1attachment, rendered=false/noPDF/noPDFartifact, source census unchanged.
  Original and snapshot manifest equality must pass through actual build path.
  The old chained replacement MUST fail this expected literal-name test.
- A focused inline unit test of the shared one-pass expansion binds topic to
  literal "{filename}" and filename to "actual.m" in {topic}/{filename}; require
  "{filename}/actual.m", never "actual.m/actual.m". This is observable grammar
  semantics, not two calls to the same implementation as an oracle. Also retain
  existing filename single-component guards; unknown/unavailable captures and
  unmatched braces still fail configuration without publication.
- Public generated-destination traversal/collision/absolute rejection remains
  no-publication/no-artifact/no-outside-write/source-preserved. Use existing guard
  tests or add a focused template regression if needed; do not change existing
  error policy merely for this repair. Test failure after interpolation, not
  only strings rejected by an unrelated precheck. Existing source/retarget/race/
  cancellation tests are mandatory unchanged coverage in the complete suite.
- Real TeX DEFAULT fixture/full-main reference comparisons must retain driver,
  text/geometry, ordered40export destinations/roles/hashes and counts. Escaped
  destination generation does not establish working alternate-layout PDF URIs;
  do not fake that claim or expand into macro adaptation to satisfy it.

Run focused new tests first, then on Mac and native strict-case Linux the
existing Cargo fmt/check-all-targets/strictClippy/test/rustdoc-Dwarnings/release
checks. Exact commands are existing gates; no ignored/conditionally-skipped
TeX/backend cases. Linux uses existing immutable gates image/native /tmp,
nonrootUID1000/networknone/init/texmf_casefold_search=0, read-only host source/
registry, no hosttarget reuse. Reuse proven substrate/runner, not a newframework.
Record actual counts/versions/results and any failure. No need80UI rerun because
that exact immutable consumer is unchanged; independent CDC will check final
runtime's default integration and actual URI/export consistency as affected.

## Commit, return and preservation

CC alone owns source/index/local commits. Allowlist: src/config.rs,
src/discovery.rs, src/output.rs, tests/build.rs, docs/CONFIGURATION.md, and
docs/skills/generate-pdf/SKILL.md (PROB_BIN spelling only). Inline
unit tests belong in affected module, no new public API or test hook. If an
actual necessary change exceeds this list, give exact reason before it lands;
no architecture/feature/unsafe/dependency or teaching-source changes inferred.
Do not edit issued prompts. Source commit after coherent tests, then stop
mutations for CDC reproduction. Preserve exact README credits/license and
all original2e artifacts, docs-only candidate commit and protected refsfc63.

Append method/commands/results to existing execution-log.md and iteration02
proposed S3-07/DOD/A1-03/A1-07/bubble-up section to closing-report.md, no new
report tree and no planning staging/commit. Keep source pins/historical witness
claims exact. CDC independently accepts affected rows only after reproduction;
all pending Operator composition judgments stay pending. Return sourcecommit,
clean status, changed paths, actual gates, corrected literal witness and limits.

## CDC author readiness

Actual grammar recipe, both Config parse paths, the complete interpolation fold,
both original/snapshot manifest consumers and held-path layout guards were read.
Real2e public generate-only proves the bug. Existing fixture/test helpers and
real PDF comparison route fit the repair; TD-02/05 and EH-01/08 support retaining
validated private parts and existing typed failures. The exact two-consumer
wiring and filename-vs-generated-path separation settle the main interaction.
One-pass literals and inserted-value regression distinguish the old algorithm;
default TeX/export plus existing safety suite check integration. Macro adaptation
is explicitly future scope, so no falsely promised alternate-PDF oracle. This
is ready under standing user correction authority without another permission.
