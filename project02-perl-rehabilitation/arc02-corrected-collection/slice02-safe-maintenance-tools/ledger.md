# Safe maintenance slice ledger

All rows open; doer assertions require independent CDC verification.

| ID | Criterion | Verify | Significance | Origin | Status | Evidence | Notes |
|---|---|---|---|---|---|---|---|
| M2-01 | Both replacement tools reject invalid inputs before writes and preserve unrelated bytes | Public argument/pattern/indentation/newline/no-match fixtures and source snapshots | correctness-grade | PERL-005 | open | | |
| M2-02 | Dry-run/explicit apply and checked recoverable writes work on actual files | Actual diff, byte/mode recovery, nonroot staging failure and later-rename rollback | correctness-grade | PERL-005 | open | | No real corpus replacement |
| M2-03 | Imported Unicode/control/quoted names and Git blob/mode bytes are exact | Real throwaway end-to-end Git imports and path-byte comparison | correctness-grade | PY-001 | open | | No live import/history rewrite |
| M2-04 | Production integrity failures remain active under optimization and verification is read-only | Actual positive/tampered verifier fixtures under normal/-O, snapshots, failure diagnostics | correctness-grade | PY-002 | open | | |
| M2-05 | Safe import lifecycle/provenance distinguish original run and repaired helper | Module side effects/preflight/preserved failure evidence, original manifest/tag and historical/current docs | correctness-grade | PY-001/002, P2-07 | open | | |
| M2-06 | Exact historical notes/candidate mappings/absent solution and owner questions documented | Register/driver/current source witnesses; clear David owner/reentry/deferred status | correctness-grade | P2-11, P2-05 | open | | P2-05 remains deferred |
| M2-07 | Source notices/labels/credits and applicability deferral are accurate | Original Rainer terms/rootMIT/source labels/ActivLab/confirmed credits compared | correctness-grade | P2-11, PUB-001 | open | | No legal conclusion; PUB remains deferred |
| M2-08 | Maintained commands and source preservation independently verified | Actual macOS/nonrootLinux relevant tests/syntax, scoped diff/protected refs and CDC review/retro | correctness-grade | P2-07 and maintenance capability | open | | Builder/editorial unchanged |
