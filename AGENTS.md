# Problemarium planning

Planning lives on orphan branch `planning` in `.worktrees/planning`.
Project directories use `projectNN-<slug>`; audit artifacts live in
`project01-legacy-assessment/slice01-full-audit/artifacts/`.
This follows Duncan's explicit request for the collaboration-framework planning
worktree setup (2026-11-02). Do not edit or commit imported source during audit.
Do not create `original` or tag `1.0.0` until contributor confirmation.
Audit findings are doer-attested; no independent acceptance is implied.

## Current release and follow-on planning

Contributor confirmation was received and `1.0.0` published on 2026-11-04 at
`24d5096e31ab63f68f4b5f9d7fd19aee98c3f4a0`. The earlier hold was satisfied
for that tag; no `original` branch was created. Further history rewrites and
release publication need their own instruction.

Project 2 uses `project02-perl-rehabilitation/project-plan.md` and its sibling
`ledger.md` in this same planning worktree. It is a planning-only draft for
current-Perl compatibility, two PDF regenerations around the known bug fixes,
and Windows support removal. No implementation arc is active or assigned.

## Project 2 execution authorization

Duncan enabled Autonomous Mode for Project 2 on 2026-11-04: CDC OpenAI
`gpt-6.1-sol` high; CC OpenAI `gpt-6-luna` high. Source branch is
`release/1.1.x`, worktree `.worktrees/release-1.1.x`; planning stays here.
Local implementation/review/commits are authorized. Main merges, release tags,
pushes and publication remain separately gated. The prior planning-only status
is superseded by project-plan version 1.1; existing audit evidence remains unchanged.

## Project 3 planning

Duncan authorized drafting the Rust builder plan on 2026-11-30, including actual
pdflatex PDF generation. Reuse the established orphan planning branch/worktree
under project03-rust-builder, with project-plan.md, design.md, and ledger.md.
This follows the repository's existing projectNN convention. Project 3 is a
draft for review. Project 2 execution/model selections are scoped to Project 2.
