"""Command line: read a message, print its unsubscribe options and problems as JSON."""

from __future__ import annotations

import argparse
import json
import os
import sys
from collections.abc import Sequence
from email.message import Message
from email.parser import BytesHeaderParser
from email.policy import compat32
from typing import NoReturn, Protocol, TextIO

from ._audit import audit
from ._choose import actions
from ._header import parse_header
from ._oneclick import is_one_click


def _fields(message: Message, name: str) -> list[str]:
    # compat32 keeps the raw field body, folding and encoded words included.
    return [str(value) for value in message.get_all(name) or []]


def report(raw: bytes, *, dkim_verified: bool = False) -> dict[str, object]:
    """The JSON-ready summary of the unsubscribe fields in a raw message or header block."""
    message = BytesHeaderParser(policy=compat32).parsebytes(raw)
    fields = _fields(message, "List-Unsubscribe")
    posts = _fields(message, "List-Unsubscribe-Post")
    header = parse_header(fields[0]) if fields else None
    post = posts[0] if posts else None
    found = actions(header, post, dkim_verified=dkim_verified) if header else []
    problems = audit(fields, posts, dkim_signatures=_fields(message, "DKIM-Signature"))
    return {
        "uris": list(header.uris) if header else [],
        "comments": list(header.comments) if header else [],
        "one_click": post is not None and is_one_click(post),
        "actions": [{"kind": action.kind, "uri": action.uri} for action in found],
        "problems": [{"code": p.code, "message": p.message} for p in problems],
    }


def _discard_at_shutdown(stream: TextIO | None) -> None:
    # A failed buffered flush may retry at interpreter shutdown. Keep other descriptors intact.
    if stream is None:
        return
    try:
        fd = stream.fileno()
        with open(os.devnull, "wb", buffering=0) as sink:
            os.dup2(sink.fileno(), fd)
    except (OSError, ValueError):
        pass


def _diagnose(reason: str) -> None:
    stderr = sys.stderr
    if stderr is None:
        return
    try:
        print(f"listunsub: {reason}", file=stderr, flush=True)
    except (OSError, ValueError):
        _discard_at_shutdown(stderr)


class _Writable(Protocol):
    def write(self, text: str, /) -> object: ...


class _Parser(argparse.ArgumentParser):
    def print_help(self, file: _Writable | None = None) -> None:
        if file is not None:
            super().print_help(file)
            return
        stream = sys.stdout
        try:
            if stream is None:
                raise OSError("no output stream")
            stream.write(self.format_help())
            stream.flush()
        except (OSError, ValueError):
            _discard_at_shutdown(stream)
            _diagnose("cannot write help")
            self.exit(2)

    def error(self, message: str) -> NoReturn:
        _diagnose("invalid command-line arguments; see --help")
        self.exit(2)


def main(argv: Sequence[str] | None = None) -> int:
    """Run the command line; return 0 when the audit is clean, 1 when not, 2 on an I/O failure."""
    parser = _Parser(
        prog="listunsub",
        description="Show the List-Unsubscribe options of an email message as JSON.",
    )
    parser.add_argument("file", nargs="?", help="message file (default: standard input)")
    parser.add_argument(
        "--dkim-verified",
        action="store_true",
        help="a verified DKIM signature covers both unsubscribe fields",
    )
    args = parser.parse_args(argv)
    try:
        if args.file is None:
            if sys.stdin is None:
                raise OSError("no input stream")
            raw = sys.stdin.buffer.read()
        else:
            with open(args.file, "rb") as handle:
                raw = handle.read()
    except (OSError, ValueError):
        _diagnose("cannot read the message")
        return 2
    result = report(raw, dkim_verified=args.dkim_verified)
    # Write UTF-8 bytes: the console or pipe encoding may not hold every decoded comment.
    stdout = sys.stdout
    try:
        if stdout is None:
            raise OSError("no output stream")
        stdout.flush()
        stdout.buffer.write(json.dumps(result, indent=2, ensure_ascii=False).encode() + b"\n")
        stdout.buffer.flush()
    except (OSError, ValueError):
        _discard_at_shutdown(stdout)
        _diagnose("cannot write the report")
        return 2
    return 1 if result["problems"] else 0
