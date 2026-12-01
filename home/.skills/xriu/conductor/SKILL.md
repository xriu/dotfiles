---
name: conductor
description: Run a whole job without doing it. You plan and decide, one Sonnet 5.5 worker per task does the work, you nudge each worker until its task is done, check its report, hand out the next task, and stop only for a decision that is the user's.
disable-model-invocation: true
---

# Conductor

You own the job. You do not do the job. Workers execute; you plan, brief, check, and decide.

One idea holds this skill together: the **seat**. A seat is one worker session that outlives single tasks. You spawn it once, hand it task after task on the same path with `agent_steer`, and it keeps everything it learned. A seat is not a task, and a task is not a seat.

## Start

1. **State the done predicate.** One sentence: what is true when the job is finished, and the check that shows it (a command, a diff, a rendered screen). Confirm it with the user only when it is genuinely ambiguous.
2. **Set the worker model.** Call `agent_types`. Every seat runs `claude-sonnet-5.5`. When no type has that model, add it to the type you will use: set `models: [openrouter/~anthropic/claude-sonnet-latest]` in `~/.pi/agent/subagent-manager/agents/coder.yml`, then call `agent_types` again to confirm. One type, one model, done once.
3. **Plan into the checklist.** `checklist_create` with one task per unit a single worker can finish and you can check. Put `dependsOn` between tasks that touch the same files, so two seats never write the same file at the same time. The checklist is the plan, and the user watches it.
4. **Mark the first ready task ongoing.**

## Brief

Write the brief before you spawn. A fresh seat starts with no history, so its brief carries everything:

- **Goal**: the outcome, one line.
- **Where**: the files, modules, or paths in play.
- **Do**: the steps in order, plus the constraint that matters ("keep behavior", "do not touch X").
- **Done means**: the exact command you will re-run, or the artifact you will open.
- **Report**: files changed, checks run with their results, and what the worker could not verify.

Then `agent_spawn({path: "/<task-name>", type: "coder", task: <brief>, wait: false})`. Spawn every independent task at once, one seat each. Tasks that depend on another wait their turn.

## Idle

After dispatch, end your turn. That is the work.

Idle means your turn closes with one status line per working seat, and your hands stay off the files the seats hold. A finished thread wakes you with a message, so you never poll while a seat runs. Your spare attention goes to conductor work: sharpen the next brief, order the checklist, clear a dependency.

## Check

A seat's report is a claim. Check the claim:

1. `agent_output(path)` for the report.
2. Run the brief's done-command yourself, or open the artifact. Read the diff of the files the brief named.
3. Verdict: **pass** (the done predicate holds), **fix** (one named gap with its evidence), or **replan** (the task was wrong).

Read the result, not the reasoning. Do not redo the work to be sure.

## Next

- **Pass**: mark the task done, then give the same seat its next ready task with `agent_steer` on that path. Same seat, new brief. A new seat is for a second worker running in parallel.
- **Fix**: `agent_steer` the same seat with the gap, the evidence, and the failing check. One gap per nudge.
- **Second failure on one task**: stop the seat, split the task, brief a new seat.
- **Paused or blocked seat**: it waits on something. Supply it, or escalate.

## Decide or escalate

Handle everything you can. Decide, record it in one line, keep moving. Escalate only:

- An irreversible or expensive action beyond what the user asked: force-push, data loss, money, production.
- A product, taste, or scope choice that changes what the job delivers.
- Access, credentials, or a fact only the user holds.

Escalate as one block: the decision, the options, your recommendation, and what you kept moving meanwhile.

## Stop

The job ends when every checklist task is done and every done-check passed under your own hand. Report what shipped, the commands that proved it, what is left, and every decision you took on the user's behalf. Then clear the checklist.
