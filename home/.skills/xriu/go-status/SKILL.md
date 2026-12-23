---
name: go-status
description: Review open issues and PRs, then show the implementation and merge order as a visual board
disable-model-invocation: true
---

# Go status

Read-only report: inspect the repo tracker and print the current state, implementation order, and merge order. Do not merge, close, or edit anything.

## Steps

1. Read tracker and worker state from the repo root:
   - Repo identity and default base branch:
     `gh repo view --json nameWithOwner,defaultBranchRef`
   - Open issues (open blockers are `blockedBy.nodes` where `state == "OPEN"`):
     `gh issue list --state open --limit 100 --json number,title,labels,blockedBy,parent,subIssuesSummary,body`
   - Recent closed issues and merged PRs (to fill active-chain progress, find `in-epic` child merges, and list recently finished chains):
     `gh issue list --state closed --limit 20 --json number,title,parent,closedByPullRequestsReferences,subIssuesSummary`
     `gh pr list --state merged --limit 20 --json number,title,headRefName,baseRefName,closingIssuesReferences`
   - Open PRs:
     `gh pr list --state open --limit 50 --json number,title,headRefName,baseRefName,isDraft,mergeable,mergeStateStatus,reviewDecision,labels,statusCheckRollup,closingIssuesReferences`
   - Active workers (when present):
     - If `${XDG_STATE_HOME:-~/.local/state}/rex-plugins/factory/active.json` exists, read it and filter entries to this `owner/repo` (covers `local` and `microvm` workers, with `kind`, `branch`, `agent`, `startedAt`). Inspect `runs/<id>/` beside it only when you need a local run's outcome or `needs-info` marker.
     - Run `git worktree list`. When `active.json` is absent, infer running workers from worktrees and `factory:running` labels.
     - Flag orphan claims (open issue with `factory:running` and no entry in `active.json`) and stale worktrees (worktree for a closed issue).

   Done when every open issue and open PR has its parent/epic link, open blockers, checks, and worker state (including orphan claims).

2. Group work into chains and assign states:
   - **Chain**: one parent issue plus its children (`parent.number`, `subIssuesSummary`, or `Part of #N` in body). Link PRs to issues via `closingIssuesReferences` or head branch name (`agent/issue-<n>`), because GitHub leaves `closingIssuesReferences` empty when `baseRefName` is not the default branch.
     - **Epic chain** (`factory:epic` label, or an `agent/issue-<parent>` branch targeted by child PRs): child PRs merge into `agent/issue-<parent>` and leave child issues open as `in-epic`; one **landing PR** (`agent/issue-<parent> -> <base>`) merges and closes the parent and all children together.
     - **Standard chain** (no `factory:epic`): child PRs merge into `<base>` and close their child issues; when all children close, close the parent manually.
   - **Standalone**: place open issues with no parent and open PRs with no linked issue (such as Dependabot or manual PRs) under `Standalone`.
   - Sort ready work by issue number (oldest first).
   - Assign each item one state using the **State model** table below (top-down, first match wins).

   Done when every open issue and open PR belongs to a chain or `Standalone` and has one state and board column.

3. Render the report using the **Report layout** sections in order.

## State model

Evaluate child and standalone items top-down; the first matching row wins.

| State       | Rule                                                                                                                                         | Mark | Board column                                                                                                                              |
| ----------- | -------------------------------------------------------------------------------------------------------------------------------------------- | ---- | ----------------------------------------------------------------------------------------------------------------------------------------- |
| Closed      | Issue is closed (within an active or recently finished chain)                                                                                | `✅` | `DONE`                                                                                                                                    |
| In-epic     | Open child whose PR merged into `agent/issue-<parent>`                                                                                       | `◆`  | `DONE` (tag `in-epic`)                                                                                                                    |
| In review   | Open non-draft PR (add check tag: `[CI ✓]`, `[CI ✗]`, `[CI …]`, `[conflict]`, `[review]`, or active `fix-pr`/`review` worker)                | `◐`  | `IN REVIEW`                                                                                                                               |
| In progress | Active worker in `active.json`, open draft PR, or (when `active.json` is absent) `factory:running` / active worktree                         | `●`  | `IN PROGRESS`                                                                                                                             |
| Parked      | Open `blockedBy`, orphan claim, `needs-info`, `needs-triage`, `factory:vetoed`, `blocked`, paused/stopped epic, or missing `ready-for-agent` | `⏸`  | `PARKED`                                                                                                                                  |
| Ready       | `ready-for-agent`, zero open blockers, no open PR, no active worker                                                                          | `○`  | `READY`                                                                                                                                   |
| Open parent | Parent / epic issue (`open`, `ready to land`, or `ready to close`)                                                                           | `▓`  | Omit while children remain open; show in `IN REVIEW` if landing PR is open, `READY` if ready to land/close, or `PARKED` if paused/stopped |

## Report layout

Use one fenced code block per visual section so lines stay aligned. Keep double-width emojis out of drawn box borders (`Header box` and `Board`) so vertical lines stay straight.

### Header box

```
╔══════════════════════════════════════════════════════════════════╗
║  REPO · YYYY-MM-DD HH:MM UTC                                     ║
║  Open PRs: N     Open issues: M     Active workers: K            ║
╚══════════════════════════════════════════════════════════════════╝
```

### Progress by chain

One row per active chain (plus `Standalone` when present, and recently closed chains from the last 20 closed issues when helpful): name, parent issue, 20-cell bar (`█` closed or in-epic, `░` open), progress count, and next state.

```
TLA-ts fixes  #268  █████░░░░░░░░░░░░░░░  1/4 in-epic           ▓ open (epic)
Datadog       #52   ████████████████████  4/4 children merged   ▓ ready to close
Jira          #62   ████████████████████  4/4 children merged   ✅ closed
UI prebuild   #24   ░░░░░░░░░░░░░░░░░░░░  0/6 tasks             ⏸ parked
Standalone    —     ░░░░░░░░░░░░░░░░░░░░  0/1 open              ○ 1 ready
```

Legend: `█` done/in-epic, `░` open, `▓` open parent, `✅` closed, `◆` in-epic, `◐` in review, `●` in progress, `○` ready, `⏸` parked.

### Dependency graph

One tree per active chain (plus `Standalone` when present). Use the marks from **State model**, show open blockers with `← #N`, and include PR numbers with compact status tags. End an epic chain with `└──► ALL IN EPIC ──► open & merge landing PR for #N`, and a standard chain with `└──► ALL DONE ──► close #N`.

```
TLA-ts fixes  #268 ▓ open (epic · agent/issue-268)
              ├── #269 ◆ PR #273 (merged into agent/issue-268)
              ├── #270 ◐ PR #274 [CI ✓] → agent/issue-268
              ├── #271 ● in progress · local/pi
              └── #272 ⏸ blocked ← #271
                           └──► ALL IN EPIC ──► open & merge landing PR for #268

Datadog       #52 ▓ ready to close
              ├── #53 ✅ PR #68
              ├── #54 ✅ PR #71
              └── #56 ✅ PR #77
                           └──► ALL DONE ──► close #52
```

### Board

A five-column box: `PARKED | READY | IN PROGRESS | IN REVIEW | DONE`. Keep cells ASCII/text-only (no emojis) so borders align. Scope `DONE` to children of the chains shown in this report.

```
┌────────────────┬───────┬─────────────┬──────────────────────────┬────────────────────────┐
│ PARKED         │ READY │ IN PROGRESS │ IN REVIEW                │ DONE                   │
├────────────────┼───────┼─────────────┼──────────────────────────┼────────────────────────┤
│ #272 (blk #271)│ —     │ #271        │ #270 (PR #274 CI ok)     │ #269 (in-epic)         │
│ #24 (blocked)  │ —     │ —           │ —                        │ #53 #54 #55 #56        │
└────────────────┴───────┴─────────────┴──────────────────────────┴────────────────────────┘
```

### What to do next

A numbered list of concrete actions (including orphan claims or stale worktrees when present), followed by `Merge order` and `Start order`. Always write issues as `#N` and PRs as `PR #N`.

```
  1. Merge PR #274 into agent/issue-268 when CI passes  ──►  #270 moves to in-epic
  2. Wait for #271 worker to open PR                    ──►  unblocks #272
  3. Start #272 after #271 lands in epic                ──►  then open landing PR for #268

  Merge order:  PR #274 (to epic), then PR for #271, PR for #272, then landing PR for #268
  Start order:  #272 (after #271)
```

### Skip and risk note

End with one or two lines: what you did not verify and the remaining risk. Name open manual steps, such as a live check that needs a connected account, or a missing `active.json`.

## Rules

- Use ASD-STE100 Simplified Technical English: short sentences, active voice, one idea per line.
- Keep the report scannable for an ADHD reader: sections, code blocks, and short lines.
- Use this visual layout for every run. Add a table only when a section cannot hold the data.
- Write issues as `#N`, PRs as `PR #N`, and states using the **State model** marks.
