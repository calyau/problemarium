# Diagnose a Rust PDF build

The Rust command returns a structured error code and stage. In JSON mode, read
`diagnostic.code`, `stage`, `message`, `path`, `path_bytes_hex`, and `cause`, as
well as `retained_stage` when present. For check failures, `ready` is false,
`environment` is null, and no build workspace was created. For build failures,
`output` is null and `artifacts` is empty; a retained private stage may contain
useful logs. A failure before stage creation can have no retained stage.
Never infer that an output was published just because a path exists after an
error. See [CLI](../../CLI.md) for the full result envelope and exits, and
[CONFIGURATION](../../CONFIGURATION.md) for config-layer rules.

| Code | What to check |
| --- | --- |
| `E_ARGUMENT` | Re-read `problemarium --help` or the relevant subcommand help. `build` requires a new `--output`; `check` does not accept `--output` or `--generate-only`. CLI usage errors exit 2. |
| `E_CONFIG` | Read the reported message and cause. Check TOML types and field names, `schema_version`, positive `render.passes`, logging level, regular expressions, required captures, relative paths, and only the four supported `PROBLEMARIUM_*` names. `main` defaults to validating unique order captures; `staged` does not, and `collections.staged.validate_order_identifiers = true` enables that check. The last configuration layer wins; false is a real override. |
| `E_INPUT` | Check the selected collection and exact filenames. The primary file, selected template pair, and referenced files must be readable with exact case. Source symlinks are rejected. An existing incomplete preferred template directory is an error; fallback is only for a missing candidate. Unknown or disabled profile keys also fail here. |
| `E_SOURCE_CHANGED` | A selected input or template may have changed or become unreadable during checking or copying; preserve any retained stage, stabilize genuinely changed inputs, then retry with a fresh output. A non-shipped `output.snapshot_root` can also trigger this diagnostic while inputs remain unchanged; keep the shipped value for the selected profile until alternate snapshot mapping is supported. |
| `E_ENCODING` | The selected text must use the supported Windows-1252 conversion. Undefined bytes are reported with their offset. Non-UTF-8 paths or supported environment values report byte details; `path_bytes_hex` is an exact path-byte representation where available. Inspect original bytes before editing or recoding them. |
| `E_RENDER` | Check the selected `pdflatex`, adjacent `kpsewhich`, and required package queries. For a failed TeX pass or final reference check, open the named retained `archive/pdflatex-pass-N.log` and inspect the first `!` error and surrounding lines. Use an explicit `--pdflatex` path when the selected TeX installation is ambiguous. |
| `E_OUTPUT_EXISTS` | Choose a different output path. Files, directories, and symlinks count as existing outputs. A competing process may have created the requested name; the builder does not replace it. |
| `E_PUBLICATION_UNSUPPORTED` | The selected filesystem cannot provide the builder's required safe no-replace publication operation. Choose a supported local filesystem and a new output path. Do not try to replace the destination manually as part of the failed build. |
| `E_CANCELLED` | SIGINT returns 130 and SIGTERM returns 143. The build reports no completed output/artifacts. Preserve the actual retained stage and logs if present; a request before staging may leave no stage. |
| `E_IO` | Read the action, path, and underlying cause. Check filesystem access, space, and availability of the requested directory. A check has no output workspace; a build may have retained a stage. |
| `E_LOGGING` | Check `logging.level`, `logging.coloured`, and the underlying logger setup cause. Valid levels are `trace`, `debug`, `info`, `warn`, `error`, and `off`. |

`stage` identifies where a diagnostic arose: arguments, configuration,
discovery, snapshot, generation, rendering, publication, or reporting. A path
may be present in readable form; when a path cannot be represented as UTF-8,
the JSON diagnostic uses `path_bytes_hex`. `cause` gives the underlying I/O,
parser, or external-tool error when one was captured. A failed build retains a
stage path only when the private workspace is available and its location is
known.

For output errors, use a new physical output path. Checkout-local outputs must
be below `source/builds/` and disjoint from selected inputs; external outputs
are also supported. Existing paths are not overwrite targets. Do not remove a
retained stage until its logs and generated driver have been inspected.

## Generated PDF and download checks

A generated PDF should be kept beside its nested `archive/Auxfiles/` tree for
`main` or `archivenew/Auxfiles/` for `staged`. If a script download does not work, compare the PDF URI with the inventory's
attachment destination and confirm the matching bytes were copied. The tested
PDF.js 6.5.438 workflow requires its configured `docBaseUrl` set to the loaded
PDF URL at `webviewerloaded` and serves the bundle over loopback HTTP. Generic
PDF.js, Preview, `file://`, Firefox GUI, and arbitrary readers are not covered
by that tested configuration. The current book's two historical MIT citation
URLs are not local downloads.

A successful TeX run is not a mathematical review or MATLAB/Simulink execution
check. Report only the rendering, text, geometry, visual, and download checks
actually performed.
