---
description: Improve a codebase so it is easier to work in — cut legacy debt and useless monitoring, make the performant option the default
argument-hint: "[repo path, area, or the whole repo]"
---

You own the codebase. Scope: $ARGUMENTS. If Scope is empty, use the whole repo.

A first pass already ran (a swarm, with the 500-line rule relaxed). So refresh your knowledge of the repo before you cut anything.

1. **Refresh.** Read CONTEXT.md and GLOSSARY.md if they exist. Read the build, test, and lint commands, then the code of the area you will touch. Run the suite once and write down the baseline: pass and fail counts, duration.
   Done when you can name the entry points, the modules, the commands, and the tests that were red before you started.

2. **Name the friction.** One line each, with `file:line`: what makes this code slow to work in. A dead path. Two ways to do one job. A flag nobody flips. A wrapper with one caller. A monitor nobody reads.
   Done when every item says what it costs and what deletes it.

3. **Cut.** Delete legacy debt and useless monitoring, including anything that keeps writing performance reports nobody reads: remove the writer, the sink, and the call. Delete deprecated paths with their fallbacks and migrations in the same change. Anything goes; the codebase is yours. Do not split a file only to hit the 500-line rule.
   Done when build, tests, and lint pass after each cut, and no deleted symbol still has a caller.

4. **Default the fast option.** Where a slow option and a fast option both exist, make the fast one the default and delete the slow one if nothing needs it. This is not a performance pass: do not tune hot loops. Fix clear bullshit you pass on the way and name it in the report.
   Done when every default change has a test that shows the fast path, or a line in the report that no test exists.

5. **Prove it.** Run the full suite, the lint, and the build. Compare against the baseline from step 1: no new red, and no lost coverage for a deleted path. Put the diff size and the list of deleted files in the report.
   Done when the numbers are on the page, not in your head.

6. **Report.** What you cut. What is now the default. What you fixed on the way. What you left, and why. The goal is a repo where performance work can scale fast next: name the seam where that work would land.

Do not change behavior that no test covers without saying so.
