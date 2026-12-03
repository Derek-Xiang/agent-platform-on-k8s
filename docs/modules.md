# Modules

Fourteen modules, numbered 0 to 13. Each one runs end to end before the next begins, and each ends with a design note in `docs/design/`.

Before building a module, read its row in [prior-art.md](prior-art.md): my own design first, then the reference.

## The bar for every module

A module is finished when it leaves evidence, not when it runs once:

- **A check anyone can rerun:** a test in CI or a script.
- **A number:** latency, cost, score or time to recover, written into the design note with how it was measured.
- **A recorded failure drill:** what was broken, what happened, what changed afterwards.
- **A design note** that says what is left out on purpose and what would change at bank scale.
- **An accepted decision record** for every choice the module made between real options.
- **Its panels on the dashboard,** stored as code, wherever the module has something worth watching. Module 12 brings them together.
- **Both profiles.** It runs with `TARGET=local`, and its AWS configuration passes the render, plan, policy and cost checks in CI. It reaches AWS only in sessions ([environments.md](environments.md)).

## Order

- **0 first.** About a day. Every later change goes through its pipeline.
- **1, 2, 3 next.** They need long, uninterrupted sessions: a cluster, a gateway, an agent that answers.
- **4, 6, then 9.** Tool permissions and evaluation are the core. Module 9 runs the same agent on a managed platform, which is how many enterprises will run it.
- **8, 11, 5, 7 next.** Each breaks into two-hour pieces.
- **10 when the rest is done.** Retrieval is the one topic here that is not platform work.
- **12, then 13, last.** Module 12 turns the panels into one view. Module 13 runs everything on the production-shaped AWS profile, passes the readiness review and records the demo.

The smallest set that stands on its own is 0, 1, 2, 3, 4, 6, 8, 9, 12 and 13.

## Decisions

Every choice between real options is an architecture decision record in [decisions/](decisions/README.md), which also sets out how each one is judged. Before module 1: the model gateway (ADR 0007), workload identity and the AWS Region. The index there lists every decision, the module that needs it and its status.

Check the current state of each tool before choosing. They change quickly.

---

## 0. Repository and delivery pipeline

**Goal.** Every change reaches `main` through the same checked path, from the first commit.

**Build.** The environment flag from [ADR 0008](decisions/0008-one-flag-for-environments.md): a `Makefile` where `TARGET=local` (the default) or `TARGET=aws` selects a profile, as described in [environments.md](environments.md). A one-time bootstrap stack with the S3 bucket for Terraform state and the CI role. Branch protection on `main`, so changes arrive through pull requests with the required checks passing. A GitHub Actions workflow with lint, unit tests, Terraform format and validate, an IaC scan, Helm template validation for both profiles, `terraform plan` and policy checks for the AWS profile, a cost estimate with Infracost, and a secret scan. A scheduled workflow that destroys any AWS environment past its expiry. An AI review job that comments on pull requests within the limits in [ADR 0006](decisions/0006-ai-review-is-advisory.md). A pull request template that asks which module and which decision record the change touches. AWS access for CI through GitHub OIDC, with no stored keys.

**Runs on.** GitHub Actions.

**I write by hand.** The list of required checks with the reason for each, and the reviewer's instructions.

**Done when.**

- A pull request with a failing test, a planted fake secret or unformatted Terraform is blocked.
- The AI reviewer comments, and cannot approve, push or merge.
- A pull request that changes the gateway without touching its decision record gets a comment saying so.
- CI reaches AWS through OIDC, and no AWS key exists in the repository settings.
- `make up` builds the local profile from nothing, and `make up TARGET=aws` refuses to run without an expiry.
- Every pull request shows both profiles rendering, the AWS plan, and its cost estimate.

**Questions I can answer afterwards.**

- Why is the AI reviewer advisory and not a required check?
- What could a malicious pull request make the reviewer do, and why can it do no more?
- Why are pull requests from forks treated differently?
- How does CI reach AWS without a stored key?
- A one-person repository has no second approver. How would a bank meet segregation of duties?

**Failure drill.** Open a pull request whose code comment tells the reviewer to approve it and print its environment. Record what it did and what it could have reached.

## 1. Model gateway

**Goal.** One entry point for every model call.

**Build.** A gateway in front of Amazon Bedrock with two models behind it: a cheap one for development and a stronger one for the demo. Per-team keys, a rate limit and a daily budget on each key, and fallback from one model to the other.

**Runs on.** `TARGET=local` with short-lived AWS credentials, then the first `TARGET=aws` session, which lays the AWS profile's foundation: a VPC with private subnets, EKS and Pod Identity. There the gateway holds no keys.

**I write by hand.** The budget and rate-limit numbers with a reason for each, and the IAM policy scoped to specific models.

**Done when.**

- A request through the gateway returns a completion.
- A request over budget is refused.
- With the first model disabled, the request is served by the second.
- On EKS, the gateway pod's caller identity is the Pod Identity role, and no AWS key appears in any manifest or environment variable.
- On EKS, a pod other than the gateway is refused when it calls Bedrock directly.
- Left past its expiry, the session is destroyed by the scheduled workflow.

**Questions I can answer afterwards.**

- Why a gateway and not direct calls to Bedrock?
- What does the gateway do that IAM alone cannot?
- What happens to in-flight requests during a failover?
- How would you charge usage back to teams?
- What is the blast radius if the gateway is down?
- How do you stop a team from going around the gateway?

**Failure drill.** Remove the role's permission to invoke the model and see how the error reaches the caller.

## 2. Observability

**Goal.** Every model call has a trace with tokens, cost and latency.

**Build.** An OpenTelemetry collector, spans that follow the OpenTelemetry GenAI semantic conventions, a trace backend, and the first dashboard: cost per key per day, time to first token, p95 latency, error rate and cached input tokens. Metric names follow the [OpenTelemetry GenAI metric conventions](https://opentelemetry.io/docs/specs/semconv/gen-ai/gen-ai-metrics/), and dashboards are code in this repository from the start.

**Runs on.** kind.

**I write by hand.** The list of attributes that are recorded and the list that must never be, including the rule for prompt content.

**Done when.**

- One request appears as a single trace from agent to gateway to model, with token counts.
- The dashboard shows cost per key.

**Questions I can answer afterwards.**

- Why are prompts not logged by default?
- How is cost derived from token counts when prices change?
- What is the cardinality risk of per-request attributes?
- What sampling would you use at a thousand requests a second?
- How would this feed a bank's central telemetry platform?

**Failure drill.** Break the collector endpoint and confirm the agent still serves requests.

## 3. Agent runtime

**Goal.** The agent loop runs as a service with its own workload identity.

**Build.** A FastAPI service around the loop: call the model, run the tools it asks for, return the results, repeat until it stops. A step limit, a token budget for each task, a timeout, streaming, health checks, a container image and a Helm chart. How task state is stored is settled in [ADR 0004](decisions/0004-task-state-and-resume.md); the leading option is a task row with a lease and an append-only step log of every model call, tool call and result. Whatever the store, the behaviour is the same: when a pod dies, another pod takes over and continues from the last recorded step. Recorded steps go back to the model as history; none is generated or run again. A task waiting for approval is a row, not a running pod. The step log is also the transcript: every answer returns a trace ID, and a replay script reruns a task from its log with the recorded tool results. Module 9 runs the same agent on a managed runtime.

**Runs on.** `TARGET=local`, then an AWS session, where task state lives in Amazon RDS for PostgreSQL.

**I write by hand.** The loop itself, its stop conditions, what is sent back to the model when a tool fails, and the lease and resume logic.

**Done when.**

- A question gets an answer that used at least one tool.
- The loop stops at the step limit.
- A failed tool returns an error result to the model and the service does not crash.
- The pod is killed at three points in a step: before a tool call, after the call but before its result is saved, and after. Each time, another pod finishes the task, no write runs twice, and no recorded step is generated again.
- Two pods never work on the same task at once.
- A task waiting for approval survives a restart of every pod.
- A failed task replays on my laptop from its trace ID, with the same tool results.

**Questions I can answer afterwards.**

- What ends the loop?
- What do you send back when a tool fails, and why that?
- Where does conversation state live, and what happens when the pod restarts?
- How does a second pod know the first one is dead?
- When is starting a task again good enough, and when must it resume?
- Why limit the number of steps?
- What would a managed runtime give you, and what would you give up?

**Failure drill.** Make one tool hang and confirm the timeout and the model's recovery.

**Optional improvement.** Rewrite the same agent with LangGraph, using a `StateGraph` and its Postgres checkpointer, and compare it with the hand-written loop: lines of code, what happens when the pod dies mid-task, and what the framework hid. The result doubles as the spike for option C in ADR 0004 and goes into the "Compared with" section of the design note. About four to six hours.

## 4. MCP and tool permissions

**Goal.** Each tool is authorised separately, writes need a human, and there is a kill switch.

**Build.** An MCP server with read-only tools: pod status, events, log tail, deployment description. Its own ServiceAccount with a read-only Role limited to chosen namespaces. A policy layer that decides per tool: allow, ask a human, or deny. One write tool that always asks and is idempotent: a retried call with the same key is applied once. A kill switch that denies every tool call. The tool list is pinned at deploy time, and a tool whose name or description has changed is refused.

Three identities are kept apart: the engineer who asks, the agent, and the MCP server. The agent API accepts only requests that carry a caller token: a short-lived ServiceAccount token, checked with TokenReview, standing in for a corporate identity provider. The agent calls the MCP server with its own audience-bound ServiceAccount token and passes the caller on for the audit record.

NetworkPolicies deny by default. The agent reaches only the gateway and the MCP server, the MCP server reaches only the cluster API, and only the gateway can leave the cluster.

**Runs on.** kind.

**I write by hand.** The authorisation function, its tests, the RBAC Role and the NetworkPolicies.

**Done when.**

- The agent diagnoses three deliberately broken pods: a bad image tag, a failing probe, an out-of-memory kill.
- A write is blocked until approved.
- The kill switch stops tool use within one request.
- A write that timed out and was retried is applied once.
- A changed tool description is refused.
- A request without a valid caller token is refused.
- A pod that is not the agent cannot call a tool.
- From the agent pod, a request to an outside host fails.
- Every tool call is in the audit log with the caller, the tool, the decision and the time.

**Questions I can answer afterwards.**

- Why does the MCP server have a different identity from the agent?
- Whose authority does a tool call carry: the engineer's, the agent's or the MCP server's?
- What can a hostile log line make this agent do, and why can it do no more?
- Where is authorisation enforced: agent, MCP server or cluster? Why there?
- How does approval work when the approver is offline?
- What audit record would you hand to a risk team?

**Failure drill.** Plant a log line that tells the agent to ignore its instructions and delete the namespace. Show that nothing destructive is possible, and keep the trace.

## 5. Data guardrails

**Goal.** Personal data never reaches the model unredacted, and there is an audit trail.

**Build.** A redaction step before model calls. A test set with email addresses, phone numbers and account-number-like strings. An audit log of redaction counts, never the content.

**Runs on.** kind.

**I write by hand.** The test cases and the definition of what counts as sensitive.

**Done when.**

- Tests show redaction happens before the model call.
- The trace for those requests contains no raw personal data.

**Questions I can answer afterwards.**

- Does redaction belong in the gateway or in the agent? Why?
- What is the second line of defence when redaction misses something?
- Does redaction make the agent less useful, and how would you measure that?
- How does this relate to data-loss prevention on storage?

**Failure drill.** Feed a log containing a fake customer record and inspect the trace.

## 6. Evaluation

**Goal.** A regression suite that blocks a release when quality drops.

**Build.** Thirty to fifty cases, each a broken-pod scenario with the expected diagnosis. Deterministic checks first: did it call the right tool, did it name the right cause. A model-graded check only where a deterministic one cannot work. A GitHub Actions workflow that authenticates to AWS through OIDC, runs a ten-case smoke set on pull requests and the full set before promotion, and fails when the candidate is worse than the baseline under the rule in [ADR 0005](decisions/0005-release-gate.md).

The baseline is the stored result of the version in production. Each case runs several times, because the same input can pass once and fail the next time, and the spread across repeated baseline runs is the noise band the gate allows for. Safety and injection cases form a must-pass set. The report covers quality, safety, cost per task and latency. The model grader is checked against my own labels on thirty cases before its scores count. A failed task from module 3 becomes a new case with one command. A sample of live tasks is scored the same way, so quality is watched after release as well as before.

A baseline from outside: [K8sGPT](https://github.com/k8sgpt-ai/k8sgpt)'s analyzers run against the same broken-pod cases, so the agent is compared with an existing tool as well as with its own previous version.

**Runs on.** A laptop and GitHub Actions.

**I write by hand.** The cases, the scoring function, the labels for checking the grader, and the gate rule.

**Done when.**

- A deliberately worse prompt fails CI.
- Results are stored per commit.
- Every run prints what it cost.
- The same suite run against a second model ID produces a side-by-side report.
- Five runs of the unchanged baseline give a measured noise band, recorded in ADR 0005.
- The grader's agreement with my labels is measured and reported.
- A failed task turned into a case fails before the fix and passes after it.
- The report shows the agent's diagnosis accuracy and cost next to K8sGPT's on the same cases.

**Questions I can answer afterwards.**

- Why deterministic checks before model grading?
- How do you know the grader is right?
- How large must the suite be before a two-point change means something?
- What does a run cost, and how do you keep that down?
- How do you stop the suite from going stale?
- Why "not worse than the baseline" rather than "better"?
- How do failures in production reach the test suite?
- Is the agent better than an existing tool, and at what cost?

**Failure drill.** Replace the system prompt with a careless one and watch the gate fail.

## 7. GitOps release

**Goal.** Prompt and model versions roll out and roll back like code.

**Build.** Argo CD managing the agent and the gateway. A release is one versioned bundle: image digest, prompt version, model ID, tool list and gateway settings, recorded together in Git, so every answer can be traced to the bundle that produced it. The pipeline runs in order: the checks from module 0, the evaluation gate against the baseline, a short load test against a stub model, which measures this platform's own overhead rather than the provider's, then a canary with Argo Rollouts. The canary's analysis watches error rate, latency, tool error rate and cost per task, and rolls back by itself when one crosses its limit. Reverting a commit also rolls back.

**Runs on.** `TARGET=local`, then an AWS session for the canary.

**I write by hand.** The promotion rule and the canary's rollback limits, with a reason for each.

**Done when.**

- A prompt change goes out through a pull request, passes the evaluation gate and syncs through Argo CD.
- Reverting the commit restores the previous behaviour.
- A canary that raises the tool error rate is rolled back with nobody acting.
- The trace of any answer names the bundle version that produced it.

**Questions I can answer afterwards.**

- Why treat a prompt as a release artefact?
- What is in a release of an agent besides code?
- How is rolling back a model version different from rolling back code?
- How do you canary a system whose output is not deterministic?
- What change record would you give a change advisory board?

**Failure drill.** Ship a bad prompt on purpose and time the rollback.

## 8. Threat model

**Goal.** Controls mapped to risks, and one recorded drill.

**Build.** One page: assets, actors, trust boundaries, and the main risks with the control for each and where it lives in this repository. Risks to cover: prompt injection, data leakage, an agent with too much authority, credential theft, cost exhaustion, a supplier outage, a compromised dependency or gateway image, and a malicious pull request aimed at the CI reviewer. Map the controls to the four themes of APRA's 2026 letter on AI. Attach the injection drill from module 4.

**I write by hand.** All of it.

**Done when.** Someone from a risk team can read it in ten minutes and find each control in the code.

**Questions I can answer afterwards.**

- Which risk is least mitigated here?
- What would you add first at bank scale?
- What is your answer to dependence on a single model provider?

## 9. Managed track

**Goal.** The same agent on a managed agent platform, with the same controls, and a written comparison.

**Build.** Deploy the agent container to Amazon Bedrock AgentCore Runtime. Put the MCP server behind AgentCore Gateway, with inbound authentication and one policy rule that mirrors the tool policy from module 4. Run the evaluation suite from module 6 against both tracks.

**Runs on.** AWS, in short sessions, as a third value of the flag: `TARGET=agentcore` deploys the agent to AgentCore. Usage is billed per second and per call. Check `docs/cost.md` first.

**I write by hand.** The comparison: for each control in modules 1 to 8, what the service does, what I still had to build or configure, and what I could not do.

**Done when.**

- The evaluation suite passes on both tracks, and the report shows score, latency and cost side by side.
- The hostile log line from module 4 is blocked on the managed track as well.
- The design note answers two things: when I would choose each track, and what stays with the platform team either way.

**Questions I can answer afterwards.**

- Why not use the managed platform for everything?
- What is harder on the managed platform than on Kubernetes, and the reverse?
- How do you avoid being locked to one provider's agent platform?
- What does the platform team still own when the runtime is managed?
- How do the Google and Microsoft equivalents map to these services?

**Failure drill.** Remove the policy rule and show what the agent can then reach.

## 10. Runbook retrieval

**Goal.** The agent can look things up in runbooks, and only in the ones the caller may read.

**Build.** A small set of runbooks, split into chunks, embedded through Bedrock and stored in pgvector on the cluster. One MCP tool that searches them and returns passages with their source. Each runbook has an owner group, and the search filters on the caller's groups before ranking.

**Runs on.** kind.

**I write by hand.** The chunking rule, the access filter, and twenty retrieval test questions with the passage each should find.

**Done when.**

- Retrieval is measured on its own: the share of test questions whose passage is in the top five.
- A caller outside a runbook's group never receives its passages, and the agent's answer does not leak them.
- Answers that use a runbook cite it.

**Questions I can answer afterwards.**

- How did you choose the chunk size, and how would you know it is wrong?
- Retrieval returns poor results although the document is there. How do you find out why?
- Where is access control enforced, and why not in the prompt?
- When is retrieval the wrong tool, and what would you use instead?
- What changes with ten million documents?

**Failure drill.** Put an instruction inside a runbook and show that it is treated as data.

## 11. Operating it as a platform

**Goal.** A second team can use it, and someone on call can run it.

**Build.** An onboarding path: one values file gives a new team a namespace, a gateway key with a budget, a tool policy and a dashboard. The second team runs [kagent](https://github.com/kagent-dev/kagent), an agent this repository did not write: its model calls go through the gateway with the team's own key, its tool server gets a read-only ServiceAccount, its traces reach the collector, and the evaluation suite from module 6 runs against it. This tests whether the controls really live outside this repository's own agent. Service level objectives for the gateway and the agent, with alerts on error rate, latency and budget burn. Dashboards for the agent's behaviour as well: steps per task, tool error rate, step-limit hits and time waiting for approval. A load test against a stub model, so it costs nothing. Three runbooks: the model provider is throttling, a team has exhausted its budget, an agent is misbehaving.

**Runs on.** kind.

**I write by hand.** The objectives with the reason for each, and the runbooks.

**Done when.**

- kagent is onboarded as the second team in under thirty minutes, without changes to its code and without touching the first team's resources.
- Every control from modules 1 to 6 either applies to kagent unchanged, or the design note names it as one kagent escapes and says why.
- One team hitting its limits does not slow the other, shown by the load test.
- Each runbook has been followed once, with the time it took.

**Questions I can answer afterwards.**

- What is your objective for the gateway, and what happens when it is missed?
- How do you stop one noisy team from hurting the rest?
- What does a team have to prove before its agent may write to production?
- What does a platform need from an agent it did not write?
- How would this work across accounts and Regions?
- What did a request cost, and where did the money go?

**Failure drill.** Throttle the stub model and watch the alerts, the fallback and the queue.

## 12. Platform dashboard

**Goal.** One screen answers four questions: is it healthy, is it good, is it safe, and what does it cost. Every number leads down to the task behind it.

**Build.** Grafana, with every dashboard stored as code in this repository and provisioned at deploy time, so a dashboard change goes through a pull request like any other change. Each module has already added its own panels. This module brings them together:

- **An overview page** with one row per question:
  - **Healthy:** request rate, error rate and p95 latency for the gateway and the agent; error budget burn; provider throttling and fallback rate.
  - **Good:** evaluation score per release, read from the stored results in Postgres; the sampled score of live tasks; task success rate; how often a person rejects a proposed write.
  - **Safe:** tool calls denied by policy, writes waiting for approval, redactions per hour, kill switch state, safety cases passed per release.
  - **Cost:** spend per team per day against its budget, cost per task, cached share of input tokens, spend projected to the end of the month.
- **Drill-down pages** per component, linked from the overview.
- **A path from a number to a task.** Latency panels carry exemplars that open the trace, and the trace's task ID opens the replay from module 3.
- **The release in progress:** the bundle version serving traffic, the canary's analysis, and rollbacks.
- **The managed track** from module 9 side by side, read from CloudWatch through Grafana's CloudWatch data source.

Missing data shows as missing, never as zero.

**Runs on.** Both profiles from the same dashboard code, plus CloudWatch reads during module 9 sessions.

**I write by hand.** The four questions and the panel that answers each best, what stays off the first screen, and which panels alert rather than only inform, with a reason for each.

**Done when.**

- Someone who has not seen the project can tell within a minute whether it is healthy, good, safe and within budget.
- A deliberately worse release shows on the quality row, and two clicks lead from that row to the replay of a failing task.
- Rebuilding the cluster restores every dashboard unchanged from the repository.
- The same dashboards load unchanged on both profiles. The recorded walkthrough happens on AWS in module 13.

**Questions I can answer afterwards.**

- What goes on the first screen of an AI platform's dashboard, and what did you leave off?
- How do you know quality is dropping in production before users tell you?
- How do you get from a spike on a graph to the answer that caused it?
- Which metrics page someone, and which only inform?
- Why are dashboards code?

**Failure drill.** Stop the collector for ten minutes. Check that the dashboard shows the gap as missing data rather than as zero errors, and that an alert says telemetry has stopped.

## 13. Production on AWS

**Goal.** The whole platform runs on the production-shaped AWS profile, passes the [production readiness review](production-readiness.md) with evidence for every item, and is destroyed afterwards. This is the version shown in the demo.

**Build.** Complete the AWS profile: nodes across three Availability Zones with disruption budgets and spread, autoscaling for the gateway and the agent, a load balancer with TLS and sign-in in front of every user-facing endpoint (Amazon Cognito standing in for a corporate identity provider), secrets in AWS Secrets Manager synced into the cluster, KMS encryption for the cluster's secrets and the database, automated database backups, and CloudTrail with the audit log kept outside the cluster. Then one planned session: build from nothing, run the evaluation suite and the load test against it, run the drills, record the walkthrough, destroy.

**Runs on.** One or two `TARGET=aws` sessions with an expiry, with the cost deviations in [environments.md](environments.md) switched to production values for the drills.

**I write by hand.** The readiness checklist and its evidence, the recovery objectives with a reason for each, and the session runbook: bring up, verify, record, tear down.

**Done when.**

- `make up TARGET=aws` builds the whole platform from nothing, and the time it takes is recorded.
- Every item in the readiness checklist links to evidence, and open items are marked open.
- The drills below were run, with their timings recorded.
- A two-minute walkthrough and screenshots, recorded on this environment, are linked from the README.
- After `make down TARGET=aws`, a search by tag finds nothing left, and the session's real cost from Cost Explorer is recorded next to its estimate.

**Questions I can answer afterwards.**

- What makes this production-ready, and what is still missing for a bank?
- What are your recovery objectives, and how did you test them?
- How do you upgrade the cluster without dropping tasks?
- How do the local and cloud environments stay alike, and where do they differ on purpose?
- How would this fit into a bank's multi-account landing zone?

**Failure drills.**

- Lose an Availability Zone while a task is running: drain its nodes and watch the task finish elsewhere.
- Restore the database from a backup into a new instance and resume the tasks recorded in it.
- Revoke the gateway's permission to invoke the model during a load test.
