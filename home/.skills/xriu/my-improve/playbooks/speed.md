# Speed

Time one journey from the caller's start to usable output. Include deferred work the caller still waits for. Record input size, environment and cache state.

1. Profile a representative case. Change the size to expose repeated work. Separate startup, I/O, compute and rendering. For builds and CI, use local timings or supplied job summaries. Trace the longest chain of dependent jobs, including queue time. Summed worker minutes measure cost.
2. Test the largest avoidable share first. Remove work, batch it or move it off the critical path. Check ordering, contention, memory, cold starts and stale results after edits. Preserve every required CI check and its ability to fail.
3. Compare identical outputs and inputs. Alternate baseline and candidate when possible. Use at least three samples each, report median and range, and keep cold and warm runs separate. If the difference is within normal variation, report it as inconclusive. A local replay only estimates hosted CI time.
