# S3 consumer bundle and CC evidence

The canonical delivered full-main consumer is in [`../cdc-2e5ec83/consumer`](../cdc-2e5ec83/consumer). It has one `Archive.pdf` and 40 nested `Auxfiles` for each native platform. `inventory.json` and `build-record.json` give role, source and artifact provenance. Do not move a PDF independently of its sibling `Auxfiles` tree. The two historical MIT citation links are preserved; they are not export targets.

CC's exact PDF bytes used in the two viewer runs are retained outside the source and planning worktree at `/private/tmp/problemarium-p3-s3-cc-jAmLNy/ui-tested-bundles/{mac,linux}/archive/`. Their full SHA-256 values and comparison with CDC's canonical delivery are in [`cc-ui-tested-hashes.json`](cc-ui-tested-hashes.json). The 40 export files in each CC-tested copy match the canonical delivery byte-for-byte. The fresh PDF hashes differ between CC and CDC runs; no timestamp-only explanation is asserted. CC's actual as-run configuration and the helper's result JSON are preserved under each platform directory. The result JSON records its original bundle root, which was the planning `artifacts/consumer` path before the CC copies were moved to raw temporary storage.

CC's viewer runs used prepared official PDF.js 6.5.438 in Chrome 159.0.8154.58. Each native-generated 683-page book was loaded in its own loopback session, and its 40 local annotation links were clicked. All downloads matched expected path, name, byte length and SHA-256; there were no helper errors, and requests stayed within the loopback test origin. This evidence is specific to that configured viewer workflow; it does not claim Preview, `file://`, Firefox GUI, or universal-viewer support.

For exact run commands, platform tool facts, full Perl comparisons, source censuses, and cancellation results, see [`mac/evidence`](mac/evidence), [`linux`](linux), `../linux/` for Linux retained stages, and the raw Mac stage paths recorded in the Mac cancellation JSON. CDC's independent accepted consumer results are in `../cdc-2e5ec83/`.

The redundant Linux consumer copy and full `Problems/` copies from the two
retained-stage exports are kept only at
`/private/tmp/problemarium-p3-s3-cc-jAmLNy/unstaged-linux-raw/`, not in Git.
The committed interruption exports retain original inventory, driver/templates,
canonical exports and pass log alongside the complete source censuses and
result identities. These raw temporary copies may later expire; final consumer
PDFs/40 downloads and independently accepted proof are durable in the canonical
CDC tree and shared review folder. As-run records are not rewritten.
