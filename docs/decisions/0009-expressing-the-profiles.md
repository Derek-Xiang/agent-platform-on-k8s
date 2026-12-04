# 0009. How the two profiles are expressed

- **Status:** Open
- **Date:** 2026-12-04
- **Module:** 0, used by every module
- **Door:** two-way (cheap to reverse while there are few components)

## Context

[ADR 0008](0008-one-flag-for-environments.md) and [environments.md](../environments.md) say that one flag selects the environment, both profiles deploy the same artifacts, and every difference is listed configuration. This record settles how that is written down: how Kubernetes configuration differs between the profiles, and how Terraform splits the AWS profile into its layers (bootstrap, session, components).

Two constraints shape the second part. A session must be destroyable by a scheduled job without touching bootstrap. And resources that Kubernetes controllers create, such as load balancers and volumes, are not in Terraform state, so they have to be removed before the cluster is destroyed.

## Decision drivers

1. **Parity.** The differences between the profiles can be read in one place and compared.
2. **Operability.** Either profile renders offline in CI with one command; a session comes down reliably.
3. **Cost.** Each layer can be applied and destroyed on its own.
4. **Maturity and enterprise fit.** A common practice that a reviewer already knows.
5. **Simplicity.** As few tools to pin and learn as possible.

## Part 1: Kubernetes configuration

### A. Helm, with one values file per profile

Each component is a chart with `values.yaml`, `values-local.yaml` and `values-aws.yaml`. Most third-party components ship as charts, and `helm template` renders either profile offline. Values files grow, and conditionals in templates can turn into hidden code paths.

- **Evidence:** pending.

### B. Kustomize, with a base and one overlay per profile

Overlays are plain YAML patches with no templating. Third-party charts have to be inflated through Kustomize, which needs an extra build option both in CI and in Argo CD.

- **Evidence:** pending.

### C. Argo CD ApplicationSet generating one Application per profile

One template describes what goes to which cluster. It sits on top of Helm or Kustomize rather than replacing them, and arrives only with Argo CD (module 7), so CI would still render with A or B. It pays off with many clusters.

- **Evidence:** pending.

Suggested spike, two hours at most: give one small component both a Helm and a Kustomize form, add one third-party chart to each, render both profiles, and count files, lines and commands.

## Part 2: Terraform layers

Bootstrap is its own root module in every option, because it creates the state bucket.

### 1. One session root module, with a switch per component

One state for the whole session and one `destroy`. A change to a component plans against the whole session.

- **Evidence:** pending.

### 2. One root module per layer and component

Smaller plans and separate state. Outputs have to be passed between modules, and apply and destroy order become the Makefile's job.

- **Evidence:** pending.

### 3. Separate root modules ordered by a wrapper such as Terragrunt

The wrapper handles order and shared settings. One more tool to pin and learn.

- **Evidence:** pending.

Suggested spike: plan option 1 and option 2 with a component off and on, with no apply; count the commands for up and down, and write out the destroy order, including what Kubernetes creates.

## Decision

_To be written by the owner._

## Consequences

_To be written by the owner._

- **Better:**
- **Worse:**
- **At bank scale:**

## Revisit when

_To be written by the owner._
