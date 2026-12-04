# 0010. Which secret scanner guards pull requests

- **Status:** Open
- **Date:** 2026-12-04
- **Module:** 0
- **Door:** two-way (one CI job to replace)

## Context

The repository is public, so a pushed secret is a leaked secret. Module 0 requires that a pull request with a planted fake secret is blocked, which needs a check in the pipeline.

## Decision drivers

1. **Fit.** A planted fake secret fails a required check.
2. **Maturity.** Maintained, and known to a reviewer.
3. **Security.** A small, pinned download; found values are not sent elsewhere.
4. **Enterprise fit.** A licence a bank accepts.

## Options considered

Versions and notes checked on 4 December 2026.

### A. Gitleaks, run as a binary in a CI job

MIT. Widely used. Latest release v8.30.1 (21 March 2026). Its [README](https://github.com/gitleaks/gitleaks) says it is feature complete, will get security patches only, and that its author now works on Betterleaks.

### B. Betterleaks

MIT. From the author of Gitleaks, actively developed. Latest release v1.10.1 (12 November 2026). The project dates from February 2026.

### C. TruffleHog

AGPL-3.0. Mature and actively developed (v3.100.1, 23 November 2026). Can check a found credential against its provider, which means sending it there. A larger download.

### D. GitHub secret scanning and push protection only

The managed option, free for public repositories. Stops known provider patterns at push time, but it is not a check in this pipeline, and a made-up value may match no pattern. It can run alongside A, B or C.

## Evidence

Gitleaks 8.30.1 on 4 December 2026, in a throwaway repository with random fake values: it caught an AWS access key ID, a GitHub token and an RSA private key, and exited with code 1. It missed a weak password assigned to a variable. The three commits of this repository showed no findings. B, C and D have not been tried.

The pipeline currently runs option A; this record stays open until the owner decides.

## Decision

_To be written by the owner._

## Consequences

_To be written by the owner._

- **Better:**
- **Worse:**
- **At bank scale:**

## Revisit when

_To be written by the owner._
