### Added

- **`dokimi tasks run --max-usd-per-cell X` caps each paid solve** — every `docker-claude*` arm passes `--max-budget-usd X` to `claude -p`, which stops after the call that crosses it and the cell is scored as a miss with `metrics.terminal_reason: budget_exhausted`. Model-free harnesses (`docker-oracle`, `docker-probe`, ...) ignore it; a model-backed harness it cannot cap (`claude-code`, `codex`, `terminal-bench:<agent>`) is refused before any cell runs. Without the flag nothing changes.
