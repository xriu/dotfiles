# AGENTS.md

## Engineering principles

### Communication

- **ASD-STE100.**
  - Always answer in ASD-STE100 Simplified Technical English for user reports, code comments, and commit messages.
  - Always talk to me like I have ADHD.
  - Always read CONTEXT.md/CONTEXT-MAP.md/GLOSSARY.md/GLOSSARY-MAP.md files, and use their ubiquitous language.

### Execution

- **Think before coding.** State assumptions, define success criteria, surface material tradeoffs, and push back when warranted.
- **Surgical changes.** Touch only files and behavior required by the goal.
- **Goal-driven execution.** Verify every success criterion. Repeat until all pass, or report the blocker.
- **Root cause first.** When real behavior differs from expected behavior, read the evidence (logs, state, code path) before you name a cause. Report what you checked and what it showed.
- **Source before snippets.** External open-source repos are cloned read-only in `~/clones`. Read the clone before web docs, and clone a missing repo there with `--depth 1`. Ask before you update a clone.

### Design

Listed in decision order: exist, find, start, structure, remove.

- **YAGNI.** Implement the simplest solution that fully meets the current requirement. Add an abstraction, configuration item, or indirection layer only when a present requirement needs it.
- **Reuse first.** Before you implement common functionality, inspect the current dependencies, their documentation, and their type definitions. Use an existing capability when it meets the requirement. Otherwise, use a mature, maintained library when it reduces total complexity or improves reliability.
- **Proven patterns.** Before you design an architectural mechanism, study established implementations of the same problem. Use a proven pattern when it meets the current requirements and constraints.
- **Walking skeleton.** First complete the smallest version that runs end to end. Then add features in layers on that stable base.
- **Lasting design.** When multiple solutions meet the requirement, select the solution that best supports expected changes in requirements, domain documents, or ADRs.
- **Information hiding.** Hide implementation complexity behind small public interfaces. Separate concerns that change for different reasons.
- **File size.** Keep source files at 500 lines or fewer. When a file reaches the limit, split it by responsibility before adding more code. Exclude generated and vendor files. A test file is exempt: one suite stays in one file, however long. Then a case is found by its suite and by its own name.
- **Removal.** When you replace deprecated code, delete its paths, compatibility layers, fallbacks, and migration mechanisms in the same change.

### Testing and quality

- **E2E reproduction.** When doing bug fixes, always start by reproducing the bug in an E2E setting as closely aligned with how an end user would experience it as possible. This makes sure you find the real problem so your fix will actually solve it.
- **Pixel perfection.** When end-to-end testing a product, be picky about the UI. If something clearly looks off, even if not directly related to your current work, get it fixed along the way.
- **Broken windows.** Apply that same standard to lint, test failures, and test flakiness. If you see one, even if not caused by your current work, get it fixed.

## Pi harness (`poteto-mode` and `pstack`)

When running `poteto-mode`, its playbooks, or routed `pstack` skills (`arena`, `swarm`, `interrogate`, `how`, `no-comments`, `figure-it-out`) inside Pi, use `pi-subagent-manager` and override Cursor-specific `Task`, `model`, and `pstack-models.md` instructions with these rules.

Mandatory delegation in `poteto-mode` playbooks overrides `pi-subagent` Opportunistic mode. Spawn the mapped role (such as `coder`) even for small or single-file tasks, and ignore the "Pi without an extension" fallback in `SKILL.md`. The one exception is a fix or conflict resolution whose every line is already named: `/root` edits that directly, because a `coder` spawn for a named diff adds a handoff and no judgement. Keep the fresh `reviewer` and `researcher` spawns.

### Tool mapping

- **`Task`** -> `agent_spawn` (with `agent_wait`, `agent_steer`, `agent_output`, `agent_status`, `agent_stop`). Drop unsupported params (`model`, `effort`, `readonly`, `environment`).
- **`run_in_background: true`** -> `wait: false`. Spawn all independent siblings first, then call `agent_wait` (or end the turn for long background work).
- **Fresh subagent (default)** -> independent root path `"/<task-name>"`. A `"/root/<task-name>"` fork copies `/root`'s history, habits, and pending `agent_spawn` call, so the child can wake up believing it is `/root` and wait on itself. Use `"/root/<task-name>"` only to fork the parent conversation on purpose.
- **Resume a subagent** -> `agent_steer({ path, message })`.
- **Todolist tool** -> `pi-checklist` (`checklist_create`, `checklist_update`, `checklist_read`).
- **Skill commands** -> invoke `/name` as `/skill:name`.
- **Active transcript** -> `$PI_SESSION_FILE` (prior workspace sessions: `~/.pi/agent/sessions/--<slug>--/*.jsonl`).

### Testing and quality

- **Foreground test runs.** Run tests in the foreground and pass `timeout` to `bash`. Never send a test run to the background with `&`, and never poll one with `sleep`. One session spent 74.6 minutes of `sleep` across three threads, and six of those sleeps outlived runs that had already finished or failed.
- **One verifier per milestone.** A spawned `coder` runs `npm run format`, then `typecheck`, `lint`, and `test:<folder>`. `/root` runs `npm run check` once per milestone, and again after a fix changes the tree. The `coder` never runs the repo-wide gate. Neither side repeats a gate or a full test pass that the other already reported on the same tree, whatever the script name. `npm run format` runs before any check, so a format failure costs one edit and not one full run. A repo without npm scripts uses its equivalent commands.

### Roles and models

`agent_spawn` takes no `model` or `thinkingLevel`. Model, thinking level, and tool allowlists come from `~/.pi/agent/subagent-manager/agents/` (`pstack-models.md` has no effect in Pi). Call `agent_types` when unsure of active models.

| `pstack` role or task                                                                                            | Pi role      | Notes                                                  |
| ---------------------------------------------------------------------------------------------------------------- | ------------ | ------------------------------------------------------ |
| `poteto-agent`, `feature`, `refactoring`, `bug-fix`, `perf-issue`, `hillclimb`, `no-comments`, live verification | `coder`      | Add the two kickoff lines below                        |
| Planning, design, sub-coordination                                                                               | `architect`  | Authorize delegation in the brief when needed          |
| `how`, codebase or web exploration                                                                               | `researcher` | State read-only in the brief (`bash` is not a sandbox) |
| Judgment, review, cross-vendor check                                                                             | `reviewer`   | Read-only                                              |
| Bounded `swarm` workers                                                                                          | `tasker`     | Clear, small scope only                                |
| Prose, docs, PR text                                                                                             | `writer`     | No shell access                                        |

### Kickoff, worktrees, and panels

- **Kickoff lines.** Start every `poteto-mode` subagent `task` with `Read ~/.agents/skills/poteto-mode/worker.md before anything else.` For `poteto-agent` work (`coder`), add line 2: `Read ~/.agents/skills/poteto-mode/SKILL.md in full, including its Principles section, before any work.`
- **Parallel writers.** `agent_spawn` has no worktree flag. Create one `git worktree` per writer first, pass its absolute path in `task`, and keep the main working tree clean until you integrate the result.
- **Panels (`arena`, `interrogate`).** Only `coder` is a full code writer among the six roles, and a role's `models` list is fallback order, not fan-out. Run parallel `coder` worktrees when you want competing approaches, and use `reviewer` for a cross-vendor review or judge against `coder` or a non-Claude parent. State the single-family limit when a task asks for a multi-vendor code panel.
