# Environments

One flag, `TARGET`, selects where the platform runs. Development and learning happen locally and cost almost nothing. The AWS profile is the production-shaped version that gets presented, and it runs only in sessions that end by themselves. The decision is recorded in [ADR 0008](decisions/0008-one-flag-for-environments.md).

| `TARGET` | Where | Used for | Cost |
| --- | --- | --- | --- |
| `local` (default) | kind on the laptop | All development and learning | Model calls only, and none with the stub model |
| `aws` | One AWS account, production-shaped | Identity proof, integration checks, drills, the final demo | By the hour while a session runs, estimated on every pull request |

Module 9 adds a third value, `agentcore`, which deploys the agent to the managed track.

## Rules

1. **The flag selects configuration, never code paths.** Application code does not read `TARGET`. Each component reads plain settings: endpoints, file paths, switches. The AWS SDK's default credential chain finds short-lived laptop credentials locally and [Pod Identity](https://docs.aws.amazon.com/eks/latest/userguide/pod-id-minimum-sdk.html) on EKS, so identity needs no branch in the code.
2. **Same artifacts everywhere.** Both profiles deploy the same image digests and chart versions. Only values differ. Images are built for `linux/arm64` and `linux/amd64`, and both profiles run arm64: an arm64 laptop locally, Graviton nodes on AWS.
3. **Every difference is listed below with its reason.** Anything not listed must be identical.
4. **Both profiles are checked on every pull request.** Both render, and the AWS profile also gets `terraform plan`, policy checks and a cost estimate. Production readiness is checked continuously without paying to run it.
5. **The AWS profile runs only in sessions.** A session needs an expiry, which is tagged on every resource. A scheduled workflow destroys whatever has expired. Terraform state lives in S3 so that it can.

## Usage

```bash
make up                        # local profile on kind
make test                      # tests against the local profile
make up TARGET=aws TTL=4h      # prints the cost estimate, asks, then applies
make up TARGET=aws TTL=4h WITH="database ingress"   # also switches on optional components
make down TARGET=aws           # ends the session early
```

## Layers of the AWS profile

A session switches on only what the work needs.

| Layer | Holds | Lifetime | Billing |
| --- | --- | --- | --- |
| Bootstrap | Terraform state bucket, CI roles, budget alerts | Stays | Nothing by the hour; storage and requests only |
| Session | Network, NAT gateway, EKS cluster, nodes | One session, with an expiry | By the hour |
| Components (`WITH`) | `database` (Amazon RDS), `ingress` (load balancer with TLS and sign-in) | Within a session, only when asked for; module 13 switches on all of them | By the hour |

With `database` off, a session runs Postgres in the cluster, as `local` does. With `ingress` off, nothing is exposed and access is by `kubectl port-forward`. The pull request checks always render, plan and price the AWS profile with every component on.

Anything that bills by the month, such as stored container images, is added only after asking.

## What differs

| Concern | `local` | `aws` | Why |
| --- | --- | --- | --- |
| Cluster | kind, one node | EKS, Graviton nodes in three Availability Zones | Cost |
| Network | kind networking with NetworkPolicy; `kubectl port-forward` | Private subnets, NAT gateway, VPC CNI enforcing NetworkPolicy, private cluster endpoint | Production security |
| Ingress | None | Load balancer with TLS and sign-in in front of every user-facing endpoint | Production security |
| Workload identity | Short-lived credentials from the laptop's SSO session, injected as an expiring Secret | EKS Pod Identity | Pod Identity exists only on EKS |
| Model | Stub by default; Bedrock with a Haiku-class model when real behaviour matters | Bedrock: Haiku-class for evaluation, Sonnet-class for the demo | Cost |
| Database | Postgres in the cluster, no backups | Amazon RDS for PostgreSQL, encrypted, backed up | Durability |
| Secrets | Kubernetes Secrets created by a script | AWS Secrets Manager, synced into the cluster | Rotation and audit |
| Telemetry | All-in-one development backend; data lost on restart | The backend chosen in its decision record, with retention | Retention |
| Audit | Container logs | CloudTrail, and the audit log kept outside the cluster | Evidence outlives the cluster |
| Scaling | None | Autoscaling, disruption budgets, spread across zones | Availability |

## Cost deviations in the AWS profile

A few production settings cost more without adding anything to a short session. Each one is a variable whose production value is written down and priced by the cost estimate. The drills in module 13 run with production values.

| Variable | Session value | Production value | What the session gives up |
| --- | --- | --- | --- |
| `nat_gateways` | 1 | One per Availability Zone | Losing that zone stops outbound traffic |
| `db_multi_az` | false | true | No automatic failover; recovery is a restore from backup |
| `node_size` | The smallest that runs the stack | Sized from the load test | Headroom |
