# Complete main acceptance ledger

status: closed
All10 rows independently done at2e5ec83; CDC verification and retrospective complete.

| ID | Criterion | Verify | Origin | Status | Evidence |
| --- | --- | --- | --- | --- | --- |
| S2-01 | Current-main integration is deliberate and historical evidence retained. | Merge parents, no teaching delta, reviewed docs/bootstrap/local-output semantic reconciliation; S1 stays408. | A1-08/P3-20 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-02 | Full main inventory preserves all semantic roles and ordering. | Freshfc63 Perl/Rust all213 records/20topics, states, aliases/scoped refs,40 exports; direct library no fixture constants. | A1-02/03/P3-04/07/08/16 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-03 | Actual full main PDF matches fresh reference. | Public command real TeX, complete driver/text/geometry, derived page count, raster differences/visual figure inspection, all export hashes/link actions. | A1-02/04/P3-01/09/10 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-04 | Safe local builds output and external output both work. | Physical source/builds child positive, existing/competing target, root/builds-other/dotdot/source-directed symlink/configured-input overlap negatives; preserved source census. | A1-05/P3-12/13/14 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-05 | Readiness check validates without generating artifacts. | Source/config/template validation; actual selected version and seven sibling package probes; no render/writes, source/cwd/env preserved; missing/bad/empty/large-output probes. | A1-03/07/P3-06/11/15/16 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-06 | Check/build share correct tool/config selection and results. | Default/file/env/CLI anchors; minimal PATH Mac fallback, explicit override and selected distribution; flat JSON/text/status/conflicts/help/-- with isolated logs. | A1-07/P3-06/15 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-07 | Safety and lifecycle remain intact across changed paths. | INT/TERM/version/package descendants success/failure, retarget/source-change/publication guards; native Mac/Linux changed regressions, no new unsafe. | A1-05/P3-11/12/14/18 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-08 | Docs/CI describe reconciled usable fullmain workflow. | Checkout-local PROB_OUTPUT, external/check examples, compiled runtime distinction, current Perl docs/credits/history preserved, Rust/realTeX+Perl CI retained. | A1-07/08/P3-17/20 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-09 | Locked Rust gates pass. | fmt/check/strict Clippy/tests/rustdoc/release on supported systems, zero waived/ignored acceptance checks; exact versions. | A1-07/P3-17 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
| S2-DOD | Independent reviewer accepts exact fullmain increment. | CDC fresh candidate source/full build/changed behavior, per-row walk, bubble-up and retrospective; remaining full portability/reader owners retained. | A1-02 | done | [CDC verified2e5ec83](cdc-verification.md#row-disposition) |
