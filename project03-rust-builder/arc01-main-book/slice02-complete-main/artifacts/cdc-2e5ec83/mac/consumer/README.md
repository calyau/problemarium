# Full main Rust PDF — S2 accepted source

Built independently from2e5ec8302601301f284b063b1b8bdd6da52399bb against frozen
current-main teaching referencefc63ef9. archive/Archive.pdf has683pages and
40 adjacent canonical downloads under archive/Auxfiles. Keep that tree when
relocating the PDF. Root inventory/build-record files are historical workspace
provenance, not a new active source inventory.

S2 validates semantic/export/geometry/raster parity and all actual PDF actions;
S3 retains full Mac/Linux relocated-reader UI and arc composition acceptance.
No universal Preview/file:// download behavior is claimed. Mathematical review
and executing downloaded teaching scripts remain separate owner assessments.

From the dedicated Rust checkout, with required tools installed:

```sh
cd /Users/oubiwann/lab/calyau/problemarium/.worktrees/release-2.0.x
cargo test --locked
cargo run --locked -- --format json check --source-root "$PWD"
PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
cargo run --locked -- --format json build --source-root "$PWD" --output "$PROB_OUTPUT"
```

Git/tar/Perl/Poppler and committed408/fc63 history are test tools. The compiled
builder does not look up Rust/Cargo/Git/Perl at runtime; real check/build also
passed with PATH=/nonexistent and absolute pdflatex. Native Linux and Mac
regression results are in the owning slice's cdc-verification.md.
