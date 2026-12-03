# 0007. Model gateway

- **Status:** Open. Decide before module 1, after the spikes below.
- **Date:** 2026-12-02
- **Module:** 1
- **Door:** two-way if callers use a standard API, so the gateway can be swapped without changing them.

## Context

Every model call should pass one point that knows which team is calling, enforces budgets and rate limits, falls back between models, and records cost. The gateway sits on the path to the model provider with credentials that can invoke models, which makes it a target.

## Decision drivers

1. **Fit:** the four "done when" checks of module 1 without custom code.
2. **Security:** authenticates to Bedrock through Pod Identity, has a clean supply-chain record, and its image can be pinned by digest.
3. **Operability:** what it needs to run (a database, a cache), how it fails, OpenTelemetry support, and which metrics it exposes without a paid licence.
4. **Portability:** callers use an OpenAI- or Anthropic-compatible API.
5. **Enterprise fit:** licence and support.

## Options to evaluate

### A. No gateway

Callers use Bedrock directly. IAM controls who may invoke which model, and application inference profiles carry tags for cost per team. This is the baseline every other option must beat: what can it not do?

### B. LiteLLM proxy

Budgets and virtual keys per team out of the box. Python. Two reported supply-chain compromises in 2026 (see [prior-art.md](../prior-art.md)). The `litellm/enterprise/` directory has its own licence.

### C. Agent Router (formerly Envoy AI Gateway)

Built on Envoy Gateway and Gateway API resources. Closest to how a Kubernetes platform team already routes traffic.

### D. agentgateway

One proxy for model, MCP and agent-to-agent traffic, with a policy engine.

## Spike

Half a day per finalist on kind: time to pass the four checks, the components it needed, and how a request over budget is refused. Record the image digest used and a vulnerability scan of it.

## Decision

_To be written after the spikes._

## Revisit when

- A supply-chain incident affects the chosen gateway.
- Module 4 shows the same proxy should also front the MCP server.
