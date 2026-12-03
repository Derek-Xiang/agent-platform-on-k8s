# 0002. Build the control plane on Kubernetes, then run the same agent on a managed platform

- **Status:** Proposed.
- **Date:** 2026-12-02
- **Module:** 3 and 9
- **Door:** two-way in this project. At a bank, choosing the platform is a one-way door.

## Context

Managed agent platforms now cover much of what this repository builds: Amazon Bedrock AgentCore, Google's Gemini Enterprise Agent Platform and Microsoft Foundry. Some enterprises run their agents on these managed runtimes. Others put an internal platform or control plane in front of the models. On either track, someone still owns identity, policy, evaluation, telemetry, cost and release. So the first question about this repository is why build any of it here.

## Decision drivers

1. **Understanding.** I must explain each control and how it fails.
2. **Realism.** The result should match how enterprises run agents.
3. **Cost and time.**
4. **Portability.** The controls should not depend on one provider.

## Options considered

### A. Kubernetes only

- Teaches every control from the inside.
- Looks like rebuilding what the cloud already sells, with nothing to show the difference.

### B. Managed only (AgentCore)

- Closest to how some enterprises already run agents in production.
- Runtime, identity and policy become configuration. Harder to learn how they fail, and nothing to compare against.

### C. Kubernetes first, then the same agent and evaluation suite on AgentCore

- About one extra module and under US$5 of usage.
- **Evidence:** the module 9 report: score, latency and cost per task on both tracks, and which controls each track left for me to build.

## Decision

C. It is the only option that answers "why not just use the managed service" with measurements.

## Consequences

- **Better:** the control plane design is shown to work on both tracks, which is the job of a platform team.
- **Worse:** more work, and the comparison dates as the managed services change.
- **At bank scale:** the track is chosen per workload, and the platform team owns the control plane on both.

## Revisit when

Module 9 shows the managed track meets every control with less effort to run. The recommendation for new workloads then becomes managed first, with this repository as the checklist.
