<!--
Copyright (C) 2026 Intel Corporation
SPDX-License-Identifier: Apache-2.0
-->

# Scored external catalog run

The external catalog smoke test in `agent-quality.yml` runs one task of the pinned
uxlfoundation/skills catalog (`onetbb-histogram-local-aggregation`) through `docker-oracle` and
`docker-probe`: no model, no key. `.github/workflows/harbor-scored.yml` is its paid half: the same
task, at the same catalog commit, through `docker-claude` (no skill) and
`docker-claude-skill:<catalog>/skills/uxl-onetbb` (with the skill), with `docker-claude` as the
baseline. It is advisory: the result is the `harbor-scored` commit status on the tested head, not a
required check.

## When it runs

- After an `agent-quality` run ends green and uploaded `external-catalog-smoke-runs`, that is, when
  the smoke task ran (a docs-only change skips both). It runs the head that run tested.
- It starts on `workflow_run`, so GitHub takes this file from the default branch, and the job with
  the key gets the secret on a pull request from a fork too. The `plan` job, with no secret, sets
  the status to `pending`.
- A pull request's run waits for a reviewer of the `harbor-scored` environment: the head's code
  runs next to the key, so a reviewer approves only a diff they have read. A push to the default
  branch uses `harbor-scored-main`, which needs no reviewer.
- GitHub-hosted `ubuntu-latest` only: fork code runs on the self-hosted `dokimi-ec2` runners, so no
  key goes there.

## Cost

Each solve is capped by `tasks run --max-usd-per-cell` (default here $0.50; Claude Code stops after
the call that crosses it). Two solves per run. On 2026-12-15 with
`us.anthropic.claude-haiku-4-5-20251001-v1:0` both arms passed, for $0.068 (no skill) and $0.054
(skill).

## Settings

Per environment (`harbor-scored`, `harbor-scored-main`): the secret `AWS_BEARER_TOKEN_BEDROCK`,
the Bedrock key of the account that pays. Repository variables: `AWS_REGION`,
`HARBOR_SCORED_MODEL` (a Bedrock model id) and, optionally, `HARBOR_SCORED_MAX_USD_PER_CELL`.
Without the key, the region or the model, the run is skipped and the status says so. Nothing is
committed: no key or model string is in the repository.
