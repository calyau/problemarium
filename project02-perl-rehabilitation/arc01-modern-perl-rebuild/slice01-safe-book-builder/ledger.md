# Safe book builder ledger

All rows begin open; CC claims remain attested pending CDC review.

| ID | Criterion | Verify | Significance | Origin | Status | Evidence | Notes |
|---|---|---|---|---|---|---|---|
| S1-01 | Conditional 1.1.0-dev markers are updated only if authoritative markers exist | Tracked marker scan; historical and third-party versions unchanged | correctness-grade | P2-01 | open | | |
| S1-02 | All eight tracked Perl scripts and added modules compile on 5.44.0 | Selected exact Perl syntax-check population eight plus modules | correctness-grade | PERL-001 | open | | |
| S1-03 | Discovery preserves IDs and input bytes, deterministic order and unambiguous exact mapping | Opposing name/ID fixture, reversed creation order, added allocated ID; source hashes; case collision rejection | correctness-grade | PERL-002/TEX-001 | open | | |
| S1-04 | Fresh isolated outputs and checked failures preserve source and prior success | Public CLI controls missing/unreadable input, missing/failed TeX, blocked copy/write and existing output | correctness-grade | PERL-003/004 | open | | |
| S1-05 | Shared script roles prevent solution leakage and attachment collisions | main/staged fixture with car.m, sol.m, carsol.m, xdebug.m, duplicate basename across IDs | correctness-grade | PERL-006 | open | | |
| S1-06 | Real main/staged generator-to-PDF builds cover all current problems with explicit encoding | Actual TeX; inventory213/20 and1; driver exact paths; Kid-Skid text/render and known warnings | correctness-grade | TEX-001/002/003, P2-02 | open | | |
| S1-07 | Build commands, maintained/historical surfaces and first-PDF comparison evidence are usable | README/build guide; PDF drivers, mappings, input pin/tool versions, warnings and sampled pages | correctness-grade | P2-02 | open | | |
| S1-08 | Preservation and independent acceptance are evidenced | Scoped source diff, unchanged original manifest/tag/main and CDC reproduced checks | correctness-grade | P2-07 | open | | |
