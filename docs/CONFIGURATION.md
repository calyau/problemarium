# Configure the Rust book builder

The Rust builder uses one version-1 TOML schema for the `main` and `staged`
collection profiles. Both complete collection definitions and common defaults
are in [`config/default.toml`](../config/default.toml). The selected `staged`
key adds only its candidate output defaults from
[`config/staged.toml`](../config/staged.toml). Select it with
`--collection staged`.

## Sources and precedence

Configuration is merged in this order, with later values taking precedence:

1. Embedded common defaults, then the embedded overlay for the selected profile.
2. Optional `problemarium.toml` in the selected source root.
3. Optional explicit `--config FILE`.
4. Supported environment values.
5. Explicit `--pdflatex EXECUTABLE`.

Configuration tables merge recursively. A later scalar or array replaces the
earlier value. An explicit false boolean still replaces an earlier true value.
The environment layer accepts only these exact names:

| Environment variable | Configuration value | Accepted form |
| --- | --- | --- |
| `PROBLEMARIUM_RENDER_PDFLATEX` | `render.pdflatex` | Text executable name or path. |
| `PROBLEMARIUM_RENDER_PASSES` | `render.passes` | Positive integer. |
| `PROBLEMARIUM_LOGGING_LEVEL` | `logging.level` | One supported logging level. |
| `PROBLEMARIUM_LOGGING_COLOURED` | `logging.coloured` | Exactly `true` or `false`. |

An unknown variable with the `PROBLEMARIUM_` prefix is an error. There is no
generic arbitrary-environment import, XDG configuration search, automatic
installation, or fallback that downloads a TeX engine. `PROB_OUTPUT` is only a
shell variable; pass it explicitly with `--output "$PROB_OUTPUT"`.

The selected key chooses its collection defaults; the identity namespace does
not select a profile. Both complete shipped collection tables are present
before user configuration is merged, so a partial override to an unselected
profile is valid too. Profile values do not inherit from one another: values
under `collections.main` do not override `collections.staged`, and vice versa.
The `staged` key additionally overlays its output paths before user layers. The
optional source-root file is `<source-root>/problemarium.toml`. A relative
`--config` path is resolved from the caller's current working directory, as are
relative `--source-root` and `--output` command-line paths. Relative collection
and template paths in TOML resolve from the source root. Configured generated
file paths resolve inside the output workspace.

## Main profile schema

All table and field names are case-sensitive. Unknown keys, invalid TOML types,
invalid regular expressions, unknown captures, or unsupported paths are
configuration errors. The default `collections.main` table is the supported
profile. The command's selected profile key (`main`) is distinct from the
inventory/reference identity namespace (`Problems`).

| Field | Default | Meaning and validation |
| --- | --- | --- |
| `schema_version` | `1` | Required schema version; other values are rejected. |
| `collections.main.enabled` | `true` | Enables this profile. |
| `collections.main.validate_order_identifiers` | `true` | Rejects duplicate captured topic/problem order identifiers. Defaults to true when omitted from an external profile. |
| `collections.main.root` | `"Problems"` | Source collection directory, relative to source root. |
| `collections.main.identity_namespace` | `"Problems"` | Stable-reference namespace, separate from the profile key. |
| `collections.main.directory_pattern` | See pattern below. | Regex matching topic/problem directories; it must define the six required named captures. |
| `collections.main.exclude_directory_pattern` | See pattern below. | Regex excluding matching relative directories. |
| `collections.main.primary_template` | `"{stem}.tex"` | Primary TeX filename template. |
| `collections.main.solution_template` | `"{stem}-Solution.tex"` | Optional solution filename template. |
| `collections.main.encoding` | `"windows-1252"` | Only Windows-1252 text conversion is supported. |
| `collections.main.script_extensions` | `["m"]` | Candidate downloadable script extensions. |
| `collections.main.movie_extensions` | `["mov"]` | Candidate downloadable movie extensions. |
| `collections.main.exclude_attachment_pattern` | `"(?i)^x"` | Regex excluding candidate attachment filenames. |
| `collections.main.solution_script_pattern` | `(?i)sol\.m$` | Regex assigning matching scripts the solution role; other scripts use the problem role. |
| `collections.main.template_dirs` | `["books/main", "archive"]` | Ordered relative template-directory candidates. |
| `collections.main.header` | `"ArchiveHeader.tex"` | Required header filename under the selected template directory. |
| `collections.main.placeholder` | `"nosolution.tex"` | Required placeholder filename under the selected template directory. |
| `collections.main.topic_display.remove_order_prefix` | `true` | Removes the leading topic order from the displayed topic name. |
| `collections.main.topic_display.hyphens_to_spaces` | `true` | Replaces hyphens with spaces in the displayed topic name. |
| `render.pdflatex` | `"pdflatex"` | TeX executable selector; can be overridden by the supported environment variable or CLI option. |
| `render.passes` | `3` | Positive number of TeX passes; zero is invalid. |
| `output.book_dir` | `"archive"` for main; `"archivenew"` for staged | Output book directory, relative to the workspace. |
| `output.driver` | `"archive/Archive.tex"` | Generated driver path, relative to the workspace and below `book_dir`. |
| `output.pdf` | `"archive/Archive.pdf"` | Rendered PDF path, relative to the workspace. |
| `output.inventory` | `"inventory.json"` | Inventory path, relative to the workspace. |
| `output.downloads` | `"archive/Auxfiles/{topic}/{problem}/{filename}"` | Attachment destination template, relative to the workspace. |
| `output.geometry` | `"archive/figure-geometry.tsv"` | Rendered figure-fit record path, relative to the workspace. |
| `output.snapshot_root` | Selected collection root (`"Problems"` or `"ProblemsNew"`) | Private source-snapshot root, relative to the workspace; keep it aligned with the selected collection root. |
| `logging.level` | `"info"` | One of `trace`, `debug`, `info`, `warn`, `error`, or `off`. |
| `logging.coloured` | `false` | Enables coloured logger output when true. |

The default discovery pattern is:

```toml
directory_pattern = "^(?P<topic>(?P<topic_order>[0-9]{2})-(?P<topic_name>[^/]+))/(?P<problem>(?P<problem_order>[0-9]{3})-(?P<stem>[^/]+))$"
```

## Staged profile

The `collections.staged` table in `config/default.toml` holds the complete
staged collection definition. When `staged` is selected, the output-only
overlay in `config/staged.toml` supplies the candidate output paths shown
below. Later config layers can override supported fields, including `enabled`
and the validation boolean:

| Field | Default | Meaning |
| --- | --- | --- |
| `collections.staged.enabled` | `true` | Enables this profile. |
| `collections.staged.validate_order_identifiers` | `false` | Disables duplicate-order validation; unprefixed paths are allowed by the matcher independently of this flag. |
| `collections.staged.root` | `"ProblemsNew"` | Candidate source tree relative to the checkout. |
| `collections.staged.identity_namespace` | `"ProblemsNew"` | Stable-reference namespace, separate from the `staged` key. |
| `collections.staged.directory_pattern` | See pattern below. | Captures empty orders for unprefixed paths and up to four leading characters for numeric-leading problem names. |
| `collections.staged.exclude_directory_pattern` | `(^|/)(\.[^/]*|x[^/]*)(/|$)` | Same shipped hidden and `x` directory exclusions as `main`. |
| `collections.staged.primary_template` | `"{stem}.tex"` | Same shipped primary filename template as `main`. |
| `collections.staged.solution_template` | `"{stem}-Solution.tex"` | Same shipped optional solution filename template as `main`. |
| `collections.staged.template_dirs` | `["books/staged", "archivenew"]` | Current templates first; fallback only when the first directory is absent. |
| `collections.staged.header` | `"ArchiveNewHeader.tex"` | Header in the selected template directory. |
| `collections.staged.placeholder` | `"nosolution.tex"` | Placeholder in the selected template directory. |
| `collections.staged.encoding` | `"windows-1252"` | Same shipped text encoding as `main`. |
| `collections.staged.script_extensions` | `["m"]` | Same shipped script suffix as `main`. |
| `collections.staged.movie_extensions` | `["mov"]` | Same shipped movie suffix as `main`. |
| `collections.staged.exclude_attachment_pattern` | `"(?i)^x"` | Same shipped attachment exclusion as `main`. |
| `collections.staged.solution_script_pattern` | `(?i)sol\.m$` | Same shipped solution-script role pattern as `main`. |
| `collections.staged.topic_display.remove_order_prefix` | `false` | Retains the complete topic directory name for display. |
| `collections.staged.topic_display.hyphens_to_spaces` | `true` | Displays hyphens as spaces. |
| `output.book_dir` | `"archivenew"` | Candidate output tree. |
| `output.driver` | `"archivenew/ArchiveNew.tex"` | Generated candidate driver. |
| `output.pdf` | `"archivenew/ArchiveNew.pdf"` | Rendered book for candidate additions. |
| `output.downloads` | `"archivenew/Auxfiles/{topic}/{problem}/{filename}"` | Candidate attachment tree. |
| `output.inventory` | `"inventory.json"` | Workspace-root inventory, same shipped value as `main`. |
| `output.geometry` | `"archivenew/figure-geometry.tsv"` | Candidate figure-fit record. |
| `output.snapshot_root` | `"ProblemsNew"` | Shipped private snapshot root for this profile; alternate snapshot-root mapping is not yet supported. |

```toml
directory_pattern = '^(?P<topic>(?P<topic_order>)(?P<topic_name>[^/]+))/(?P<problem>(?P<problem_order>(?:[0-9][^/]{0,3})?)(?P<stem>[^/]*))$'
```

Candidate order captures are retained in inventory and sorting remains byte
lexical. The flag controls only duplicate-order validation; path safety, unique
logical identities, references, selected inputs, encoding and attachment rules
remain active. Set `collections.staged.validate_order_identifiers = true` to
restore the additional uniqueness check.

A configured directory pattern must define all six names `topic`,
`topic_order`, `topic_name`, `problem`, `problem_order`, and `stem`. Primary and
solution filename templates can use those names. `output.downloads` can use
those six plus `filename`. Primary and solution filename templates and
`output.downloads` use the same one-pass template grammar. Doubled braces
(`{{` and `}}`) emit literal braces; captured values are inserted as values
and are not parsed for more captures. A single unmatched brace or unknown
capture is rejected when templates are validated. The `directory_pattern`
regex operates on the relative `topic/problem` path; TOML literal strings are
useful when regexes contain backslashes.

The default exclusion patterns are:

```toml
exclude_directory_pattern = '(^|/)(\.[^/]*|x[^/]*)(/|$)'
exclude_attachment_pattern = "(?i)^x"
solution_script_pattern = '(?i)sol\.m$'
```

Pattern strings are regular expressions. Extensions are filename suffixes
without a leading dot. Scripts matching `solution_script_pattern` are listed as
solution attachments; the remaining matching scripts and configured movies are
problem attachments, subject to the exclusion pattern.

## Path and template rules

Configured file and directory paths must be relative and cannot contain a
parent traversal (`..`). Collection `root` resolves from source root. Each entry
in `template_dirs` also resolves from source root; `header` and `placeholder`
resolve from the candidate template directory. The first existing complete
template directory is selected. A missing candidate permits trying the next
entry, but an existing incomplete or symlinked candidate is an error; files are
not mixed across candidate directories. Symlink ancestors in template paths are
rejected.

All `output.*` paths resolve from the output workspace. `output.downloads`
expands its template once for each attachment. The layout check rejects
conflicts with the private snapshot, other generated files, and directory
boundaries. Keep the shipped `output.snapshot_root` for the selected profile;
alternate snapshot-root and source-layout remapping are not supported by the
current profiles. A generated file may be below `output.book_dir` (the default driver,
PDF, geometry, and downloads are); it cannot equal or be an ancestor of that
directory. The command itself requires a new output workspace. Local
source-checkout output must be a new physical child below `source/builds/` and
disjoint from selected inputs.

The current main TeX header uses the checked-in book paths. The shared template
grammar does not adapt that header for alternate download layouts, so a custom
destination pattern does not by itself promise working relative links in a
rendered PDF. Alternate-layout TeX macro adaptation remains future work.

## Small explicit overlay

This partial overlay is merged into the embedded defaults; it need not repeat
the rest of the schema:

```toml
[render]
passes = 3

[logging]
level = "warn"
```

Save it as `problemarium-local.toml` in the current directory. `--config` is
resolved from the caller's current working directory:

```sh
./target/release/problemarium check \
  --source-root "$PWD" \
  --config "$PWD/problemarium-local.toml"
```

The same explicit file can be supplied to `build`. See the [CLI reference](CLI.md)
for command paths and result details.
