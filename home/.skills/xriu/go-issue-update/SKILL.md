---
name: go-issue-update
description: Update issues
disable-model-invocation: true
---

# Update issues

Apply every recommendation from the current conversation to the parent issue and its sub-issues.

1. Update the body of each parent issue and sub-issue to match the recommendations.
   Done when every recommendation is in an issue body.
2. Create a sub-issue for each new finding, one at a time, as in `go-issue-create` step 2.
   Done when every new finding has a sub-issue.
3. Apply labels as in `go-issue-labels`.
   Done when every changed issue has its labels.
