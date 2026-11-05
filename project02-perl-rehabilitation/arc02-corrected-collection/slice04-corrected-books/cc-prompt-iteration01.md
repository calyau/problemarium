# Corrective iteration 01 — retained aliases and figureless books

Issued 2026-11-05 by owning CDC SolHigh to the same approved LunaHigh CC. This is CDC corrective pass 1 on committed functional candidate `b29046b07096139d5505795ba042322afa988242`. Same Autonomous Mode, exact 59-path parent scope, Phase A/B boundaries, source/container ownership and publication restrictions. No model, content or permission change. Keep b290 and every useful earlier failure. Phase B remains pending actual frozen-output QA.

## Independently reproduced defects

Owning CDC read the immutable functional delta and ran two isolated public builds from copied b290 files, outside the live source/container. Both identical fixtures succeed on accepted 6ea and fail on b290. See `artifacts/cdc-review/contract-reproductions-b290.json` and `contract-reproductions-6ea.json`, retained stdout/stderr and third-pass logs. CC also independently confirmed the alias omission before this durable consolidation.

1. A source containing direct `\ref{prob:Alias Fixture}` plus working `\probref{Alias Fixture}` now fails after pass 3. The main heading emits only `prob:id:...`, while `pmDeclareAlias` stores resolver data but emits no global `prob:<title>` label. This loses the expressly retained unique legacy labels, and the global-key registry currently covers stable labels only. This is distinct from ambiguity suppression and distinct from merely teaching probref to resolve aliases.
2. A valid text-only problem completes all three TeX passes, then fails because `_publish_geometry` rejects zero figure rows. The accepted builder builds this same figureless book successfully. A geometry report must describe zero figures without imposing a new requirement that a book contain one.

## Concrete repair

Keep the single combined P+S `_reference_model`, stable heading identities, numbering and exact selected paths unchanged. In both maintained headers and the driver producer, retain each eligible unique alias as an actual global `prob:<title>` or `prob:<title> Solution` label at the corresponding heading, sharing that heading's destination with its stable label. Never emit the four ambiguous main legacy strings. Alias resolver declarations alone do not satisfy this contract.

A source-grounded implementation is to extend unique alias declaration with a per-stable-ID heading-alias registration and a global raw-reference-key registration, then have the existing stable heading writer emit that optional alias under the same explicit bypass as the stable label. A `csname` table keyed by the full stable ID can expand the collection/topic/problem components at lookup; do not hash unexpanded context macro tokens and expect them to equal the literal ID declaration. The raw global-key registry must also recognize eligible aliases so ordinary ref/pageref/nameref forwarding bypasses local scoping. Preserve the existing complete literal key arguments and significant spaces. All current source title strings were independently checked: none contains TeX special characters requiring a new title-escaping policy. No corpus title or mathematical source edit is needed.

The already committed `9940ad8` per-record optional heading-alias argument is an acceptable equivalent strategy; owning CDC read its complete five-path delta. Keep that equivalent repair rather than replacing it merely to follow the illustrative table route. Its actual full-output alias counts and destinations still require proof.

For zero figures, allow a well-formed geometry stream with no PMFIG records and publish the normal TSV header with zero data rows. Keep malformed PMFIG-record failures and all nonzero geometry bounds/reporting. The figureless output must still publish normally; do not disable rendering, invent a dummy figure, skip geometry entirely, or suppress real reference failures.

## Required proof and return

Add focused real-TeX regressions in the existing `t/book.t`: direct unique legacy problem and solution refs from another record/phase resolve to the proper printed heading and anchor, including unavailable-written-solution headings; direct refs remain global, while ambiguous aliases remain absent/rejected as before. Verify actual aux labels, not only generated macro strings or probref lookup equality. The whole actual main/staged outputs must have all 428 stable headings and exactly 418 main plus 2 staged eligible legacy alias labels, with no ambiguous aliases and no final duplicate/undefined/destination diagnostics.

Exercise the same public figureless book on the corrected code: successful PDF publication, TSV exists with its exact header and zero data rows, source unchanged. Preserve existing 153 builder and 58 focused checks and all depth/caption/state/action/safety behavior; new meaningful checks may increase the count. Both maintained headers remain covered. Keep existing byte/mode and P2-12 holds unchanged.

Run relevant syntax and focused suites on Mac and strict nonroot Linux, then fresh complete main/staged builds on both platforms at the corrected actual pin. Retain failed and successful evidence. Return a new clean functional commit and the complete Phase A frozen packet, full input identity/preservation, actual PDFs/inventories/targets/aux/geometry/page bindings, commands and diagnostics. Explicitly return source/container ownership at handoff. No saved products or nested exports are published until actual root QA. This correction is a doer proposal until owning/fresh independent review.
