# Context

Find the mistake a rule is meant to prevent. A shorter file alone proves nothing.

1. Map the agent-facing files in scope, including nested instructions, skills, editor rules and specs. Record path, bytes, where each loads and which files a typical task actually needs. Separate injected text from files the agent can choose to open.
2. Classify each claim. For a duplicate, point to the enforced source of truth. For a mechanical rule, prefer an existing type, API, lint or test. Keep judgement, rationale, discovery hints and constraints that must apply before any command runs. Preserve human documentation, permissions and safety rules.
3. Try one realistic violation per rule. For example, swap two export columns. Watch the normal check reject the bad output for the right reason and accept the good one. Only then trim the redundant instruction. Use a disposable copy for faults. If the check isn't normally run, fix that gap or keep the reminder.
4. Report the rule, its replacement, the failing example, and remaining guidance. Distinguish bytes saved on every request from optional reading. Never infer better agent performance from bytes.

## When asked to compare instruction sets

Agree on the run budget first. Without permission or isolation, deliver the trial design and mark it unrun. In audit mode stop at the design.

- Pick one or two real tasks and hidden checks that fail on known bad solutions. Set the scoring scale and decision rule before testing. For example, on ten points require two extra median points to keep longer optional advice, with no critical failures.
- Compare full, domain-only and minimal instructions in neutral clean copies. Keep mandatory rules, code, checks, model, tools, prompt and limits identical. Vary only the text under study. Run three fresh isolated attempts per condition per task in shuffled order.
- Record injected and opened files within the trial. Exclude leaked answers or inherited instructions. Blind the diffs and artifacts before scoring with probes and, if available, a separate judge. Check unexpected failures by hand.
- Show individual scores, medians, exclusions, unread files and recurring mistakes. A saturated or contaminated trial is inconclusive. Apply the rule only to guidance the tasks exercised. Turn repeated misses into checks and verify the final installed version.
