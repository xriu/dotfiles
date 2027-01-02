# Test value

## Before you write or change a test

1. Name the observable behavior or independent contract the test protects.
2. Name a realistic regression and the assertion that would fail for it.
3. Find the test that currently owns that contract. Extend it rather than repeat it. Add coverage at another boundary only for a distinct risk, such as lost transport data or incorrect lifecycle order.
4. Use a public boundary. If the test needs an export, flag, wrapper, or injection hook with no production caller, move the test to the boundary that owns the behavior.

If an answer is missing, do not add the test yet. A regression test must fail on the pre-fix code for the expected reason and pass after the fix.

## Find low-value tests

Read the complete test, production owner, its callers, and overlapping coverage. Check scoped repo rules, relevant history, and CI. If a test claims to prove a dependency contract, check the dependency source or types.

- **The past.** The test only checks that deleted code stays gone, such as a file's old path. Keep the check if that absence is itself a supported contract.
- **Nothing.** The test checks what the framework or type system already guarantees, has no assertion, or compares a test double with itself. A fixture must not supply the result, event order, or persistence outcome the owner should produce. Check that a denial or other negative control fails at the guard it names.
- **The implementation.** The test reads private state, demands incidental internal call order, matches source text, or derives the expected value from the logic under test. Names and fixtures must match what the input exercises. Assert at the boundary instead.
- **A duplicate.** Another test already proves the same contract and failure mode. Use the proof in [Push down](SKILL.md#push-down) before removing the copy.

## What to retain

Keep independent checks for public APIs, protocols, configuration, stored data, migrations, security, platform behavior, defaults, release packaging, and other supported contracts. Keep ordering checks when callers can observe the order. A source check can stay if it protects a user-facing key, byte, or path and survives renaming internal identifiers. A static or slow test is not a reason to delete it. Reproduce a baseline failure in a valuable test and report it as a possible product bug, not a removal candidate.

## Before removing a test

Record its name and path, the failure it detects, and any non-test callers of the seam. Record either the remaining proof or why no contract needs proof. Include the reason the seam exists, any production or support code the removal makes unused, the risk, and the focused verification command.

Move or rewrite tests that still cover distinct behavior. Remove a test-only seam only after checking all callers. Work in one owner at a time. Run the focused checks for that owner and the repo gates. Report what was removed, what still proves the behavior, and what was not verified.
