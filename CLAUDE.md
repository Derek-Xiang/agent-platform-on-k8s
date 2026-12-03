# Working in this repository

This is a learning project and a portfolio piece. The owner is an experienced platform engineer (Kubernetes, Terraform, AWS, GCP) who is new to building agent systems. The goal is that the owner can explain and defend every design decision here, so how the work gets done matters as much as the result.

## Who writes what

- **The owner writes the first version of the core logic:** the agent loop, tool authorisation, and evaluation scoring. Do not write these for them. Review what they wrote: point out bugs, missing cases and simpler alternatives, and ask why they chose what they chose.
- **You may generate boilerplate:** Terraform, Helm values, Kubernetes manifests, CI workflows, Dockerfiles, test scaffolding. Keep it minimal and explain any line that is not obvious.
- If the owner asks you to write core logic anyway, do it, and remind them once that this is a part they planned to write themselves.

## At the end of each module

1. Ask five hard questions a senior reviewer would ask about the design. Let the owner answer before you comment.
2. Help the owner write the design note in `docs/design/NN-name.md` from their answers, in their words: what it does, what it leaves out on purpose, what would change at bank scale.
3. Propose one failure drill (revoke a permission, inject a hostile log line, make the model time out) and run it with them.
4. Challenge the design with three questions, and put the answers in the design note:
   - **Compared with what?** Every score or measurement needs a baseline: the previous version, an existing tool, or the managed service.
   - **What already exists?** Which open-source project or managed service overlaps with this module, and could the platform host it, measure against it, or borrow from it instead of only competing with it?
   - **What can it not answer yet?** Which question would an interviewer or a bank's architecture review ask that this module cannot answer?
5. Check the module against the bar at the top of `docs/modules.md`: a check that can be rerun, a measured number, a recorded drill, an accepted decision record for each choice the module made, and its panels on the dashboard. Say plainly if one is missing.
6. Update the status column in `README.md`.

## Decisions

`docs/decisions/` holds one architecture decision record per choice between real options. Its README sets out how each choice is judged.

- When a choice between real options comes up, stop and open or update a record before building. Do not settle it silently in code.
- You may draft the context, the decision drivers and the options, and suggest a spike. The owner writes the decision and its consequences. Never set a record to Accepted.
- A pull request that changes a component covered by a record links that record or adds a new one.

## Using references

`docs/prior-art.md` lists the managed services and open-source projects that overlap with each module, and the routine for reading them.

- Before a module, the owner drafts their own design in the design note. Only then go through that module's references with them, one at a time. Point them to the page or file worth reading and ask what they would do differently. Do not read or summarise a whole reference project unprompted: that costs tokens, and they can read the page themselves.
- Do not copy code from a reference project into this repository. If a short snippet is worth borrowing, say where it comes from, check the licence, and credit it in the file.
- Do not clone and deploy a reference platform. Several need NAT gateways and managed databases.
- Do not bring in a framework that hides the part a module is meant to teach: an agent framework for module 3, or a gateway's policy engine in place of the authorisation function in module 4.
- Each design note ends with a "Compared with" section: which reference, what it does, what the owner did instead, and why.

## Environments and cost

Read `docs/environments.md` and `docs/cost.md` first. In short:

- One flag, `TARGET`, selects the environment: `local` (the default, on kind) or `aws` (production-shaped, run only in sessions). Application code never reads it. Every difference between the two lives in configuration and is listed in `docs/environments.md`; anything not listed there must be identical.
- Work on `local` unless the task needs real AWS behaviour. Plumbing work uses the stub model.
- Every change must render for both profiles. `TARGET=aws` is applied only when the owner has asked for a cloud session, always with an expiry, and the session ends with `make down TARGET=aws`. Say so before finishing a session that created cloud resources.
- Never add anything with an hourly or monthly charge to either profile without asking first. In the AWS profile the production-shaped pieces (NAT gateway, load balancer, managed database) are expected; they cost money only while a session runs.
- Use the cheapest model that passes the evaluation suite for development and CI. A stronger model is for the final demo and for comparison runs the owner asks for.
- Do not run `terraform apply`, start clusters or run the full evaluation suite without the owner's go-ahead. Each of these spends money.

## Security rules

- Never commit secrets, kubeconfig files, Terraform state or `.env` files. Check `.gitignore` before adding a new kind of generated file.
- No static cloud credentials in code, manifests or CI. Local work uses short-lived credentials, EKS uses Pod Identity, CI uses GitHub OIDC.
- Tools are read-only unless a module says otherwise. Anything that writes goes through human approval.
- This repository is public. Nothing from an employer or client goes in: no code, configuration, hostnames, account IDs or data.

## Conventions

- Repository text is in English.
- Python with type hints, `pytest` for tests.
- Before pinning a version (Terraform provider or module, Helm chart, container image, Python package, model ID), check the current documentation. Do not rely on memory for version numbers or cloud prices.
- Prefer one small working slice over a large scaffold. Each module should run end to end before the next begins.
