---
name: go-issue-labels
description: Update issue labels
disable-model-invocation: true
---

# Update issue labels

- If the issue is a parent issue, add the `factory:epic` label.
- If triage is not needed, add the `ready-for-agent` label to each sub-issue and each standalone issue.
- Remove the `needs-triage` label from each issue that has `ready-for-agent`.
