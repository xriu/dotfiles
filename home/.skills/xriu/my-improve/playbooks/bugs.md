# Bugs

Start with a promise a caller depends on. Look for disagreement between docs, types, tests, consumers and the implementation. For a diff, compare against its actual base and separate pre-existing issues.

- Trace one input to its observable result. Check both sides of a limit, missing versus empty, repeated calls and changes in order. For async work, force the older request to finish last.
- Use an independent answer. Compare a batch to single calls, an encode/decode round trip to its input, or an optimised path to a simple reference. Save the smallest counterexample and any random seed.
- Write the failing regression first. Verify the failure is the wrong result, fix the shared cause, then check the nearest valid case and sibling callers. In audit mode give the input, expected and actual results without editing.
- If sources disagree on intended behaviour, report the choice and affected callers. Don't silently invent a contract. Report sampled cases as samples.
