---
name: go-status
description: Review open issues and PRs, then show the implementation and merge order as a visual board
disable-model-invocation: true
---

# Go status

Show the current tracker state and the order of implementation and merge as a visual report.

## Steps

1. Read the tracker state with `gh` from the repo root:
   - Open issues: `gh issue list --state open --json number,title,labels,blockedBy`.
   - Recent closed issues and merged PRs: same commands with `--state closed` / `--state merged --limit 10`.
   - Open PRs: `gh pr list --state open --json number,title,headRefName,mergeable,mergeStateStatus,statusCheckRollup,closingIssuesReferences`.
   - Open blockers for each open issue: `gh api repos/{owner}/{repo}/issues/<n> --jq .issue_dependencies_summary.blocked_by`.
   - Running workers, when present: `git worktree list` and the factory run directory.

   Done when every open issue and open PR has its state, blockers, and checks.

2. Group the issues into chains. A chain is one parent issue plus its children (sub-issue link or `Part of #N` in the body). A child is ready when it has zero open blockers. Sort ready work by issue number.

3. Render the report with the sections below, in this order. Keep the review read-only: do not merge, close, or edit anything.

## Report layout

Use a fenced code block for each visual section so the box lines stay aligned.

### Header box

```
╔══════════════════════════════════════════════════════════════════╗
║  REPO · YYYY-MM-DD HH:MM UTC                                     ║
║  Open PRs: N     Open issues: M                                  ║
╚══════════════════════════════════════════════════════════════════╝
```

### Progress by chain

One row per chain: name, parent issue, 20-cell bar, merged children count, next action.

```
Datadog     #52  ████████████████████  4/4 children merged   ▓ open → CLOSE
Jira        #62  ████████████████████  4/4 children merged   ✅ closed
UI prebuild #24  ░░░░░░░░░░░░░░░░░░░░  0/6 tasks             ⏸ parked
```

Legend: `█` done, `░` open, `▓` all children done but parent open, `✅` closed, `⏸` parked.

### Dependency graph

A tree per chain. Mark each node with `✅` (closed, with its PR), `▓` (open parent), or `⏸` (parked). End a complete chain with `└──► ALL DONE ──► close #N`.

```
Datadog  #52 ▓ open
         ├── #53 ✅ PR #68
         ├── #54 ✅ PR #71
         └── #56 ✅ PR #77
                        └──► ALL DONE ──► close #52
```

### Board

A five-column box: `PARKED | READY | IN PROGRESS | IN REVIEW | DONE`.

```
┌──────────────┬────────┬─────────────┬───────────┬──────────────────────┐
│  PARKED      │ READY  │ IN PROGRESS │ IN REVIEW │ DONE                 │
├──────────────┼────────┼─────────────┼───────────┼──────────────────────┤
│ #24 (blocked)│  —     │  —          │  —        │ #53 #54 #55 #56      │
└──────────────┴────────┴─────────────┴───────────┴──────────────────────┘
```

### What to do next

A numbered block with the next actions and two labeled lines:

```
  1. Merge PR #77 when check passes  ──►  close #56, close #52
  2. Start #66                        ──►  remove label `blocked`
  3. Stop. No code work is left.

  Merge order:  #77, then the PR for #66
  Start order:  #66
```

### Skip and risk note

End with one or two lines: what you did not verify and the remaining risk. Name open manual steps, such as a live check that needs a connected account.

## Rules

- Use ASD-STE100 Simplified Technical English: short sentences, active voice, one idea per line.
- Keep the report scannable for an ADHD reader: sections, code blocks, and short lines.
- Use this visual layout for every run. Add a table only when a section cannot hold the data.
- Show issues as `#N`, PRs as `PR #N`, and states with the legend marks above.
