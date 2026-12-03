# 0003. Write the agent loop by hand

- **Status:** Proposed.
- **Date:** 2026-12-02
- **Module:** 3
- **Door:** two-way

## Context

The loop is short: call the model, run the tools it asks for, send back the results, stop when it is done or a limit is hit. Agent frameworks and SDKs provide it, with retries, streaming and state built in.

## Decision drivers

1. **Learning value.** I must explain stop conditions, tool errors and state line by line.
2. **Hooks** that later modules need in exact places: the step log (ADR 0004), the authorisation call (module 4), the trace (module 2).
3. **Maintenance.** Every line I write, I own.

## Options considered

### A. A hand-written loop on the model API

Every hook goes where it is needed. I own the bugs a framework has already fixed.

### B. An agent framework, such as Strands Agents or LangGraph

Faster to start, with state, retries and multi-agent patterns built in. Hides what module 3 exists to teach.

### C. The SDK's tool runner

Thinner, and still hides the loop's control flow.

## Decision

A, for module 3. Learning value settled it, a criterion a bank's record would not have.

## Consequences

- **Better:** I can defend every line, and the durability and audit hooks sit where I want them.
- **Worse:** retries, streaming edge cases and context limits are mine to get right.
- **At bank scale:** teams would bring a supported framework or their own loop, and the platform would enforce controls outside it: at the gateway, the tool policy and the network. That is why no control in this repository lives only in the loop.

## Revisit when

The loop passes about 300 lines, or needs parallel tool calls, context compaction or sub-agents.
