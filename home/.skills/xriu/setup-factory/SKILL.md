---
name: setup-factory
description: "Configure this repo for the software factory: port AGENTS.md and docs/agents from the factory repo, create the labels, add the repo to the factory config, and prove it with a dry-run tick."
disable-model-invocation: true
---

# Setup factory

Configure the current repo for the software factory.

The **factory clone** is the clone that holds `extensions/factory/bin/factory-tick`. Find its path as the `localPath` of the `repos` entry in the factory config (`~/.config/*/factory/config.json`) that holds that file. When the config or that entry is absent, stop and ask for the path. Read these files from the factory clone first:

- `AGENTS.md`
- `docs/agents/issue-tracker.md`
- `docs/agents/triage-labels.md`
- `docs/agents/domain.md`
- `extensions/factory/AGENTS.md`

The repo doc wins only on its own facts: layout, check command, and doc budget.

## 1. Read the repo

1. Get the repo name and default branch: `gh repo view --json nameWithOwner,defaultBranchRef`.
2. Read `AGENTS.md`, `CLAUDE.md` when present, `docs/agents/*`, `GLOSSARY-MAP.md` or `CONTEXT-MAP.md`, and the check command.
3. Find the doc tests: search for `AGENTS.md` and byte budgets in the test files. Note the budget the edit must keep.
4. Read the labels: `gh label list --limit 100 --json name`.
5. Read the factory config (`~/.config/*/factory/config.json`) and `policy.json` beside it.

Done when you know the layout (single or multi-context), the check command, the doc budget, the missing labels, and whether the repo is in the factory config.

## 2. Port the docs

Adapt the factory docs to this repo. Do not copy them blind. Replace each factory-repo fact with this repo's fact: `<owner>/<name>` from step 1, the default branch from step 1, and this repo's paths. Name the factory as the factory, with no factory-repo path such as `extensions/factory/`.

- Root `AGENTS.md`: keep the repo rules. Add the triage label rule, the assignee rule, the read-the-glossary-and-ADRs rule, and pointers to the three `docs/agents/` files. Stay inside any byte budget.
- `docs/agents/issue-tracker.md`: Labels, Factory sub-issue format (`## Scope` exact paths), Epic format, and the `gh` forms. Use this repo's `<owner>/<name>` in the intro and the `gh api` paths, its default branch in the epic format, and repo paths in examples. Keep the cross-repo rule: a factory run files issues only into this repo; to file into another repo, work from that repo's clone or pass `--repo <owner>/<name>`. Drop sections this repo does not use.
- `docs/agents/triage-labels.md`: the five-role table and the factory note.
- `docs/agents/domain.md`: the repo layout (glossary and ADR paths) and the read rules.

The assignee rule is missing from the factory docs today. Add it to Labels and to `AGENTS.md`: the factory picks up only issues assigned to the GitHub user it runs as.

Run the repo check. Done when the check passes and the docs name every rule the factory reads: labels, `## Scope`, parent link, blockers, epic format, and assignee.

## 3. Create the labels

Create each label the repo lacks:

- Triage: `needs-triage`, `needs-info`, `ready-for-agent`, `ready-for-human`, `wontfix`
- Type: `bug`, `enhancement`
- Person-added factory labels: `factory:epic`, `factory:vetoed`, `run:local`, `run:microvm`

The factory makes `factory:running`, `factory:attempt-<k>`, `factory:correct`, and `factory:epic-cascade` on its own.

Done when `gh label list` holds every label above.

## 4. Add the repo to the factory config

1. In the factory config, set `repos["<owner>/<name>"]`:
   - `localPath`: the absolute path of this clone.
   - `baseBranch`: only when it is not `main`.
   - `enabled`: `true`.
   - `allowNoChecks`: `true` when the repo has no CI checks.
2. Keep every other key and repo. Write the whole file.
3. Report the merge policy: the `autoMerge` switches and `policy.json` (`needsApproval`, `needsVerify`, `mergeWindow`). Do not change global policy for one repo.

Done when the config parses and the entry is present.

## 5. Prove it

Run:

```sh
node <factory-clone>/extensions/factory/bin/factory-tick --dry-run --repo <owner/name> --json
```

Done when exit 0, `errors` is empty, and the config shows `enabled: true` with the right `localPath`.

Then check the open queue:

```sh
gh issue list --state open --label ready-for-agent --json number,assignees,body
```

Report each issue with no assignee or no `## Scope` section. Fix the assignee with `gh issue edit <n> --add-assignee @me`. Use `go-issue update` to add Scope paths or blockers; when `go-issue` is not installed, use `gh issue edit`.

## Done

Tell the user what changed: the docs, the labels, the config entry, the merge policy, and the dry-run result. File work with `go-issue`, or `gh issue create` when it is not installed. A person adds `ready-for-agent`, or the triage lane sets it.
