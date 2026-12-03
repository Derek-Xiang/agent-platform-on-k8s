# 0004. Where task state lives and how a task resumes

- **Status:** Open. Decide in module 3 after the spike below.
- **Date:** 2026-12-02
- **Module:** 3
- **Door:** one-way. Changing the state model later means migrating tasks in flight.

## Context

A task takes several steps and may wait hours for a person to approve a write. If its pod dies, another pod must finish it from the last completed step. Saving state is the easy part. Three things are hard:

- A tool call may have run without its result being saved. Running it again must not repeat a write.
- The model answers differently each time, so a step already recorded must not be generated again. On resume, the recorded steps go back to the model as history, and only the next step is new.
- Two pods must never work on the same task at once.

Most tasks in this demo take under a minute and could simply start again. The case that needs resuming is a task waiting for approval.

The step log has two more uses: replaying a failed task to debug it (module 3), and turning failures into evaluation cases (module 6).

## Decision drivers

1. **Correctness:** no repeated writes, one runner per task.
2. **Operability:** state is visible, queryable and backed up.
3. **Fit** with Kubernetes now and the managed track in module 9.
4. **Moving parts and cost.**
5. **Learning value.**

## Options to evaluate

### A. Postgres tables I write

A task row with a lease (owner and expiry) and an append-only step log. Workers claim tasks with `SELECT … FOR UPDATE SKIP LOCKED`. The same database can hold pgvector for module 10.

### B. A durable-execution engine

[Temporal](https://temporal.io/), or [AWS Step Functions](https://docs.aws.amazon.com/step-functions/latest/dg/welcome.html) on the cloud side. State, retries and timers are built in. One more system to run and learn.

### C. A framework checkpointer

For example LangGraph's Postgres checkpointer. Ties state to a framework that ADR 0003 did not choose. The optional LangGraph rewrite in module 3 is where to try it.

### D. The managed runtime's sessions and memory

AgentCore, on the managed track. Find out in module 9 whether a half-finished tool call is resumed, retried or lost.

## Spike

For each option still standing, kill the pod at three points in a step and record what happened:

1. Before the tool call is sent.
2. After the call is sent, before its result is saved.
3. After the result is saved.

Also record how long another pod takes to pick the task up, and what a task waiting two days for approval holds while it waits.

## Decision

_To be written after the spike._

## Consequences

_To be written._

## Revisit when

Tasks need timers, fan out into sub-tasks, or run for hours of work rather than hours of waiting. That is when an engine like Temporal earns its extra moving part.
