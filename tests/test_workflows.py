"""Guards for the CI layout (ADR 0011).

A ruleset requires only the ci-ok job, so a job left out of its "needs" would
never block a merge. The workflow files are read as text, which avoids a YAML
dependency.
"""

import re
from pathlib import Path

WORKFLOWS = Path(__file__).resolve().parent.parent / ".github" / "workflows"
CI = (WORKFLOWS / "ci.yml").read_text()
JOBS = CI.split("\njobs:\n", 1)[1]


def job_block(name: str) -> str:
    """Return the indented body of one job in ci.yml."""
    match = re.search(rf"^  {name}:\n((?:(?:    .*)?\n)+)", JOBS, flags=re.MULTILINE)
    assert match, f"no job called {name}"
    return match.group(1)


def test_the_gate_waits_for_every_other_job() -> None:
    jobs = set(re.findall(r"^  ([a-z0-9_-]+):$", JOBS, flags=re.MULTILINE))
    needs = re.search(r"^    needs: \[(.+)\]$", job_block("ci-ok"), flags=re.MULTILINE)
    assert needs
    assert {name.strip() for name in needs.group(1).split(",")} == jobs - {"ci-ok"}


def test_the_gate_runs_and_fails_when_an_earlier_job_did_not_succeed() -> None:
    gate = job_block("ci-ok")
    assert re.search(r"^    if: always\(\)", gate, flags=re.MULTILINE)
    for result in ("failure", "cancelled", "skipped"):
        assert f"contains(needs.*.result, '{result}')" in gate
    assert "run: exit 1" in gate


def test_every_reusable_workflow_is_called_by_ci() -> None:
    reusable = [
        path.name
        for path in WORKFLOWS.glob("*.yml")
        if "\n  workflow_call:" in path.read_text()
    ]
    assert reusable
    for name in reusable:
        assert f"uses: ./.github/workflows/{name}" in CI
