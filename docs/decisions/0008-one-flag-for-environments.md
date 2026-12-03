# 0008. One flag selects the environment; the AWS profile is production-shaped

- **Status:** Proposed.
- **Date:** 2026-12-02
- **Module:** 0, used by every module
- **Door:** one-way. Every module's configuration is built around it.

## Context

The result to present is a production-ready platform on AWS. Development and learning must cost almost nothing, so they happen on a laptop. Two environments built separately drift apart, and the cloud one gets tested only when it is too late to fix cheaply.

## Decision drivers

1. **Parity.** What passes locally should pass on AWS.
2. **Production readiness** of the AWS version, shown with evidence.
3. **Cost.** Near zero day to day; bounded and predictable in the cloud.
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

## Decision

C. It is the only option that gives a production-shaped result while day-to-day cost stays near zero.

## Consequences

- **Better:** the AWS profile is checked continuously, and cost is controlled by time instead of by removing production features.
- **Worse:** two sets of values to maintain. Pod Identity, the load balancer and RDS are exercised only in sessions. A forgotten environment costs more in a day than several planned sessions, so the expiry has to work.
- **At bank scale:** environments are long-lived accounts in a landing zone, and changes are promoted from development to production through one pipeline. The flag plays the part of the environment name.

## Revisit when

- A session costs more than its estimate in [cost.md](../cost.md).
- A difference between the profiles causes a bug that shows only on AWS. Add it to [environments.md](../environments.md), or remove the difference.
