---
name: go-issue
description: Create, update or label issues on the repo tracker
disable-model-invocation: true
---

# Go issue

The mode is the first word after the skill name: `create`, `update` or `labels`.

## Read the repo rules first

Read `AGENTS.md`, `docs/agents/issue-tracker.md` and `docs/agents/triage-labels.md` when they exist. The repo doc wins on labels, commands and issue format. When the repo has none, use GitHub issues and the five triage labels.

Done when you know which labels exist and how the repo links a parent issue to its sub-issues.

## create

One finding is one standalone issue. Two or more findings are one parent issue and one sub-issue per finding.

1. Write each issue body with a `## Scope` section: the exact paths the issue touches, each in backticks.
   Done when every issue body has a `## Scope` section.
2. Create the issues. A standalone issue has no parent link. For two or more findings, create the parent issue first with no labels, then create each sub-issue, one at a time, with `gh issue create --parent <number>`, and put each real blocker in `--blocked-by <number>`. Add no edge for a blocker that does not gate it.
   Done when every issue exists and the parent issue lists every finding as a sub-issue.
3. Run the `labels` mode on every issue, parent first.
   Done when every issue has its labels, read back with `gh issue view <number> --json labels,subIssues,blockedBy`.

## update

1. Take the target issues from the conversation. Ask for the numbers when the conversation holds two issue sets.
2. Update each body to match the recommendations. Read the current body first, and change only the lines a recommendation names.
   Done when every recommendation is in an issue body.
3. Create one sub-issue per new finding, as in `create` step 2.
   Done when every new finding has a sub-issue.
4. Run the `labels` mode on every changed issue.
   Done when every changed issue has its labels, read back with `gh issue view <number> --json labels`.

## labels

Give every issue one category label, `bug` or `enhancement`, and the state label the repo's label table names.

- A parent issue of an epic gets the repo's epic label (`factory:epic` in `rex-plugins`).
- A sub-issue and a standalone issue get `needs-triage` when they carry no state label yet.
- Remove `needs-triage` from an issue that carries `ready-for-agent` or `ready-for-human`.

A person adds `ready-for-agent`. Leave that label off and print the command the person runs for each issue that waits for it:

    gh issue edit <number> --add-label ready-for-agent --remove-label needs-triage

Done when the parent issue carries its epic label and its category, every sub-issue and standalone issue carries its category and its state, and the reply prints that command for each issue that waits for `ready-for-agent`.
