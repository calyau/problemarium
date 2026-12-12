# Rust builder CLI (2.0 candidate)

This guide describes the Rust `problemarium` command on `release/2.0.x`. The
first builder slice generates and renders the main collection. The Perl
entrypoints remain the maintained release workflow while this candidate is
being checked; this CLI is not a publication or release statement.

## Requirements

- Rust and Cargo 1.95.0, selected by `rust-toolchain.toml`.
- A TeX Live installation with `pdflatex` for a rendered build.
- Poppler (`pdfinfo` and `pdftotext`) for PDF inspection and the full comparison
  test suite.
- Perl for the frozen 408492d generator comparison in `cargo test`.

On macOS, install the tools with Homebrew. MacTeX includes the LaTeX packages
used by the book; Poppler provides the PDF inspection commands.

```sh
brew install perl poppler
brew install --cask mactex-no-gui
export PATH="/Library/TeX/texbin:$(brew --prefix perl)/bin:$PATH"
```

On Debian or Ubuntu, the focused real-PDF and PDF inspection requirements are:

```sh
sudo apt-get update
sudo apt-get install --no-install-recommends \
  git perl poppler-utils texlive-fonts-recommended texlive-latex-extra \
  texlive-pictures texlive-science
```

## Build

Run from the repository root. Choose a new output directory outside the source
checkout for each build.

```sh
PROB_OUTPUT="$HOME/problemarium-builds/main-$(date +%Y%m%d-%H%M%S)"
cargo run --locked -- --format json build \
  --source-root "$PWD" \
  --output "$PROB_OUTPUT"
```

The default command renders `archive/Archive.pdf`, using the configured number
of `pdflatex` passes. To generate the driver, inventory, and copied attachments
without invoking TeX, add `--generate-only`; its result explicitly says that no
PDF was rendered.

```sh
PROB_OUTPUT="$HOME/problemarium-builds/main-sources-$(date +%Y%m%d-%H%M%S)"
cargo run --locked -- --format json build \
  --source-root "$PWD" \
  --output "$PROB_OUTPUT" \
  --generate-only
```

Use `--pdflatex /absolute/path/to/pdflatex` to select an executable. The chosen
executable name is preserved when it is launched, because TeX can use that name
to select its format. `--config FILE` reads an explicit TOML file relative to
the current working directory. Relative input and template paths in collection
configuration resolve from the selected source root; configured artifact paths
resolve inside the output workspace. CLI `--source-root`, `--config`, and
`--output` paths resolve from the caller's current directory. The optional
`problemarium.toml` in that root is the first file layer. An explicit file,
supported environment values, then command-line options overlay it in order.
The supported environment names are:

- `PROBLEMARIUM_RENDER_PDFLATEX`
- `PROBLEMARIUM_RENDER_PASSES`
- `PROBLEMARIUM_LOGGING_LEVEL`
- `PROBLEMARIUM_LOGGING_COLOURED`

`--help`, `build --help`, and `--version` use plain Clap text, including when
`--format json` is present. These informational outputs are not JSON result
documents. Output paths must name a new directory outside the selected source
tree. Existing files, directories, and symlinks are never replaced.

## Results and failure evidence

Select JSON with `--format json` to receive one JSON document on stdout. It
includes the operation and outcome, selected collection, rendered status,
output path, artifact list with SHA-256 hashes, topic/problem/attachment
counts, diagnostic, and any retained staging path. A generate-only success has
`rendered: false`; it does not claim that a PDF exists. Non-UTF-8 path bytes
are reported in `path_bytes_hex` when a path cannot be represented as text.

The command returns zero on success. Argument errors return 2; build errors
return 1; handled SIGINT and SIGTERM return 130 and 143. A closed stdout pipe
does not change the build result. Other result-output failures return 1 and
report where a successfully published output remains.

An unsuccessful build can retain a sibling `.problemarium-build-*` directory.
Preserve it while diagnosing the reported stage and TeX pass log. Do not delete
or edit the selected teaching source as part of routine generation. Compare the
input census and effective configuration in `build-record.json`, when that
record was reached, while tracing a build.

For the full frozen-pin comparison and regression gates, see
[`docs/BUILDING.md`](BUILDING.md) and run `cargo test --locked` with the stated
prerequisites. Local test evidence does not imply that hosted CI has run.
