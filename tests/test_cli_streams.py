"""Exercise the CLI against real failed output streams in child processes."""

from __future__ import annotations

import os
import subprocess
import sys
from pathlib import Path

import pytest

MESSAGE = b"List-Unsubscribe: <mailto:fixture@example.test>\r\n\r\n"
ROOT = Path(__file__).resolve().parents[1]
DIAGNOSTIC = b"listunsub: cannot write the report"


def _environment() -> dict[str, str]:
    return dict(os.environ, PYTHONPATH=str(ROOT / "src"))


@pytest.mark.parametrize("broken_stderr", [False, True])
def test_stdout_pipe_without_reader(tmp_path: Path, broken_stderr: bool) -> None:
    report = tmp_path / "report.eml"
    report.write_bytes(MESSAGE)
    read_fd, write_fd = os.pipe()
    os.close(read_fd)
    with os.fdopen(write_fd, "wb") as target:
        result = subprocess.run(
            [sys.executable, "-m", "listunsub", str(report)],
            stdout=target,
            stderr=target if broken_stderr else subprocess.PIPE,
            env=_environment(),
            check=False,
            timeout=10,
        )
    assert result.returncode == 2
    if not broken_stderr:
        assert result.stderr.splitlines() == [DIAGNOSTIC]


def test_stdout_absent_and_stderr_usable() -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; from listunsub._cli import main; "
            "sys.stdout = None; raise SystemExit(main([]))",
        ],
        input=MESSAGE,
        capture_output=True,
        env=_environment(),
        check=False,
        timeout=10,
    )
    assert result.returncode == 2
    assert result.stdout == b"" and result.stderr.splitlines() == [DIAGNOSTIC]


@pytest.mark.skipif(not Path("/dev/full").exists(), reason="requires /dev/full")
def test_stdout_filesystem_full(tmp_path: Path) -> None:
    report = tmp_path / "report.eml"
    report.write_bytes(MESSAGE)
    with open("/dev/full", "wb") as target:
        result = subprocess.run(
            [sys.executable, "-m", "listunsub", str(report)],
            stdout=target,
            stderr=subprocess.PIPE,
            env=_environment(),
            check=False,
            timeout=10,
        )
    assert result.returncode == 2
    assert result.stderr.splitlines() == [DIAGNOSTIC]
