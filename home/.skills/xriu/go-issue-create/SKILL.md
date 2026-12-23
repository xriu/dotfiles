---
name: go-issue-create
description: Create issues
disable-model-invocation: true
---

# Create issues

Create one parent issue and one sub-issue per finding.

1. Create the parent issue with no labels.
   Done when the parent issue exists and has no labels.
2. Create one sub-issue per finding. Finish each sub-issue before you start the next one. Link each sub-issue to the parent issue with `gh issue create --parent <number>`. Do not add labels.
   Done when the parent issue lists every finding as a sub-issue.
3. When all issues exist, add the labels:
   - Add `factory:epic` to the parent issue.
   - If triage is not needed, add `ready-for-agent` to each sub-issue.
   Done when every issue has its labels.
