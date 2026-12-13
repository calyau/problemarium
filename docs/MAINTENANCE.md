# Maintenance and teaching-source boundaries

The Rust `check` and `build` commands read teaching-source inputs without
changing them. A build writes a separate output workspace and leaves the
selected problems, topics, templates, and saved books intact. Commands for
creating, editing, or retiring teaching-source problems and topics are not yet
implemented.

For the supported main-book workflow, see [BUILDING](BUILDING.md) and the
[CLI reference](CLI.md). The [MATLAB examples](MATLAB.md) document a bounded
set of numerical checks; they do not certify every model or all mathematics.
Unresolved source questions remain in [historical issues](provenance/HISTORICAL-ISSUES.md),
and source acknowledgements and terms remain in [source notices](provenance/SOURCE-NOTICES.md).
