"""Tests for the environment flag in the Makefile (ADR 0008).

make only runs in refusal or dry-run mode here: no cluster is created and
nothing in AWS is touched.
"""

import subprocess
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parent.parent


def make(*args: str) -> subprocess.CompletedProcess[str]:
    return subprocess.run(
        ["make", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
        check=False,
    )


def test_aws_without_ttl_is_refused() -> None:
    result = make("up", "TARGET=aws")
    assert result.returncode != 0
    assert "needs an expiry" in result.stderr


@pytest.mark.parametrize("ttl", ["forever", "0h", "4", "4d", "-1h", "1.5h", "4h; ls"])
def test_aws_with_an_invalid_ttl_is_refused(ttl: str) -> None:
    result = make("up", "TARGET=aws", f"TTL={ttl}")
    assert result.returncode != 0
    assert "needs an expiry" in result.stderr


def test_aws_with_a_valid_ttl_passes_the_expiry_check() -> None:
    result = make("up", "TARGET=aws", "TTL=4h")
    assert "needs an expiry" not in result.stderr


@pytest.mark.parametrize("target", ["prod", "local aws", ""])
def test_unknown_target_is_rejected(target: str) -> None:
    result = make("up", f"TARGET={target}")
    assert result.returncode != 0
    assert "TARGET must be" in result.stderr


def test_unknown_component_is_rejected() -> None:
    result = make("up", "TARGET=aws", "TTL=4h", "WITH=redis")
    assert result.returncode != 0
    assert "WITH accepts only" in result.stderr


def test_local_is_the_default_and_never_calls_the_cloud() -> None:
    result = make("-n", "up")
    assert result.returncode == 0
    assert "kind create cluster" in result.stdout
    for word in ("aws", "terraform"):
        assert word not in result.stdout.lower()
