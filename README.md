# Agent Platform on Kubernetes

Reference deployment: AWS EKS. Cloud-specific parts (identity, model provider, database, network) stay in the AWS profile.

The platform layer that lets LLM agents run safely in a regulated environment, built with ordinary platform engineering: Kubernetes, IAM, OpenTelemetry, policy and CI.

Every model call goes through one gateway. Every agent has its own identity. Every tool is authorised separately. Every request leaves a trace with its token cost. Every release has to pass an evaluation suite first. The same code runs on a laptop for development and as a production-shaped deployment on AWS.

> **Status:** work in progress, started December 2026. The module table below shows what is built.

## The demo workload

A **platform on-call assistant**: an agent with read-only access to cluster state and logs that answers "why is my pod failing?", proposes a fix, and needs a human to approve anything that writes.

The agent is deliberately small. The point of this repository is everything around it.

## Why this exists

Most agent demos stop at "it answers". Running one in production raises different questions:

- Who is this agent, and what is it allowed to call?
- What did that request cost, and who pays for it?
- How do we know yesterday's prompt change did not make it worse?
- How do we switch it off in ten seconds?

Regulators ask the same things. [APRA's April 2026 letter on AI](https://www.apra.gov.au/news-and-publications/apra-letter-industry-artificial-intelligence-ai) observed that identity and access management has not yet adjusted to non-human actors such as AI agents, and that post-deployment monitoring is weak.

## Architecture

```mermaid
flowchart LR
    U[Engineer] --> A[Agent service]
    H[Human approver] -->|approves writes| A
    A -->|model calls| G[Model gateway]
    G -->|Pod Identity, no static keys| B[Amazon Bedrock]
    A -->|tool calls| M[MCP server: read-only Kubernetes and logs]
    M --> K[(Cluster API)]
    A -. traces .-> O[OpenTelemetry collector]
    G -. tokens and cost .-> O
    M -. audit log .-> O
    O --> D[Dashboard: health, quality, safety, cost]
    A --> S[(Task state and step log)]
    CI[CI: checks, AI review, evaluation gate] -->|gates| R[GitOps release with canary]
    R --> A
```

## Modules

| # | Module | What it proves | Status |
| --- | --- | --- | --- |
| 0 | Repository and delivery pipeline | Every change passes checks, an advisory AI review and a person before it merges | Not started |
| 1 | Model gateway | One entry point for model calls, with per-team keys, budgets, rate limits and fallback | Not started |
| 2 | Observability | Every call has a trace with tokens, cost and latency | Not started |
| 3 | Agent runtime | The agent loop runs as a service with its own workload identity | Not started |
| 4 | MCP and tool permissions | Each tool is authorised separately, writes need approval, and there is a kill switch | Not started |
| 5 | Data guardrails | PII is redacted before the model sees it, with an audit trail | Not started |
| 6 | Evaluation | A regression suite in CI blocks a release when quality drops | Not started |
| 7 | GitOps release | Prompt and model versions roll out and roll back like code | Not started |
| 8 | Threat model | Controls mapped to risks, plus a recorded prompt-injection drill | Not started |
| 9 | Managed track | The same agent and controls on Amazon Bedrock AgentCore, with a written comparison | Not started |
| 10 | Runbook retrieval | Retrieval that respects who is asking, measured on its own | Not started |
| 11 | Operating it as a platform | A second team onboards in minutes, with objectives, alerts, a load test and runbooks | Not started |
| 12 | Platform dashboard | One screen shows whether it is healthy, good, safe and within budget, and every number leads to the task behind it | Not started |
| 13 | Production on AWS | The whole platform on a production-shaped AWS profile, with evidence for every readiness item | Not started |

The definition of done for each module is in [docs/modules.md](docs/modules.md).

## Prior art

Nothing here is new. [docs/prior-art.md](docs/prior-art.md) lists the managed services and open-source projects that do each of these jobs, and how this repository uses them.

## Decisions

Every choice between real options has a record in [docs/decisions/](docs/decisions/README.md): the criteria, the options, the evidence, and what would reopen it.

## Running it

Nothing to run yet. One flag selects the environment: `make up` builds everything on a local kind cluster, and `make up TARGET=aws TTL=4h` builds the production-shaped AWS profile for a session that ends by itself. [docs/environments.md](docs/environments.md) lists what differs between the two, and [docs/production-readiness.md](docs/production-readiness.md) what the AWS profile must prove.

## Cost

Designed to cost a few tens of dollars in total: development is local, and the AWS profile runs only in sessions that expire. [docs/cost.md](docs/cost.md) has the rules that keep it that way.

## Principles

- No static cloud credentials, anywhere.
- Read-only by default. Anything that writes needs a human.
- One flag selects local or AWS. The code is the same in both; only configuration differs.
- Nothing from an employer or client: no code, configuration, hostnames or data.
- Every module ships with a short design note: what it does, what it deliberately leaves out, and what would change at bank scale.
