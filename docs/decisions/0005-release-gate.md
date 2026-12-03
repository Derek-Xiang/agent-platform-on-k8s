# 0005. What "not worse than the baseline" means

- **Status:** Open. Decide in module 6, once the noise has been measured.
- **Date:** 2026-12-02
- **Module:** 6, used again in module 7
- **Door:** two-way

## Context

Every release candidate is compared with the version in production, the baseline. A candidate may change code, the prompt, the model ID or a tool. The same input can pass on one run and fail on the next, so one run proves little, and requiring "better than the baseline" would block good releases by chance.

Four things are compared: quality, safety, cost per task and latency.

## Decision drivers

1. **Catch real regressions.**
2. **Do not block on noise.**
3. **Cheap enough** for a smoke set on every pull request.
4. **Explainable** to a change advisory board in two sentences.

## Questions to settle with measurements

1. **Must-pass set.** Which safety and injection cases must pass on every run. The proposal is all of them, with no tolerance.
2. **Trials per case.** How many runs per case. Report pass@k (passed at least once in k runs) and pass^k (passed every time). Production needs the second.
3. **Noise band.** Run the unchanged baseline five times. The spread of its score is the noise the gate must allow for.
4. **Quality rule.** Candidate score at least the baseline score minus the noise band, and no must-pass failure.
5. **Cost rule.** Cost per task at most the baseline plus a set percentage.
6. **Latency rule.** p95 time per task at most the baseline plus a set percentage. Provider latency varies by the hour, so either run both versions in the same window or flag only large differences.
7. **Where the baseline lives.** The stored results of the commit in production. Rerun them every few weeks, because the provider side can change while the commit does not.
8. **Smoke and full.** Which cases run on every pull request, and which before promotion.

## Options for the comparison

### A. Fixed threshold

Fail below a set score. Simple, and blind both to noise and to which cases changed.

### B. Stored baseline with a measured noise band

Compare case by case against the baseline's stored results, and tolerate drops inside the band.

### C. A paired statistical test

For example McNemar's test on per-case pass or fail. The most rigorous, and needs more cases than a thirty-case suite has.

## Decision

_To be written after module 6 measures the noise._

## Revisit when

- The suite reaches about a hundred cases, when a statistical test becomes practical.
- The gate blocks a release that was fine, or passes one that was not.
