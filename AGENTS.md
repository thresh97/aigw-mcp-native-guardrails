# AGENTS.md

Guidance for coding agents running or changing this repo. Read README.md first.

## What running this touches

- `repro/run.sh` works in one AI Gateway workspace (`WS_ID`) of one SCM tenant (`AIRS_TENANT`), through `airs-cli` and the gateway admin and data-plane APIs. Per scenario it creates, and deletes on exit:
  - a workspace service API key with scope `mcp.invoke` (key file `0600` under `STATE_DIR`, deleted on exit),
  - one to three MCP integrations named `kbp-<run id>-<tag>`, granted to the workspace, on the upstream `UPSTREAM_URL` (default: the public DeepWiki MCP server; the probes send it a repository name),
  - one workspace guardrail `kbp-<run id>-airs` with the AIRS check on `PROFILE_NAME`.
- Each blocked or allowed probe is an AIRS scan in the tenant (app name `kbp-mcp-native`).
- `workspace-default` changes **shared state**: while it runs, the guardrail is the workspace's default MCP input guardrail and applies to every MCP server in the workspace. It saves the previous defaults and restores them on exit. It needs `--yes`.
- On a hybrid gateway (`GATEWAY_KIND=hybrid`) the scripts also re-save the test integrations (same `configurations`), which makes the gateway drop its cached data for those servers only.
- The SCM token is cached in `STATE_DIR/token` (`0600`, about 10 minutes).

## Rules

- **Secrets.** Never print, log or commit tokens, API keys, client secrets or JWTs. When inspecting JSON from a CLI or API that may carry secrets, select known-safe fields (`jq '{id, name}'`, or `jq 'keys'` first); don't rely on deleting the field names you expect.
- **Tenant data stays out of git.** Keep deployment facts in `repro/env` (gitignored). Don't add tenant or account IDs, URLs of your deployment, workspace names or customer names to tracked files; use placeholders (`<workspace uuid>`).
- **Only touch what you created.** Never delete objects you didn't create; others may share the tenant. Cleanup anchors on the exact IDs a run created; a stale `kbp-` object from a crashed run can be removed by name once you've confirmed it's older than a day.
- **Report what you observe.** A result counts only if a log or response shows it. If a claim comes from docs or code reading rather than a run, say so.

## Cleanup (always finish with this)

The scripts clean up on exit, including on failure. After an interrupted run:

1. Restore the workspace defaults if `workspace-default` was interrupted: `airs-cli gateway workspaces update <ws> --force --defaults '<the "defaults before" line from run.log>'`.
2. Delete the run's guardrail, integrations and key: `airs-cli gateway guardrails delete <id> --force`, `airs-cli gateway mcp integrations delete <id> --force`, `airs-cli gateway api-keys service delete <id> --force` (IDs are in `run.log`).
3. Remove leftover key files: `rm -f "$STATE_DIR"/kbp-*-key`.

## Changing the code

- Bash, `curl`, `jq` and `airs-cli` only. Keep the framework sections of `repro/run.sh` as they are; add scenarios in the article-specific part, each with a `describe_` line saying what it changes.
- `PUT /ai_gw/v2/guardrails/<id>/mcp-servers` replaces the whole mapping set: a scenario must always send the complete set it wants.
- `airs-cli gateway guardrails get` fails on 9.1.0 (`AISEC_RESPONSE_VALIDATION`); read guardrails through the API (`api GET /v2/guardrails/<id>`).
- Expectations in `expect` lines come from the README's Findings; change both together.
