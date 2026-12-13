# Set up the Rust book builder

There are three different tool paths: building the Rust command from source,
running a compiled command, and running the development comparison suite. They
have different prerequisites. The maintained 1.1 Perl workflow has its own
[setup and usage guide](../../PERL.md).

## Build the command from source

The supplied source checkout pins Rust and Cargo 1.95 in
`rust-toolchain.toml`. Install the Rust toolchain with the official
[Rust installation instructions](https://rust-lang.org/install), then run from
the repository root:

```sh
rustc --version
cargo --version
cargo build --locked --release
```

The first two commands should report version 1.95.0. The build produces
`target/release/problemarium`. There is no published 2.0 binary download or
`cargo install` package to use instead.

## Run a compiled command

The compiled command does not need Rust, Cargo, Git, or Perl at runtime. A
readiness check and a rendered build need a TeX Live installation that supplies
`pdflatex`, `kpsewhich` in the same TeX directory, and these seven LaTeX package
files: `geometry.sty`, `graphicx.sty`, `amssymb.sty`, `verbatim.sty`,
`float.sty`, `amsmath.sty`, and `hyperref.sty`. Generate-only needs no TeX
executable or package lookup.

Check the selected tools:

```sh
command -v pdflatex
pdflatex --version
command -v kpsewhich
kpsewhich geometry.sty
kpsewhich graphicx.sty
kpsewhich amssymb.sty
kpsewhich verbatim.sty
kpsewhich float.sty
kpsewhich amsmath.sty
kpsewhich hyperref.sty
```

The CLI's `check` command performs its own version and seven-package queries.
Use `--pdflatex /absolute/path/to/pdflatex` to select a specific engine; its
adjacent `kpsewhich` must be available. On macOS, when `pdflatex` is given as a
bare name, the command searches `PATH` first and then the standard
`/Library/TeX/texbin` location. If the PATH candidate is wrong, set the explicit
engine path. Linux does not use that macOS fallback.

For the supported TeX distributions, use the official [MacTeX](https://www.tug.org/mactex/)
site on macOS or the [TeX Live acquisition and installation information](https://www.tug.org/texlive/acquire.html)
on Linux. Existing suitable TeX installations can be reused; the builder does
not install or download TeX packages automatically.

Run a read-only check before a rendered build. The shell stops if the check
fails:

```sh
(
  set -e
  ./target/release/problemarium check --source-root "$PWD"
  PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
  ./target/release/problemarium build \
    --source-root "$PWD" \
    --output "$PROB_OUTPUT"
)
```

If a PDF is not requested and TeX is unavailable, a deliberate generate-only
build can create the driver and downloads with no PDF claim. Do not use that
result as a rendered build.

## Run development comparisons

`cargo test --locked` runs repository tests that compare current-main behavior
with frozen Perl references and inspect rendered PDFs. These are development
checks, not compiled-command runtime dependencies. The reference comparisons
need Git and `tar`, a checkout containing the committed reference objects
`408492de7f60b028e7458277dab1f5f833931f45` and
`fc63ef9fc03a65a6cf740666341f5c5db5be926f`, Perl, and Poppler's `pdfinfo` and
`pdftotext`, in addition to Cargo and the selected real TeX engine. A shallow
checkout that lacks those Git objects cannot run all archived-source
comparisons. The tests do not fetch references from the network.

These comparison tools are not needed for ordinary use of the compiled Rust
command. See [CLI](../../CLI.md) for supported runtime behavior and
[CONFIGURATION](../../CONFIGURATION.md) for profile settings.
