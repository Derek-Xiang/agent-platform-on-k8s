# 0008. One flag selects the environment; the AWS profile is production-shaped

- **Status:** Proposed.
- **Date:** 2026-12-02
- **Module:** 0, used by every module
- **Door:** one-way. Every module's configuration is built around it.

## Context

The result to present is a production-ready platform on AWS. Development and learning must cost almost nothing, so they happen on a laptop. The project is self-funded. Most Kubernetes work needs no cloud at all; only work that depends on real AWS resources, or on Kubernetes components that need them (EKS Pod Identity, a CSI driver for S3), needs a deployment. Two environments built separately drift apart, and the cloud one gets tested only when it is too late to fix cheaply.

The expiry of a session relies on a scheduled GitHub Actions workflow. Scheduled workflows are not guaranteed to run on time and can be disabled on an inactive repository, so whether expiry also needs a backstop inside AWS is still open.

## Decision drivers

1. **Cost.** Near zero day to day; bounded and predictable in the cloud.
2. **Parity.** What passes locally should pass on AWS.
3. **Production readiness** of the AWS version, shown with evidence.
4. **Simplicity.** One way to bring the platform up anywhere.

## Options considered

### A. Separate local and cloud setups

Fast to start. They drift, and the cloud one is exercised rarely.

### B. A cheap cloud shape: public subnets, no NAT gateway, no load balancer

Real AWS throughout, but not production-ready, and paid by the hour while learning. This was the earlier cost plan.

### C. One flag selecting a configuration profile, with the AWS profile production-shaped and run only in sessions

The same images and charts everywhere, with every difference listed and justified. The AWS profile is checked on every pull request by rendering, planning, policy checks and a cost estimate, without running. It runs for hours at a time and expires.

### D. Long-lived development and production environments

How a bank runs it. Far beyond this budget.

### E. C, with the AWS profile split into layers

As C, but a session does not have to switch everything on:

- **Bootstrap** stays: the Terraform state bucket, the CI roles and budget alerts. Nothing in it bills by the hour.
- **Session** holds the network and the cluster, and always has an expiry.
- **Components** that bill by the hour, such as the database and the load balancer, are switched on only when the work needs them. Module 13 switches on all of them.

CI still renders, plans and prices the profile with every component on. The cost: more switches, and the full combination is applied less often.

- **Evidence:** pending. The cost estimate will price each layer once the Terraform exists.

### F. One small EC2 Spot instance running k3s as the cloud test bed

Real AWS networking and instance roles for little money. No EKS Pod Identity, and a third environment that drifts from both others.

### G. Emulate AWS APIs on the laptop

No cloud cost. Cannot prove how IAM or Pod Identity behave, which is what the cloud sessions are for.

### H. A managed agent platform only, such as Amazon Bedrock AgentCore

The managed-service option. Billed by consumption, so it costs little when idle. It removes the Kubernetes platform that this project exists to build; module 9 uses it as a comparison track instead.

## Decision

C. It is the only option that gives a production-shaped result while day-to-day cost stays near zero.

## Consequences

- **Better:** the AWS profile is checked continuously, and cost is controlled by time instead of by removing production features.
- **Worse:** two sets of values to maintain. Pod Identity, the load balancer and RDS are exercised only in sessions. A forgotten environment costs more in a day than several planned sessions, so the expiry has to work.
- **At bank scale:** environments are long-lived accounts in a landing zone, and changes are promoted from development to production through one pipeline. The flag plays the part of the environment name.

## Revisit when

- A session costs more than its estimate in [cost.md](../cost.md).
- A difference between the profiles causes a bug that shows only on AWS. Add it to [environments.md](../environments.md), or remove the difference.
