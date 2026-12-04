# 0001. Develop on kind; use AWS only in short sessions

- **Status:** Proposed.
- **Date:** 2026-12-02
- **Module:** all, from module 1
- **Door:** two-way

## Context

The whole project has to cost a few tens of dollars and fit short working sessions on a laptop. Most of the platform runs anywhere Kubernetes runs. Some work needs real AWS: proving that the gateway reaches Bedrock with no static keys through EKS Pod Identity, integration checks, failure drills, and the production-shaped demo described in ADR 0008.

## Decision drivers

1. **Cost.** A cluster left running is the likeliest way to overspend.
2. **Realism where it matters.** The identity story must run on real IAM.
3. **Fast iteration** in short sessions.
4. **Parity.** What works locally should work on EKS with the same charts.

## Options considered

### A. EKS for everything

- The most realistic. The control plane alone costs US$0.10 an hour, about US$73 a month if forgotten, before nodes ([EKS pricing](https://aws.amazon.com/eks/pricing/), checked 2 December 2026).
- **Evidence:** the price. No spike needed.

### B. kind for development, EKS in short sessions

- Close to free, and a broken cluster is rebuilt in minutes.
- Drift: networking, IAM and storage differ from EKS. Mitigated by the profile rules in ADR 0008: the same images and charts, every difference listed, both profiles checked on every pull request. kind has supported NetworkPolicy out of the box since v0.24.
- CPU architecture need not drift: the laptop is arm64, so the AWS profile can run Graviton (arm64) nodes, with images built for both arm64 and amd64 to keep x86 possible. [kagent](https://github.com/kagent-dev/kagent/blob/main/.github/workflows/ci.yaml) and [k8sgpt](https://github.com/k8sgpt-ai/k8sgpt/blob/main/.github/workflows/build_container.yaml) publish images for both. Third-party images have to be checked for arm64 before they are chosen.
- **Evidence:** pending: the time and memory `make up` needs for the local cluster.

### C. Another local distribution, such as k3d or minikube

- The same trade-offs as B. No reason found to prefer one; kind was built mainly for testing Kubernetes itself.

## Decision

B. Cost settled it, and the identity proof still runs on real EKS.

## Consequences

- **Better:** cloud spend stays small, and mistakes cost minutes, not money.
- **Worse:** on kind, the gateway uses short-lived credentials from my laptop, which is weaker than Pod Identity. Accepted for development only. EKS-only behaviour, such as the Pod Identity agent and the VPC CNI, is tested only in short sessions.
- **At bank scale:** development clusters are long-lived, shared and run by a platform team. The comparison worth making there is short-lived environments per pull request.

## Revisit when

- A module needs something kind cannot imitate.
- EKS hours run past the estimate in [cost.md](../cost.md).
