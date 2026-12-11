# aigw-mcp-native-guardrails

<One or two sentences: what happens, on which versions, and why it matters.>

> **Disclaimer:** Personal test notes. Not an official <vendor> statement, and no support. Behavior may change in later releases.

## How to recognize it

## Workaround

<!-- Or "None known." A workaround article puts its steps here and lists the limitation's ID in `related`. -->

## Re-run

<!-- For a person or a basic agent, no code changes. Say how long it takes and what it changes. -->

1. Prerequisites: <tools, access>.
2. `cp repro/env.example repro/env` and fill it in.
3. `repro/run.sh check` (read-only preflight).
4. `repro/run.sh all` (or one scenario from `repro/run.sh list`).
5. Read `repro/results/<date>-<scenario>/summary.txt`. `PASS`: matches Findings. `CHANGED`: behavior differs from Findings; <what that means here>. `ERROR`: the run broke; fix the environment, not the scripts.

## Findings

Tested YYYY-MM-DD against <component> <version>. Behavior may change in later releases.

## License

MIT; see [LICENSE](LICENSE).
