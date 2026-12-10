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


@pytest.mark.parametrize("unbuffered", [False, True])
@pytest.mark.parametrize("target_kind", ["closed pipe", "full device"])
def test_help_on_unavailable_output(unbuffered: bool, target_kind: str) -> None:
    if target_kind == "closed pipe":
        read_fd, write_fd = os.pipe()
        os.close(read_fd)
    else:
        if not Path("/dev/full").exists():
            pytest.skip("requires /dev/full")
        write_fd = os.open("/dev/full", os.O_WRONLY)
    flags = ["-u"] if unbuffered else []
    with os.fdopen(write_fd, "wb") as target:
        result = subprocess.run(
            [sys.executable, *flags, "-m", "listunsub", "--help"],
            stdout=target,
            stderr=subprocess.PIPE,
            env=_environment(),
            check=False,
            timeout=10,
        )
    assert result.returncode == 2
    assert result.stderr.splitlines() == [b"listunsub: cannot write help"]


@pytest.mark.parametrize(
    ("stream", "arg", "error"),
    [
        ("stdout", "--help", b"listunsub: cannot write help"),
        ("stderr", "--invalid-option", b""),
    ],
)
def test_missing_stream_does_not_redirect(stream: str, arg: str, error: bytes) -> None:
    result = subprocess.run(
        [
            sys.executable,
            "-c",
            "import sys; from listunsub._cli import main; "
            f"sys.{stream} = None; raise SystemExit(main([sys.argv[1]]))",
            arg,
        ],
        capture_output=True,
        env=_environment(),
        check=False,
        timeout=10,
    )
    assert result.returncode == 2
    assert result.stdout == b""
    assert result.stderr.splitlines() == ([error] if error else [])


def test_help_and_usage_keep_streams_separate() -> None:
    for arg, status in (("--help", 0), ("--unexpected-argument", 2)):
        result = subprocess.run(
            [sys.executable, "-m", "listunsub", arg],
            capture_output=True,
            env=_environment(),
            check=False,
            timeout=10,
        )
        assert result.returncode == status
        if status == 0:
            assert b"usage:" in result.stdout and result.stderr == b""
        else:
            assert result.stdout == b""
            assert result.stderr.splitlines() == [
                b"listunsub: invalid command-line arguments; see --help"
            ]
