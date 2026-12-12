# Rust builder CLI (2.0 candidate)

This guide describes the Rust `problemarium` command on `release/2.0.x`. The
S1 builder preserved the frozen 408492d behavior; S2 also checks the Rust main
book against a fresh archive of current `main` at fc63ef9. The Perl entrypoints
remain the maintained release workflow while this candidate is being checked.
This guide is not a publication or release statement.

## Requirements

- Rust and Cargo 1.95.0 to build the command or run it through Cargo. The
  repository pins this toolchain in `rust-toolchain.toml`.
- A selected `pdflatex` and the `kpsewhich` executable beside it for readiness
  checks and rendered builds. The selected TeX distribution must include
  `geometry`, `graphicx`, `amssymb`, `verbatim`, `float`, `amsmath`, and
  `hyperref`.
- Git with the committed 408492d and fc63ef9 objects, `tar`, Perl, and Poppler
  (`pdfinfo`, `pdftotext`) are comparison and verification prerequisites for
  the development test suite. A shallow checkout without those commits cannot
  run the archived Perl comparisons. These are not built-command runtime
  requirements.

A compiled `problemarium` embeds its compiler and builder versions. It does not
need Rust, Cargo, or Git at runtime. A built command still needs the selected
TeX tools for `check` and rendered builds. Generate-only builds do not require
TeX.

On macOS, a bare `pdflatex` name is first searched on `PATH`; when it is absent,
the builder also checks `/Library/TeX/texbin`. A PATH candidate takes
precedence. An explicit absolute or relative executable path is authoritative.
The adjacent `kpsewhich` must come from the same TeX directory. To build the
candidate from source:

```sh
cargo build --locked --release
```

On macOS, install TeX and PDF verification tools with Homebrew. Poppler is for
inspection and the comparison suite.

```sh
brew install perl poppler
brew install --cask mactex-no-gui
```

On Debian or Ubuntu, install TeX and PDF verification tools with:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends \
  git perl poppler-utils texlive-fonts-recommended texlive-latex-extra \
  texlive-pictures texlive-science
```

## Check readiness

From the selected checkout, `check` validates the chosen collection and
selected templates, checks the source census, runs `pdflatex --version`, and
asks adjacent `kpsewhich` to locate the seven required package files. It does
not render a PDF or create an output directory, snapshot, log, inventory, or
build record.

```sh
cargo run --locked -- --format json check --collection main \
  --source-root "$PWD"
```

A check accepts `--collection`, `--source-root`, `--config`, and `--pdflatex`.
It does not accept `--output` or `--generate-only`. `--help` and `--version`
remain plain Clap text even when `--format json` is set. The check result reports
the selected collection key, counts, actual TeX executable and version, and
verified package names. A successful check establishes readiness for a build;
it does not certify a rendered PDF.

## Build

For checkout-local results, first change to the repository root and choose a
new child under its `builds/` directory. These paths are ignored by Git.
External output directories remain supported.

```sh
cd /path/to/problemarium
PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
cargo run --locked -- --format json build \
  --source-root "$PWD" \
  --output "$PROB_OUTPUT"
```

A local output must resolve physically below `source/builds/<new-child>` and
must not overlap the selected collection or template input trees. Other
checkout-local destinations are rejected before parent creation. To store a
build elsewhere, provide a fresh external path:

```sh
PROB_OUTPUT="$HOME/problemarium-builds/main-$(date +%Y%m%d-%H%M%S)"
cargo run --locked -- --format json build \
  --source-root "$PWD" \
  --output "$PROB_OUTPUT"
```

The default command renders `archive/Archive.pdf` using the configured number
of TeX passes. A generate-only build creates the driver, inventory, and copied
attachments but does not claim a PDF:

```sh
PROB_OUTPUT="$PWD/builds/main-sources-$(date +%Y%m%d-%H%M%S)"
cargo run --locked -- --format json build \
  --source-root "$PWD" \
  --output "$PROB_OUTPUT" \
  --generate-only
```

Use `--pdflatex /absolute/path/to/pdflatex` to select an executable. The chosen
basename is retained when launching it, because TeX uses the invocation name
to choose its format. `--config FILE`, `--source-root`, and `--output` paths
resolve from the caller's current directory. Relative collection input and
template paths resolve from the selected source root; configured artifact paths
resolve inside the output workspace. The optional `problemarium.toml` in the
source root is the first configuration layer. An explicit file, supported
environment values, then command-line overrides overlay it in order. The
supported environment names are:

- `PROBLEMARIUM_RENDER_PDFLATEX`
- `PROBLEMARIUM_RENDER_PASSES`
- `PROBLEMARIUM_LOGGING_LEVEL`
- `PROBLEMARIUM_LOGGING_COLOURED`

Existing output files, directories, and symlinks are never replaced.

## Results and failure evidence

Select JSON with `--format json` to receive one result document on stdout. Build
results contain the operation and outcome, selected collection, rendered
status, output path, artifact list with SHA-256 hashes, topic/problem/attachment
counts, diagnostic, and any retained staging path. Check results use the same
flat envelope with `rendered: false`, `output: null`, no artifacts or retained
stage, and a `ready` flag plus tool/package details on success. Check failures
have `ready: false` and `environment: null`. Non-UTF-8 paths are reported in
`path_bytes_hex` when a path cannot be represented as text.

The command returns zero on success. Argument errors return 2; build or check
errors return 1; handled SIGINT and SIGTERM return 130 and 143. A closed stdout
pipe does not change the operation result. Other result-output failures return
1; a build reports the successfully published output location, while a check
never claims to have published anything.

A failed build can retain a sibling `.problemarium-build-*` directory. Preserve
it while diagnosing the reported stage and TeX pass log. A check never creates
a staging directory. Compare the selected input census and effective
configuration in `build-record.json` when that record was reached.

For the frozen-pin and current-main comparisons and regression gates, run
`cargo test --locked` with the stated prerequisites. CI runs are authored in
the workflow but have not been triggered as part of local implementation.
