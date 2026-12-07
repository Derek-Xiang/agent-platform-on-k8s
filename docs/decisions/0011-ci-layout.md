# 0011. How the CI workflows are laid out

- **Status:** Open
- **Date:** 2026-12-04
- **Module:** 0
- **Door:** two-way

## Context

One `ci.yml` held every job. Python, Terraform, Kubernetes and security checks were mixed, and the file grows with every module. A ruleset, not yet applied, will require checks by name.

GitHub treats two kinds of skipping differently ([troubleshooting required status checks](https://docs.github.com/en/pull-requests/how-tos/merge-and-close-pull-requests/troubleshooting-required-status-checks)): a workflow skipped by a path filter leaves its required checks pending and blocks the merge, while a job skipped by a condition reports success.

## Decision drivers

1. **Fit.** A failing check blocks the merge, and no pull request gets stuck.
2. **Operability.** One domain can be read and changed on its own, and stages can still be ordered across domains.
3. **Security.** The stage that needs AWS access can be given its own permissions.
4. **Cost.** Runner time, which is free on standard runners for a public repository.

## Options considered

### A. One workflow file

The simplest. It keeps growing, and every domain is edited in the same file.

### B. One independent workflow per domain, with path filters

Only the relevant checks run. A required check in a filtered-out workflow stays pending, and `needs` cannot cross workflows.

### C. One entry workflow that calls a reusable workflow per domain, ending in a gate job

Each domain has its own file, ordering stays in the entry file, and the ruleset requires one stable check. One more layer to follow, check names read `domain / job`, and the gate must list every job, which a unit test checks.

- **Evidence:** pending: the first pipeline run with this layout.

The pipeline currently runs option C; this record stays open until the owner decides.

## Decision

_To be written by the owner._

## Consequences

_To be written by the owner._

- **Better:**
- **Worse:**
- **At bank scale:**

## Revisit when

_To be written by the owner._
