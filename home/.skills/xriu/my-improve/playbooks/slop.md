# Slop

Find a change that currently needs several edits, a pass-through layer or an unreachable path. Show which decision, branch or dependency disappears. Count net production lines separately from tests and generated files. Never optimise the line count itself.

- Follow references through package exports, scripts, plugins, string lookups, templates and configuration. Check history for compatibility fixes. An empty search doesn't establish that a public entry point is unused.
- Compare the callers' contracts before sharing logic. Two similar functions can differ on defaults, error handling, ordering or future changes. Keep validation at trust boundaries.
- Capture behaviour at the public boundary, simplify one group and replay the same examples. Include a case that exercises the odd-looking code. Report what looked dead but had a caller. Keep unrelated bug fixes separate.
