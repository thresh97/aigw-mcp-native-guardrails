# AGENTS.md

Guidance for coding agents running or changing this repo. Read README.md first.

## What running this touches

<!-- Everything the code or the README's steps create or change, and where: cloud resources (and what's exposed
publicly), Kubernetes objects, tenant objects (guardrails, keys, integrations), shared infrastructure that needs an
operator's go-ahead, where state and secrets end up. -->

## Rules

- **Secrets.** Never print, log or commit tokens, API keys, client secrets or JWTs. When inspecting JSON from a CLI
  or API that may carry secrets, select known-safe fields (`jq '{id, name}'`, or `jq 'keys'` first); don't rely on
  deleting the field names you expect.
- **Tenant data stays out of git.** Keep deployment facts in gitignored files. Don't add tenant or account IDs, URLs
  of your deployment, real IPs or customer names to tracked files; use placeholders (`<gateway>`, `<workspace uuid>`).
- **Only touch what you created.** Never delete objects you didn't create; others may share the tenant.
- **Report what you observe.** A result counts only if a log or response shows it. If a claim comes from docs or code
  reading rather than a run, say so.

## Cleanup (always finish with this)

<!-- Ordered steps that undo everything above. -->

## Changing the code

<!-- Language and dependency constraints, files that must change together, how to run the tests. -->
