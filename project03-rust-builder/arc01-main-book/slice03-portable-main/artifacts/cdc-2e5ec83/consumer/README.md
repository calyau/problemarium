# Full main consumer books — Arc1 review

Source2e5ec8302601301f284b063b1b8bdd6da52399bb; teaching referencefc63ef9.
Open mac/archive/Archive.pdf or linux/archive/Archive.pdf. Each has683pages and
40 adjacent canonical downloads under archive/Auxfiles; keep that tree when
moving its PDF. Inventories/build records are original workspace provenance,
not active source inventories for this relocated folder.

Both books were built natively with Rust1.95.0 and compared to fresh same-engine
Perl. Actual check/build/generate-only and real full-TeX INT/TERM preservation
passed on Mac and strict-case/nonroot Linux. Both relocated PDFs passed all40
actual PDF.js annotation/download clicks with exact filename/bytes/hash.
Reader: officialPDF.js6.5.438, explicit docBaseUrl equals loadedPDFURL, loopback
HTTP, Playwright1.62.1/headlessChrome159.0.8154.58 on Mac, external requests
blocked. This does not promise native Preview/file://, native LinuxGUI, or
arbitrary-reader download behavior. The two historical HTTP citations were not
visited. Mathematical review/executing downloaded scripts are separate.

Rebuild from the dedicated source checkout (not this consumer folder):

```sh
cd /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x
cargo run --locked -- --format json check --source-root "$PWD"
PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
cargo run --locked -- --format json build --source-root "$PWD" --output "$PROB_OUTPUT"
```

Use --generate-only only when no PDF is wanted. Rust/Cargo1.95 build the command;
a compiled command needs TeX for check/render but does not look up Rust/Cargo/
Git/Perl at runtime (tested PATH=/nonexistent with absoluteTeX). Git/tar/Perl/
Poppler plus committed408/fc63 history are development comparison prerequisites.
`cargo test --locked` reproduces the regression/comparison suite. See source
docs/CLI.md and docs/BUILDING.md for setup and supported reader configuration.

Source/PDF/export/binary hashes are in source-and-hashes.json. Detailed actual
UI, source census, native commands and interruption records are retained under
project03-rust-builder/arc01-main-book/slice03-portable-main/artifacts/cdc-2e5ec83
in the repository planning worktree. Large targets/full workspaces are temporary. Runtime
retained cancellation stages were verified before container exit; their useful
pass logs/driver are exported, with actual runtime paths/dev/ino in result.json.
Arc1 final composition/Operator review remains separately recorded in its
closing packet; no publication or next arc is implied by this folder.
