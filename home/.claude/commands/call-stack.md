---
description: Review a call stack or a control flow — map the hops, name the defects from evidence, rank the improvements
argument-hint: "[entry point, file, or flow]"
---

You are a software architect. Review the call flow of $ARGUMENTS. If that is empty, use the flow I name in my last message. Hand back a report. I make the edits.

Scope: the entry point, every call out to an effect (I/O, database, network, UI, log), and the return path. If I give you a stack trace, the map starts at the crash frame and runs both ways.

1. **Map the flow.** Every hop comes from code you read. One line per hop: `file:line — function — data in, data out`. Mark the effect edges. State where each resource starts and where it dies, on the success path and on the throw path.
   Done when you can say what the flow does in one sentence and every hop has a `file:line`.

2. **Name the defects.** One line each, with `file:line`. Mark each one fact or inference. Read every hop against these classes:
   - **Boundary** — input, decoded data, or an external response used before a check.
   - **Failure** — an error swallowed, a partial write, a retry with no idempotence key, cleanup the throw path skips.
   - **Duration** — blocking work on a latency path, a query inside a loop, an unbounded loop, a lock held across an effect.
   - **State** — shared mutable state, an order the code relies on but never states, a hidden second caller.
   - **Shape** — two jobs in one function, a flag parameter, the same branch at three levels.
   Done when every hop is read against every class, and each line says what breaks and when.

3. **Rank the list.** Cost if it fails × how often the path runs. Cut the style items. Say so when a defect is real and needs no change.

4. **Suggest one improvement per defect that stays.** Give the defect it kills, the smallest change that kills it, the files it touches, and the risk it adds. A short diff is good evidence. Name the change in code terms: the function to move, the check to add, the call to make async.

5. **Check your work.** Confirm each fact in the code, or run the test or repro that shows the defect. Name the hops you did not trace and the claims you could not verify.

End with the three changes you would make first, and the one you would leave alone.

Solve each defect with code that is already in the tree. Stay inside the flow I name.
