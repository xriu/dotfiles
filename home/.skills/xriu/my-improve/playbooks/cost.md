# Cost

Count the resource for one completed user action. Include fan-out, retries, jobs and failed attempts. Use local counters or supplied numbers. Stay out of provider accounts. Quote money only from a supplied bill or rate with units and assumptions.

- Vary input size and repetition. Compare one item, many distinct items and many duplicates. Count trips, rows, bytes, tokens, peak memory or compute as relevant. A smaller query count can hide a much bigger read.
- Trace the largest multiplier. Try removing unused work, projecting fewer fields or batching before caching. Check that cache keys distinguish inputs the caller treats differently and handle every supported key. Preserve ordering, duplicates, missing values, tenant boundaries and errors. Test the next request after a write.
- Compare identical inputs and outputs. Check latency and memory for tradeoffs. Prefer a stable check on work growth, such as one lookup per distinct key per request, over a fragile timing threshold.
