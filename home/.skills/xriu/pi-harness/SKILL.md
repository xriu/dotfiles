---
name: pi-harness
description: Pi harness rules for poteto-mode, its playbooks, and the routed pstack skills (arena, swarm, interrogate, how, no-comments, figure-it-out). Use before the first step of any poteto-mode or pstack run inside Pi, to map Cursor's Task, model, and pstack-models.md instructions onto pi-subagent, pick the Pi role, and add the kickoff lines and worktrees.
---

# Pi harness

Read this skill for `poteto-mode`, its playbooks, or a routed `pstack` skill (`arena`, `swarm`, `interrogate`, `how`, `no-comments`, `figure-it-out`) inside Pi. It overrides the Cursor-specific `Task`, `model`, and `pstack-models.md` instructions in those skills, and it uses `pi-subagent-manager`.

## Delegation

Mandatory delegation in `poteto-mode` playbooks overrides `pi-subagent` Opportunistic mode. Spawn the mapped role (such as `coder`) even for small or single-file tasks, and ignore the "Pi without an extension" fallback in `SKILL.md`.

The one exception is a fix or conflict resolution whose every line is already named: `/root` edits that directly, because a `coder` spawn for a named diff adds a handoff and no judgement. Keep the fresh `reviewer` and `researcher` spawns.

## Tool mapping

- **`Task`** -> `agent_spawn`. Drop the unsupported params (`model`, `effort`, `readonly`, `environment`).
- **`run_in_background: true`** -> `wait: false`. Spawn all independent siblings first, then call `agent_wait`. End the turn when background work runs long.
- **Fresh subagent** -> independent root path `"/<task-name>"`. A `"/root/<task-name>"` fork copies `/root`'s history, habits, and pending `agent_spawn` call, so the child can wake up believing it is `/root` and wait on itself. Fork only to continue this conversation on purpose.
- **Todolist tool** -> `pi-checklist` (`checklist_create`, `checklist_update`, `checklist_read`).
- **Skill commands** -> invoke `/name` as `/skill:name`.
- **Active transcript** -> `$PI_SESSION_FILE`. Prior sessions of this workspace: `~/.pi/agent/sessions/--<slug>--/*.jsonl`.

## Roles

`agent_spawn` takes no `model` or `thinkingLevel`. Model, thinking level, and tool allowlists come from `~/.pi/agent/subagent-manager/agents/`; `pstack-models.md` has no effect in Pi. Call `agent_types` when unsure of the active models.

| `pstack` role or task                                                                                            | Pi role      | Notes                                                  |
| ---------------------------------------------------------------------------------------------------------------- | ------------ | ------------------------------------------------------ |
| `poteto-agent`, `feature`, `refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `no-comments`, live verification | `coder`      | Add the two kickoff lines below                        |
| Planning, design, sub-coordination                                                                               | `architect`  | Authorize delegation in the brief when needed          |
| `how`, codebase or web exploration                                                                               | `researcher` | State read-only in the brief (`bash` is not a sandbox) |
| Judgment, review, cross-vendor check                                                                             | `reviewer`   | Read-only                                              |
| Bounded `swarm` workers                                                                                          | `tasker`     | Clear, small scope only                                |
| Prose, docs, PR text                                                                                             | `writer`     | No shell access                                        |

## Kickoff lines and worktrees

- **Kickoff lines.** Start every `poteto-mode` subagent `task` with `Read ~/.agents/skills/poteto-mode/worker.md before anything else.` For `poteto-agent` work (`coder`), add line 2: `Read ~/.agents/skills/poteto-mode/SKILL.md in full, including its Principles section, before any work.`
- **Parallel writers.** `agent_spawn` has no worktree flag. Create one `git worktree` per writer first, pass its absolute path in `task`, and keep the main working tree clean until you integrate the result.
- **Panels (`arena`, `interrogate`).** Only `coder` is a full code writer among the six roles, and a role's `models` list is fallback order, not fan-out. Run parallel `coder` worktrees when you want competing approaches, and use `reviewer` for a cross-vendor review or judge against `coder` or a non-Claude parent. State the single-family limit when a task asks for a multi-vendor code panel.

## One verifier per milestone

A spawned `coder` runs `npm run format`, then `typecheck`, `lint`, and `test:<folder>`. `/root` runs `npm run check` once per milestone, and again after a fix changes the tree. The `coder` never runs the repo-wide gate. Neither side repeats a gate or a full test pass that the other already reported on the same tree, whatever the script name. `npm run format` runs before any check, so a format failure costs one edit and not one full run. A repo without npm scripts uses its equivalent commands.
