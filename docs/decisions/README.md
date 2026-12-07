# Decisions

Every choice between real options in this repository is recorded here as an architecture decision record (ADR): one file per decision, numbered, and not rewritten once accepted. A later decision that changes an earlier one gets its own record and marks the old one as superseded.

The format follows Michael Nygard's [original proposal](https://cognitect.com/blog/2011/11/15/documenting-architecture-decisions), with the decision drivers and options sections from [MADR](https://adr.github.io/madr/). [AWS Prescriptive Guidance](https://docs.aws.amazon.com/prescriptive-guidance/latest/architectural-decision-records/adr-process.html) describes the same process for teams.

## How a decision is judged

1. **Classify it.** A two-way door is cheap to reverse: decide after a short spike and keep the record short. A one-way door is expensive to reverse, such as the identity model, where state is stored, or which Region holds the data. For those, compare at least three options, one of them a managed service, and write the full record.
2. **Use the same criteria every time,** weighted for the decision and listed under "Decision drivers":
   - **Fit:** does it pass the module's "done when" checks?
   - **Security:** identity, least privilege, data handling, supply-chain record.
   - **Operability:** what it needs to run, how it fails, how it is upgraded, who gets paged.
   - **Cost:** at this project's scale and at a bank's.
   - **Portability:** open interfaces such as OpenTelemetry, MCP and OpenAI- or Anthropic-compatible APIs, and the cost of leaving.
   - **Maturity:** release cadence, governance, adoption.
   - **Enterprise fit:** licence, vendor support, whether a bank's architecture review would approve it.
   - **Learning value:** whether it hides what a module is meant to teach. Only this project has this criterion. A bank's record would not, so a record says so when this criterion settled the outcome.
3. **Collect evidence.** Every option not rejected outright gets a spike of two hours or less that produces a number: a latency, a cost, a count of moving parts, a check that passed or failed. Notes go in [evidence/](evidence/README.md); large outputs stay in CI runs.
4. **Write it down** with the [template](template.md): at least two options, the consequences that hurt, and what would reopen the decision.
5. **Accept it in my own words.** Claude may draft the context and the options. Only I write the decision and its consequences, and set the status to Accepted.
6. **Keep it linked.** A pull request that changes a component covered by a record links that record or adds a new one. The AI reviewer checks this (ADR 0006).

## Status

- **Open:** context and options written, no decision yet.
- **Proposed:** a decision is drafted and waits for my review.
- **Accepted:** reviewed, rewritten in my words, and I can defend it.
- **Superseded by NNNN:** replaced by a later record.

## Index

| # | Decision | Needed by | Door | Status |
| --- | --- | --- | --- | --- |
| [0001](0001-kind-first-eks-for-identity.md) | Develop on kind; use AWS only in short sessions | Module 1 | Two-way | Proposed |
| [0002](0002-two-tracks.md) | Build the control plane on Kubernetes, then run the same agent on a managed platform | Module 3 | Two-way here, one-way at a bank | Proposed |
| [0003](0003-hand-written-agent-loop.md) | Write the agent loop by hand | Module 3 | Two-way | Proposed |
| [0004](0004-task-state-and-resume.md) | Where task state lives and how a task resumes | Module 3 | One-way | Open |
| [0005](0005-release-gate.md) | What "not worse than the baseline" means | Module 6 | Two-way | Open |
| [0006](0006-ai-review-is-advisory.md) | AI review comments; checks and a person decide | Module 0 | Two-way | Proposed |
| [0007](0007-model-gateway.md) | Model gateway | Module 1 | Two-way if callers use a standard API | Open |
| [0008](0008-one-flag-for-environments.md) | One flag selects the environment; the AWS profile is production-shaped | Module 0 | One-way | Proposed |
| [0009](0009-expressing-the-profiles.md) | How the profiles are expressed in Helm, Terraform and Argo CD | Module 0 | Two-way | Open |
| [0010](0010-secret-scanner.md) | Which secret scanner guards pull requests | Module 0 | Two-way | Open |
| [0011](0011-ci-layout.md) | How the CI workflows are laid out | Module 0 | Two-way | Open |
| | Workload identity for each hop | Module 1 | One-way | Not written |
| | AWS Region | Module 1 | One-way | Not written |
| | Trace backend and dashboard tool | Module 2 | Two-way, because the data is OpenTelemetry and dashboards are code | Not written |
| | Where full transcripts live, who can read them, and for how long | Module 3 | One-way | Not written |
| | Where redaction runs: gateway or agent | Module 5 | Two-way | Not written |
| | Canary or blue/green, and the metrics that roll a release back | Module 7 | Two-way | Not written |
| | Vector store | Module 10 | Two-way | Not written |

Starting options for the records not yet written:

- **Workload identity:** EKS Pod Identity, IRSA, or Kubernetes ServiceAccount tokens checked with TokenReview.
- **Region:** Sydney or a US Region. Model availability, the data-residency story, price.
- **Trace backend and dashboard tool:** Grafana with Tempo or Jaeger; Grafana's all-in-one development image, [grafana/otel-lgtm](https://github.com/grafana/docker-otel-lgtm), which suits a laptop; the built-in views of an LLM observability tool such as Langfuse or Phoenix; or Amazon Managed Grafana or CloudWatch dashboards on the managed side. Everything runs on kind, so the laptop's memory is a real constraint.
- **Transcripts:** the step log from ADR 0004, a trace backend that stores inputs and outputs, or object storage with a lifecycle rule.
