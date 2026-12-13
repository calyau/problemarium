# CC corrective assignment — register both shipped collection defaults

Issued: 2026-12-13
Assignment: arc02-configured-collections/slice01-candidate-book/cc-prompt-iteration04.md
Predecessor: cc-prompt-iteration03.md; all earlier prompts preserved.
Selected CDC6.1Sol High / CC6Luna High, same ownership/worktrees. Source entry
is clean e9d4cabdbecc6be518e622fce41b82576999aebb (runtime7731faa).
Execute this third corrective pass; no reset, model change or permission gate.

## Reproduced blocker and binding behavior

C1-01 is not met: public773 check --collection main with explicit TOML containing
ONLY [collections.staged] enabled=false fails E_CONFIG/missing root. See exact
command/config/diagnostic in artifacts/unselected-profile-gap.json. The source
cause is typed Config.collections BTreeMap deserializing ALL tables, while the
initial author recipe registers staged's complete definition only when staged
is selected. Main must accept valid partial overrides for a shipped unused
profile. This is a new C1 registration defect, not the unrelated existing
snapshot-root gap owned by Slice2. Do not defer or weaken this criterion.

## Exact source-informed repair

1. config/default.toml: define BOTH full shipped collection tables. Move the
   complete collections.staged and topic_display tables from staged.toml into
   this common embedded file. Preserve every current value, array, pattern,
   enabled/identifier policy, namespace/path/template/encoding/role rule. Main
   values and common main output/render/logging values remain unchanged.
2. config/staged.toml: keep ONLY the existing [output] candidate defaults. The
   existing src/config.rs selection order stays: common full definitions,
   selected candidate OUTPUT overlay iff requested key staged, archive-root,
   explicit file, declared environment, explicit CLI. Do not duplicate staged
   collection definitions across two files. No lazy/partial deserialization of
   unused profiles, ignored unknown fields, name/root-based mode switching or
   weakening of validation. Only selected physical roots/templates are opened;
   an absent unused candidate tree must not prevent a main-only archive build.
3. tests/candidate.rs: add a focused regression through public CLI, using small
   disposable both-profile source fixtures and existing controlled TeX readiness
   tools where suitable. Demonstrate:
   - selected main succeeds with partial staged.enabled=false in explicit AND
     archive-root config; its main output defaults remain archive, no output
     from check, and source census unchanged;
   - selected staged with that same disable returns E_INPUT/disabled, with no
     TeX/build output; an explicit later staged.enabled=true reenables it;
   - disabling unused main preserves staged success/candidate defaults;
   - unknown field under the unused staged table is still E_CONFIG, not ignored;
   - main still works when the unused candidate source/template tree is absent.
   Retain every prior positive/negative/default/legacy-profile/native case.
   Exercise output defaults via generate-only records where needed; fake tools
   are only readiness fixtures, not PDF proof. Existing actual fc63/main/staged
   tests keep real rendering. Do not special-case production for tests.
4. docs/CONFIGURATION.md: accurately locate shared full collection definitions
   in config/default.toml and candidate output-only defaults in staged.toml.
   Explain partial unused-profile overrides without implying cross-profile
   inheritance. Preserve constraints, exact values, existing current layout
   limit and Rust-only guidance. No old interpreter/manual references.

ONLY these four paths may change in this correction: config/default.toml,
config/staged.toml, tests/candidate.rs, docs/CONFIGURATION.md. Total capability
source allowance remains15paths including prior doc-only fix. No src/output
snapshot changes, new dependencies/API/unsafe, teaching/templates/saved-book/CI
edits, fixture migration or retirement. Keep the separate snapshot-root finding
OPEN for Slice2. Both-PDF parity does not yet permit bypassing fixture/CI quality.

## Reading, proof and return

Required-full: this prompt, current slice-plan/ledger, both current config TOMLs
and tests/candidate.rs. Required-section: initial/01 profile and effective-record
recipe as amended above;02 open snapshot/docs boundary;03 doc-only fixes already
accepted provisionally. Source src/config.rs load/whole Config and CollectionConfig
Deserialize shapes/validate_config/for_snapshot plus doc current config sections.
Pinned Confyg single-source parse + explicit presence overlay remains required;
its merger's false-skipping alternative is not acceptable. Required relevant
Rust CLI31 and AP09/25 guidance remains unchanged; reload missing actual text,
record concise intake/readback in existing execution-log before edits.

Run the focused new controls first (the old implementation must fail the new
main/unused-staged partial-disable case), then ALL mandatory locked Rust gates
and real source/reference tests on hostMac/native strict nonroot Linux. Config
include_str inputs changed, so773's68/70 matrices are not final-pin proof.
Keep the failing773 witness and successful fresh results separately attributed.
Recheck exact four-path delta and active docs/links/credits, commit locally as a
new descendant (never amend773/e9d4) before report expansion, then stop source
mutation. Return exact SHA, source clean, actual counts/versions/commands, all8C1
row evidence and source-current migration coverage/bubble-up. CDC independently
verifies the committed repair and complete candidate increment.
