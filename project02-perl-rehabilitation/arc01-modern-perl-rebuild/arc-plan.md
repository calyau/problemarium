# Arc 1 — Modern Perl rebuild

status: closed
plan-version: 1.0
source-baseline: 24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0

Deliver a safe main/staged book rebuild on Perl 5.44.0, preserving David's current teaching sources and stable IDs, and retain the first main PDF for Arc 2 comparison. This is compatibility delivery; known mathematical/editorial defects remain explicitly pending in the project ledger.

## Slices and dependencies

1. `slice01-safe-book-builder`: shared core-Perl generation for both maintained entrypoints, isolated checked rendering, exact-case mappings, explicit cp1252, historical syntax compatibility, documentation and behavior checks; generate main/staged comparison outputs. Consumes published 1.0.0 and installed Perl/TeX. No downstream slice is pre-created.
2. If review establishes a separate implementation dependency, detail a remediation slice openly; do not silently reduce slice 1.

## Authority and gates

Project plan 1.1 authorizes project-wide Autonomous Mode and local commits. CDC is `/root/project02_cdc`, OpenAI gpt-6.1-sol high; implementation CC will be separate OpenAI gpt-6-luna high. CC exclusively mutates release source during an assignment; CDC owns planning and independent slice acceptance. Fresh CDC or Operator must check arc composition. No push, tag, merge or publication. Preserve main, Dropbox, original manifest, credits and 1.0.0. Existing content/reuse decisions remain David/Duncan gates for Arc 2. Linux is available via local Docker; case-sensitive checks must use container-owned files, not macOS bind-mounted source.

## Verification

All eight historical Perl sources plus added modules parse on selected Perl. Behavioral fixtures prove preserved ordering/IDs, exact matches and ambiguity rejection, script roles, source safety and checked failure. Full main and staged builds exercise the public commands with real TeX; record population, source identity, tool versions, diagnostics and PDF/driver/attachment mapping. First-PDF label warnings are enumerated for Arc 2 rather than hidden. Independent review inspects all substantive source and reruns checks. Arc composition uses a fresh output and independent context at the accepted source pin.

## Version history

- 2026-11-04 — 1.0: open the authorized first usable increment, retaining the complete project acceptance contract.

- 2026-11-05 — closed atb4cb930 after fresh independent CDC PASS; one planned child delivered, no scope change. Known/new corrections retain Arc2/3 homes.
