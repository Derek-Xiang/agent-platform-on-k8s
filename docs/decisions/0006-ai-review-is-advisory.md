# 0006. AI review comments; checks and a person decide

- **Status:** Proposed.
- **Date:** 2026-12-02
- **Module:** 0
- **Door:** two-way

## Context

An AI reviewer comments on every pull request. The reviewer is itself an agent, and its input is untrusted: a diff, a code comment or a commit message can carry instructions. Each run also costs money.

## Decision drivers

1. **Catch mistakes early.**
2. **Never the only control.**
3. **Least privilege,** so a hijacked reviewer can do little.
4. **Cost per pull request.**
5. **Enterprise fit.** A bank would require an approved model endpoint and a person's approval.

## Options considered

### A. No AI review

Deterministic checks only. Cheapest, and misses design and logic problems a reader would catch.

### B. AI review as a required check that can block a merge

Its judgement varies between runs and can be steered by what it reads. A model would become the gate.

### C. AI review as an advisory comment

Deterministic checks and a person's approval remain the gates.

## Decision

C, within these limits:

- Lint, unit tests, Terraform validation, an IaC scan, Helm template validation and a secret scan run first. The reviewer runs only when they pass.
- Its GitHub token can comment. It cannot approve, push or merge.
- It runs on pull requests from branches in this repository, never on fork code through `pull_request_target` (see GitHub Security Lab on [pwn requests](https://securitylab.github.com/resources/github-actions-preventing-pwn-requests/)). The action itself runs only for users with write access ([security notes](https://github.com/anthropics/claude-code-action/blob/HEAD/docs/security.md)).
- It reaches Bedrock through [GitHub OIDC](https://docs.github.com/en/actions/how-tos/secure-your-work/security-harden-deployments/oidc-in-aws), with a role that can invoke one model for a 15-minute session. No API key is stored.
- Shell is disallowed outright with `--disallowedTools`. By default the action lets a safety review decide each shell command, which is not enough for a reader of untrusted input. It also runs with a cap on turns.
- Besides the code, it checks one project rule: a change to a component covered by a decision record links or updates that record.
- It does not judge whether a prompt change is better. The evaluation gate does (ADR 0005).

## Consequences

- **Better:** a second reader on every change, and practice running an agent with least privilege in CI.
- **Worse:** noisy comments, a cost on every run, and it can be wrong with confidence.
- **At bank scale:** the model endpoint is one the bank has approved, code may not leave its network, a second person approves every merge, and review output is kept for audit.

## Revisit when

- I ignore most of its comments: narrow its instructions or turn it off.
- It keeps catching one kind of defect: turn that kind into a deterministic check.
