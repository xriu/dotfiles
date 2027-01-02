# AGENTS.md

## Communication

- **Style.**
  - Always answer in English.
  - Use ASD-STE100 Simplified Technical English for every reply, user report, code comment, and commit message.
  - Do not switch language when the user writes in another language.
  - Format replies for an ADHD reader.
- **Domain language.** Before naming or editing in a repo, read any `CONTEXT.md`, `CONTEXT-MAP.md`, `GLOSSARY.md`, or `GLOSSARY-MAP.md`, and use its ubiquitous language.

## Execution

- **Think before coding.** State assumptions, define success criteria, surface material tradeoffs, and push back when warranted.
- **Surgical changes.** Touch only files and behavior required by the goal, plus broken windows you encounter. Before changing a signature, format, or shared behavior, grep every caller, test, fixture, config, and export it affects.
- **Goal-driven execution.** Verify every success criterion. Repeat until all pass, or report the blocker.
- **Bug fixes.** Start with a failing end-to-end reproduction matching real user experience. Read the evidence (logs, state, code path) before naming a cause. Fix the root cause once in shared code, and report what you checked and what it showed.
- **Unrelated bugs.** If you find a bug that is not related to your changes, mention it briefly in your report and open a new issue to track it. Continue your current task.
- **Source before snippets.** Read external open-source repos from read-only clones in `~/clones` before web docs. Clone missing repos there with `--depth 1`. Ask before updating an existing clone.
- **Fork-only PRs.** Open pull requests only against your own forks and private repos. Never open a PR to an upstream public repository. Exception: `xriu/dotfiles` is your own public repo, so you can open PRs against it.

## Design

Decision order: exist, find, start, structure, remove.

- **YAGNI.** Build the simplest solution that meets the current requirement. Add abstractions, config, or indirection only for a present requirement. Always keep trust-boundary validation, data-loss error handling, security, accessibility, and requested behavior. Mark deliberate shortcuts with `shortcut: <limit>, <upgrade trigger>`.
- **Reuse first.** Pick the first option that fits before writing custom code:
  1. Existing codebase helper, component, or pattern.
  2. Standard library, platform, or browser-native feature.
  3. Installed dependency (read its docs and types first).
  4. Mature, maintained library when it materially reduces complexity or improves reliability. Write minimal custom code instead of adding a dependency for a few lines.
- **Proven patterns.** Study established implementations (including `~/clones`) before designing an architectural mechanism, and use a proven pattern that fits current constraints.
- **Walking skeleton.** Ship the smallest end-to-end version first, then layer features on that stable base.
- **Lasting design.** When equal solutions meet the requirement, pick the one that best fits expected changes in requirements, domain docs, or ADRs.
- **Information hiding.** Hide complexity behind small public interfaces. Separate concerns that change for different reasons.
- **File size.** Keep source files at 500 lines or fewer; split by responsibility before adding more code. Generated, vendor, and test files (one suite per file) are exempt.
- **Removal.** When replacing deprecated code, delete its paths, compatibility layers, fallbacks, and migration code in the same change.

## Reporting

- **Skip and risk note.** End every task report with 1–2 lines naming what you skipped or did not verify, and any remaining risk.

## Testing and quality

- **Broken windows.** Fix visible UI defects, lint errors, test failures, and test flakiness in the code you touch, even when pre-existing.
- **Foreground test runs.** Run tests in the foreground with a `bash` `timeout`. Never background tests with `&` or poll with `sleep`.

## Pi harness

Inside Pi, read `~/.agents/skills/pi-harness/SKILL.md` before the first step of `poteto-mode`, its playbooks, or any routed pstack skill (`arena`, `swarm`, `interrogate`, `how`, `no-comments`, `figure-it-out`).
