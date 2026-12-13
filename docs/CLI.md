# Problemarium command line

The Rust command builds the current main book or candidate additions to the
main collection from the supplied 2.0 source checkout through the same `build`
and `check` commands. It is not a published binary or package. Select the
candidate additions with `--collection staged`.

## Build the command

To build from source, use Rust and Cargo 1.95 in the checkout:

```sh
cargo build --locked --release
```

This creates `target/release/problemarium`. A compiled command embeds its
compiler and builder versions and does not need Rust, Cargo, or Git at runtime.
A readiness check or rendered build needs TeX; generate-only does not. See
[setup](skills/generate-pdf/setup.md) for prerequisites and
[configuration](CONFIGURATION.md) for every setting and precedence rule.

## Commands and options

The executable help is the authority for flag spellings. These invocations
show the installed command's current syntax:

```sh
./target/release/problemarium --help
./target/release/problemarium build --help
./target/release/problemarium check --help
```

`--format <text|json>` is global and defaults to `text`. Both commands accept
`--collection <KEY>` (default `main`), `--source-root <PATH>` (default `.`),
optional `--config <FILE>`, and optional `--pdflatex <EXECUTABLE>`. `build`
also requires `--output <NEW_DIR>` and accepts `--generate-only`. `check` has
no output or generate-only option.

Build a fresh rendered book from the checkout root:

```sh
(
  set -e
  ./target/release/problemarium check --source-root "$PWD"
  PROB_OUTPUT="$PWD/builds/main-$(date +%Y%m%d-%H%M%S)"
  ./target/release/problemarium build \
    --source-root "$PWD" \
    --output "$PROB_OUTPUT"
  test -s "$PROB_OUTPUT/archive/Archive.pdf"
  printf 'PDF: %s\n' "$PROB_OUTPUT/archive/Archive.pdf"
)
```

For candidate additions to the main collection, select `staged` on both commands:

```sh
(
  set -e
  ./target/release/problemarium check --collection staged --source-root "$PWD"
  PROB_OUTPUT="$PWD/builds/staged-$(date +%Y%m%d-%H%M%S)"
  ./target/release/problemarium build --collection staged \
    --source-root "$PWD" --output "$PROB_OUTPUT"
  test -s "$PROB_OUTPUT/archivenew/ArchiveNew.pdf"
  printf 'PDF: %s\n' "$PROB_OUTPUT/archivenew/ArchiveNew.pdf"
)
```

Use a read-only readiness check before a requested PDF build:

```sh
./target/release/problemarium check --source-root "$PWD"
```

`check` validates the selected inputs and templates, queries the selected TeX
version, and verifies seven required packages. It creates no output workspace,
snapshot, log, inventory, or build record. It is a readiness check, not a PDF
render.

Use generate-only only when no PDF is being requested:

```sh
PROB_OUTPUT="$PWD/builds/main-sources-$(date +%Y%m%d-%H%M%S)"
./target/release/problemarium build \
  --source-root "$PWD" \
  --output "$PROB_OUTPUT" \
  --generate-only
```

The result has `rendered: false` and no PDF artifact. `PROB_OUTPUT` is a shell
variable passed to `--output`; it is not a configuration environment variable.

`--source-root` selects the input checkout. `--config` and `--source-root`
relative paths resolve from the caller's current working directory. `--output`
also resolves from the caller's current directory and must be new. For an output
inside the source checkout, use a physical child of `source/builds/`, disjoint
from selected collection and template inputs. External output is supported.
`--pdflatex` selects the TeX executable; an explicit path is authoritative.
On macOS a bare executable name is searched on `PATH` first and then in
`/Library/TeX/texbin`. The `kpsewhich` used for packages must be beside the
selected engine.

## Configuration selection

The default profile key is `main`; pass `--collection staged` for candidate
additions. Only the selected key chooses its embedded defaults. The staged
profile uses `ProblemsNew` as its source root and reference namespace and
defaults to `archivenew/ArchiveNew.pdf`. Its embedded settings follow common
defaults and precede the optional source-root `problemarium.toml` overlay;
`--config FILE` adds an explicit overlay. Supported environment values and then
`--pdflatex` are applied afterward. Tables merge recursively; arrays and scalar
values from later layers replace earlier values. The only supported
configuration environment names are `PROBLEMARIUM_RENDER_PDFLATEX`,
`PROBLEMARIUM_RENDER_PASSES`, `PROBLEMARIUM_LOGGING_LEVEL`, and
`PROBLEMARIUM_LOGGING_COLOURED`. Unknown names with the `PROBLEMARIUM_` prefix
are errors. See [CONFIGURATION.md](CONFIGURATION.md) for the exact schema and
path bases.

## Results

Text mode prints a short success or error summary. JSON mode prints one schema
version 1 document on stdout. Logging and text diagnostics go to stderr; a JSON
result is not mixed with log lines. `--help` and `--version` always remain plain
Clap text, even when `--format json` is present.

A successful build result has this shape:

```json
{
  "schema_version": 1,
  "operation": "build",
  "outcome": "success",
  "collection": "main",
  "rendered": true,
  "output": "/path/to/new-output",
  "artifacts": [
    {"path": "archive/Archive.pdf", "role": "pdf", "sha256": "…"}
  ],
  "counts": {"topics": 20, "problems": 213, "attachments": 40},
  "diagnostic": null,
  "retained_stage": null
}
```

The example counts describe one observed full-main run; they can change as
selected source content changes. Generate-only has `rendered: false` and omits
the PDF from `artifacts`.

A successful check uses the same flat result fields, with `rendered: false`,
`output: null`, `artifacts: []`, and `retained_stage: null`. It adds
`"ready": true` and an `environment` object containing `builder_version`,
`compiler`, `pdflatex`, `tex_version`, and the verified `packages`. A failed
check sets `ready: false` and `environment: null`; it never claims a published
output.

Errors have `outcome: "error"`, `rendered: null`, `output: null`, and an empty
artifact list. `diagnostic` contains a stable error `code`, `stage`, `message`,
optional `path`, `path_bytes_hex`, and `cause`. `counts` can be null if the
failure occurred before discovery. `retained_stage` is a path when a build had
created a private stage; it is null when there was no stage or no recoverable
stage path. A check failure does not create a stage.

The command returns 0 for success, 2 for argument/usage errors, and 1 for a
build, check, logging, or result-output failure. A handled SIGINT returns 130;
a handled SIGTERM returns 143. BrokenPipe on stdout does not change the
operation's result. Other result-output failures return 1; after a successful
build the diagnostic says that the published output remains, while a check
never claims publication.

For failed builds, preserve any retained `.problemarium-build-*` directory and
inspect the path, stage, cause, and TeX pass log before retrying. Failures before
staging can have no retained stage. Never infer success or publication merely
because a path exists after an error. See the code-specific
[troubleshooting guide](skills/generate-pdf/troubleshooting.md).
