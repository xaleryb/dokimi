# Copyright (C) 2026 Intel Corporation
# SPDX-License-Identifier: Apache-2.0

"""``tasks run --max-usd-per-cell``: each docker-claude* solve gets ``--max-budget-usd``; an uncappable paid harness is refused."""

from __future__ import annotations

import pytest

from dokimi.harnesses import TaskSuiteRunner, load_task
from test_docker_solver_harness import _CLAUDE_JSON, _fixture_task, _hermetic, _pipeline  # noqa: F401 (autouse)


@pytest.mark.parametrize("arm", ["docker-claude", "docker-claude-host", "docker-claude-skill:{skill}"])
def test_max_usd_per_cell_reaches_the_claude_argv_of_each_solve(tmp_path, arm):
    skill = tmp_path / "s"
    skill.mkdir()
    (skill / "SKILL.md").write_text("---\nname: s\ndescription: d\n---\nbody\n", encoding="utf-8")
    task = load_task(_fixture_task(tmp_path))
    cli = _pipeline(reward=1.0, usage_json=_CLAUDE_JSON)
    suite = TaskSuiteRunner(tasks=[task], harnesses=[arm.format(skill=skill)], max_usd_per_cell=0.5, runner=cli)
    suite._create(suite.harnesses[0]).run(task, model="haiku", output_dir=tmp_path / "out")
    (solve,) = cli.solver_calls()
    claude = solve.argv[next(i for i, a in enumerate(solve.argv) if a.endswith("claude")):]
    assert claude[claude.index("--max-budget-usd") + 1] == "0.5"


def test_max_usd_per_cell_is_refused_for_a_paid_harness_it_cannot_cap(tmp_path):
    task = load_task(_fixture_task(tmp_path))
    with pytest.raises(ValueError, match="claude-code would run uncapped"):
        TaskSuiteRunner(tasks=[task], harnesses=["docker-oracle", "claude-code"], max_usd_per_cell=0.5).validate_harnesses()
    TaskSuiteRunner(tasks=[task], harnesses=["docker-oracle", "docker-probe"], max_usd_per_cell=0.5).validate_harnesses()
    uncapped = TaskSuiteRunner(tasks=[task], harnesses=["docker-claude"])._create("docker-claude")
    assert "--max-budget-usd" not in uncapped._claude_args(task, None, None, None, tmp_path)
