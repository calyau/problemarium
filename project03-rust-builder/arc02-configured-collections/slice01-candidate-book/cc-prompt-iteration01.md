# CC initial execution amendment — effective policy provenance

Issued: 2026-12-13
Assignment: arc02-configured-collections/slice01-candidate-book/cc-prompt-iteration01.md
Predecessor: cc-prompt.md, preserved unchanged.
Reviewer/implementer/models: unchanged selected CDC6.1Sol High / CC6Luna High.
Source baseline6383dfb, same worktrees/authority and all8C1rows. Execute the
initial candidate capability under this current assignment. Initial prompt was
superseded BEFORE dependent source edits; executed refinement count remains0.

## Exact correction and source-informed recipe

The initial allowlist omitted src/output.rs::write_build_record, which
explicitly enumerates effective_config.collection_settings rather than deriving
that JSON from the Config type. The new validate_order_identifiers policy is
reproduction-relevant and must appear there. Add ONLY this14thsourcepath:

src/output.rs

Add the JSON member validate_order_identifiers with the effective selected
config.collection().validate_order_identifiers value beside the collection's
existing discovery settings. Preserve all other record contents/ordering/schema
and held-directory write mechanism. Assert actual maintrue/stagedfalse and an
explicit stagedtrue override in public generate-only build-record results.
This catches a correctly behaving profile whose provenance accidentally records
main defaults or omits the new policy. Do not touch any other output/snapshot/
process/census/publication behavior. All prior invariants/unsafe boundaries and
gates remain binding; no other new source paths, deps, APIs or runtime features.

## Reading, execution and return

Required-full: this prompt, preceding cc-prompt.md, current slice-plan/ledger
and all predecessor manifest extents still required. Additional required-section:
source6383dfb src/output.rs::write_build_record through its held-directory write,
and relevant new candidate test assertions. CDC loaded this exact source
consumer; the construction is ordinary serde_json::json! existing typed value,
not a recalled/new crate API. Add this extent/readback to existing execution-log;
continue already-completed unchanged readings without fake rereading receipts.

The initial profile/matcher/default precedence/discovery/docs/testing recipe is
otherwise unchanged, with a14-path exact commit allowlist. Source remains
CC-owned, planning/index CDC-owned; no planning stage/commit. Perform actual
coherent compile, focused/full Mac/nativeLinux gates and source commit, then
return all8row evidence under this assignment in closing-report.md. CDC performs
independent acceptance. Stop no new routine permission question is needed.
