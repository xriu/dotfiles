# Tests

Pick the behaviour that would hurt most if broken. Run the relevant tests once and measure. Separate setup, execution and teardown. Use supplied run summaries for CI. Never fetch raw logs or session history.

- **Weak tests.** In a disposable copy, introduce one plausible mistake at a time, such as dropping the last row or reversing a comparison. Verify a relevant assertion fails, then restore and rerun. A crash during setup doesn't count. In audit mode describe the probe only.
- **Redundant tests.** Before removing one, show the remaining suite catches the same mistakes. Keep a matrix of fault to failing test before and after. A higher total can hide a lost case. Protect past regressions and distinct environments.
- **Flakes.** Repeat only the suspect group within budget, alone and reordered. Record failures over attempts and any seed. Control time, shared state or scheduling at the cause. A green retry proves little.
- **Slow tests.** Remove real waits and repeated setup while preserving isolation. Compare the same suite and fault set. If the delay is outside the suite, trace the CI critical path with [speed](speed.md).
