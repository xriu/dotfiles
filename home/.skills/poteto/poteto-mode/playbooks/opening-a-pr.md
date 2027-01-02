### Opening a PR

Invoked at the end of every other playbook.

Work from a git worktree off trunk, and keep unrelated work out of it. Rebase into small, landable commits. Run `/deslop` from `cursor-team-kit` over the diff before commit.

Title: `type(scope): subject`, naming a real symbol when one carries the change. Body: a one-minute briefing under 40 lines with these `##` headings in order, dropping empty ones: `## Why`, `## What changed`, `## Scope`, `## Tradeoffs` (only rejected alternatives a reviewer would otherwise ask about), `## Blast Radius`, `## Verification`.

When a visual makes the change easier to review, read the installed `show-me` skill and use its smallest useful view. Put a short sketch under `What changed`, or link to a longer artifact.

Check for a PR on the current branch before creating one. If it exists, update its description without changing its readiness. When the user wants a saved copy, use `.scratch/tasks/<task-slug>/pr-description.md` if that task directory exists. Otherwise use `.scratch/tasks/pr-<number>/description.md`.

Stack follow-ups by base branch. Open new PRs ready, through the run's PR tool with `draft: false`. Without one, use `gh pr create` without `--draft`, or `origin pr create --status open` when Origin's CLI resolves the repository. Read the PR back to confirm the description. Opening a PR does not start a babysit.
