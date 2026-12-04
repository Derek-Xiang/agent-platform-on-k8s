# Cost plan

Target: finish the whole project for roughly US$30 to US$55 of cloud and model spend. These are estimates. The unit prices were checked on 2 December 2026 and will change.

## Rules

1. **Local by default.** `make up` with no flag builds everything on kind. Only model calls leave the laptop, and plumbing work uses the stub model, so most days cost nothing.
2. **The cloud runs in sessions, not continuously.** `TARGET=aws` needs an expiry, prints the cost estimate first, and tags every resource with the expiry. A scheduled workflow destroys anything past it. See [environments.md](environments.md).
3. **The AWS profile is production-shaped.** Private subnets, a NAT gateway, a load balancer with TLS, managed Postgres with backups. Cost is controlled by keeping sessions short, not by removing production features. A session switches on only the components its work needs ([layers](environments.md#layers-of-the-aws-profile)); the full profile is what CI plans and what module 13 runs. The few deliberate savings are variables whose production values are documented and priced.
4. **Production readiness is checked without paying for it.** Every pull request renders both profiles, runs `terraform plan` and policy checks for AWS, and posts an Infracost estimate.
5. **Watch monthly fees.** Most of the profile bills by the hour, but some services bill by the month, such as Amazon Managed Grafana per active user. Prefer hourly billing unless a decision record says otherwise.
6. **Stay on a Kubernetes version in standard support.** Extended support costs six times as much.
7. **Cheapest model that passes the evaluation suite** for development and CI. The stronger model is for the final demo.
8. **The gateway budget is also my budget.** Set a daily spend cap on the development key in module 1 and leave it on.
9. **Small evaluation runs, started deliberately.** A ten-case smoke set on pull requests, the full set on demand. Every run prints what it cost.
10. **Tripwires in the account.** AWS Budgets alerts at $5, $10 and $20, Cost Anomaly Detection on, every resource tagged `project=agent-platform`.
11. **AI review on ready pull requests only,** with a Haiku-class model and a cap on turns. A Sonnet-class review costs about twenty times as much per run and is used only when asked.

## Unit prices used

| Item | Price (US$) | Source |
| --- | --- | --- |
| EKS control plane, standard support | 0.10 per cluster per hour | [AWS EKS pricing](https://aws.amazon.com/eks/pricing/) |
| EKS control plane, extended support | 0.60 per cluster per hour | [AWS EKS pricing](https://aws.amazon.com/eks/pricing/) |
| NAT gateway, load balancer, RDS, EC2 nodes, public IPv4 addresses | Hourly; varies by Region and size | The Infracost comment on each pull request |
| Worker nodes | Billed separately as EC2 | [AWS EKS pricing](https://aws.amazon.com/eks/pricing/) |
| Claude Haiku 5.5 | 0.10 input and 0.50 output per million tokens, for prompts up to 100K tokens | Anthropic API list price. Confirm the Bedrock price on the [Bedrock pricing page](https://aws.amazon.com/bedrock/pricing/) or in the console |
| Claude Sonnet 5.5 | 2 input and 10 output per million tokens | Same |
| AgentCore Runtime | 0.1276 per vCPU-hour and 0.0169 per GB-hour (Arm, consumption) | [AgentCore pricing](https://aws.amazon.com/bedrock/agentcore/pricing/) |
| AgentCore Gateway | 0.005 per 1,000 invocations | Same |
| AgentCore Policy | 0.000025 per authorisation request | Same |
| AgentCore Observability | Billed as CloudWatch | Same |
| GitHub Actions on a public repository | Free on standard runners | Check GitHub's current terms |

## Estimate

| Part | Assumption | Estimate (US$) |
| --- | --- | --- |
| AWS sessions | About 25 hours of the production-shaped profile: EKS, nodes in three Availability Zones, one NAT gateway, a load balancer and RDS. A rough estimate until Infracost replaces it | 10 to 20 |
| Model calls for development and evaluation | Haiku-class model. A 50-case run costs well under a dollar | 5 to 10 |
| Model calls for the demo and comparison runs | Sonnet-class model, a handful of runs | 5 to 10 |
| Managed track | A few hundred short sessions and tool calls on AgentCore, plus CloudWatch ingestion and the dashboard's reads | Under 5 |
| AI review in CI | About 60 pull requests with a Haiku-class model | Under 5 |
| Everything else | Storage, data transfer, public IPv4 addresses, embeddings for module 10 | Under 2 |

## New AWS account credits

A new AWS account gets US$100 in credits at sign-up and can earn up to US$100 more ([AWS Free Tier FAQs](https://aws.amazon.com/free/faqs/)). The free plan cannot use every service. If EKS or Bedrock is blocked, upgrading to the paid plan keeps the remaining credits. The FAQ gives two different expiry periods for the credits, so check the date shown in the console.

## Ending a cloud session

- [ ] `make down TARGET=aws` finished without errors.
- [ ] A search by the `project=agent-platform` tag finds nothing, and no clusters, load balancers, NAT gateways, volumes, Elastic IPs or database snapshots are left in the Region.
- [ ] The next morning, Cost Explorer agrees with the estimate for the hours used.
