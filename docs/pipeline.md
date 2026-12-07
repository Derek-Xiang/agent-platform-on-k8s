# Delivery pipeline

> **Draft** by Claude, 4 December 2026, for the owner to review and rewrite. Module 0 reserves the list of required checks and their reasons for the owner.

## How a change reaches `main`

Branch, pull request, checks, then the owner merges. Nothing enforces this yet: the [ruleset](#ruleset-not-applied-yet) is not applied, so a failing check does not block a merge, and `main` accepts direct pushes.

## Layout

`ci.yml` is the only workflow that listens to pull requests. It calls one reusable workflow per domain and ends in the gate `ci-ok` ([ADR 0011](decisions/0011-ci-layout.md)).

```mermaid
flowchart LR
    P[python.yml] --> G[ci-ok]
    T[terraform.yml] --> G
    K[kubernetes.yml] --> G
    S[security.yml] --> G
    P --> A[aws-plan.yml]
    T --> A
    K --> A
    S --> A
    A --> G
```

## Checks

| Check | State | Runs | What it stops | Why it is behind the gate |
| --- | --- | --- | --- | --- |
| `python / lint` | Real | `make lint` (ruff) | Unformatted code and likely bugs | Fast and deterministic; keeps diffs readable |
| `python / unit-tests` | Real | `make unit` (pytest) | Broken behaviour; today, an AWS session that could start without an expiry | The only check of behaviour |
| `security / secret-scan` | Real | Gitleaks over the whole history | A credential merged into a public repository | See the limits below |
| `terraform / static` | Placeholder | Format, validate, IaC scan | Broken or insecure infrastructure code | Becomes real with the first `.tf` file |
| `kubernetes / helm-render (local)`, `(aws)` | Placeholder | `helm template` for each profile | A change that renders in one profile only | Becomes real with the first chart ([ADR 0008](decisions/0008-one-flag-for-environments.md)) |
| `aws-plan / plan` | Placeholder | `terraform plan`, policy check, cost estimate | A change that cannot be applied or breaks policy | Becomes real after bootstrap and OIDC. Plan and policy block; the cost estimate informs |
| AI review | Not built | | | Stays outside the gate ([ADR 0006](decisions/0006-ai-review-is-advisory.md)) |

Rules:

- Only `ci-ok` is required. It fails unless every job it needs succeeded, and a unit test checks that it needs them all.
- A placeholder passes without checking anything, so a green `ci-ok` proves only what the real checks cover.
- No path filters yet. A workflow skipped by a path filter leaves its required checks pending, while a job skipped by `if:` counts as passed. When skipping becomes worth it, skip per job with `if:` and teach `ci-ok` to accept those skips.

## Running the checks locally

```bash
make check     # lint and unit tests, the same targets CI runs
make secrets   # scans the git history; needs gitleaks on the PATH
```

## Limits

- A secret pushed to any branch of a public repository is already exposed. A red check stops the merge, not the leak: revoke the credential. Scan before pushing, and keep GitHub's push protection on.
- Gitleaks missed a weak password in testing ([ADR 0010](decisions/0010-secret-scanner.md)).
- A pull request can change anything under `.github/workflows` or the `Makefile`, and so weaken the check that judges it. The control today is reading the diff. A bank would define required workflows outside the repository.
- Pull requests from forks get no AWS credentials. How `aws-plan` treats them has to be settled before it becomes real.

## Ruleset (not applied yet)

Set in the repository on GitHub. The menu names have not been checked against the live pages.

1. **Settings → Rules → Rulesets → New ruleset → New branch ruleset.**
2. Name it `protect-main`, set enforcement to **Active**, and target the **default branch**.
3. Leave the **bypass list** empty. With the admin role on it, the owner can skip every rule.
4. Turn on these rules:
   - **Restrict deletions** and **Block force pushes**.
   - **Require a pull request before merging**, with **0** required approvals. An author cannot approve their own pull request, so a higher number locks a one-person repository.
   - **Require status checks to pass:** add `ci-ok`, and require branches to be up to date before merging.
5. Under **Settings → Actions → General → Workflow permissions**, keep the token read-only and leave **Allow GitHub Actions to create and approve pull requests** off.

## Proving it works

After the ruleset is applied:

1. On a new branch, add an unused import to a test file and open a pull request. `python / lint` fails, so `ci-ok` fails and the merge is blocked.
2. Commit on `main` locally and push it. The push is rejected.
3. Plant a fake secret in a pull request. GitHub's push protection may reject the push before the pipeline sees it; record which layer stopped it.
