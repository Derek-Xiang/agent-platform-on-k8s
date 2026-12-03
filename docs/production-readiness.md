# Production readiness

The checklist the AWS profile must pass before this project calls itself production-ready. Each item links to its evidence: a test, a recorded drill, a dashboard screenshot or a decision record. An item without evidence is open, and open items stay visible here.

The idea comes from the production readiness reviews that SRE teams run before taking on a service ([Google SRE book](https://sre.google/sre-book/evolving-sre-engagement-model/)). The AI-specific section covers what a model adds.

| Area | Item | Module | Evidence |
| --- | --- | --- | --- |
| Identity and access | No static credentials anywhere: workloads use Pod Identity, CI uses OIDC | 0, 1 | |
| | Each hop has its own identity, and tool calls carry the caller | 4 | |
| | Every user-facing endpoint has TLS and sign-in | 13 | |
| Network | Nodes in private subnets; NetworkPolicies deny by default; only the gateway leaves the cluster | 1, 4 | |
| Data | Personal data is redacted before model calls, and traces hold none | 5 | |
| | The database is encrypted, backed up, and has been restored in a drill | 13 | |
| | Transcripts have a retention period, and it is enforced | 3 | |
| Reliability | Nodes in three Availability Zones, with disruption budgets and spread | 13 | |
| | A task survives losing its pod, and losing an Availability Zone | 3, 13 | |
| | Provider throttling falls back or queues; no request is dropped silently | 1, 11 | |
| | Recovery objectives are written down and tested | 13 | |
| Observability | Every request is traced end to end; dashboards are code; missing data shows as missing | 2, 12 | |
| | Service level objectives have alerts, and every alert has a runbook | 11 | |
| Delivery | Every change arrives through a pull request with checks; images are pinned by digest | 0 | |
| | Releases go out as canaries and roll back on their own | 7 | |
| | The cluster upgrade procedure is written and rehearsed | 13 | |
| Capacity and cost | Load tested against the stub model; one team's load does not slow another | 11 | |
| | Budgets per team are enforced at the gateway; cost per task is on the dashboard | 1, 12 | |
| | Every pull request shows the profile's cost; cloud sessions expire on their own | 0 | |
| AI-specific | Every release passes the evaluation gate, including the must-pass safety cases | 6 | |
| | Model, prompt and tool versions ship together, and any answer traces back to them | 7 | |
| | Writes need a person's approval, and a kill switch stops all tool use | 4 | |
| | The prompt-injection drill is recorded, and the threat model maps controls to risks | 4, 8 | |
| | Live quality is sampled and watched after release | 6, 12 | |
| | Dependence on one model provider is addressed | 1, 8 | |
| Operations | Runbooks for throttling, budget exhaustion and a misbehaving agent, each followed once | 11 | |
| | A new team, running an agent this repository did not write, is onboarded in under thirty minutes | 11 | |
| Governance | Every significant choice has a decision record | All | |
| | Controls are mapped to APRA's themes on AI | 8 | |

## Out of scope here

A one-person project cannot show these. A bank would cover them as below, and the module 13 design note says how this platform would plug in.

- **Multi-account landing zone.** Separate accounts per environment, created by an account vending process.
- **Corporate identity provider.** The sign-in here stands in for the bank's.
- **On-call.** A rotation, paging and incident management.
- **Independent testing.** Penetration testing and a security review.
- **Model risk approval.** Sign-off for the model and its use before production.
