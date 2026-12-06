#!/usr/bin/env python3
"""Renumber N-codes in a Fanuc-style NC text file (text rewrite only)."""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

# Leading N-word: N123 or N0123 at start of code portion (after optional spaces)
N_WORD = re.compile(r"^(\s*)N0*\d+\b", re.IGNORECASE)
COMMENT_PAREN = re.compile(r"\([^)]*\)")
COMMENT_SEMI = re.compile(r";.*$")


def strip_comments_from_line(line: str) -> str:
    """Remove (...) and ;... comments for deciding if a line is code-only empty."""
    no_paren = COMMENT_PAREN.sub("", line)
    no_semi = COMMENT_SEMI.sub("", no_paren)
    return no_semi


def renumber_text(
    text: str,
    start: int = 10,
    increment: int = 10,
    strip_comments: bool = False,
    skip_blank: bool = True,
) -> str:
    """
    Rewrite N-codes on non-empty code lines. Does not validate G-code.

    Lines that become empty after optional comment stripping are left as-is
    (or omitted from renumbering). Existing N-words at the start of a line
    are replaced; if absent, an N-word is prepended to code lines.
    """
    if increment == 0:
        raise ValueError("increment must be non-zero")
    if start < 0:
        raise ValueError("start must be non-negative")

    out_lines = []
    n = start
    for raw in text.splitlines():
        line = raw
        if strip_comments:
            # strip ; comments and (...) for output
            line = COMMENT_SEMI.sub("", line)
            line = COMMENT_PAREN.sub("", line)
            # tidy leftover spaces
            line = re.sub(r"[ \t]{2,}", " ", line).rstrip()

        code = strip_comments_from_line(line) if not strip_comments else line
        if skip_blank and not code.strip():
            out_lines.append(line.rstrip("\n"))
            continue

        # Only renumber lines that still have code content
        if not code.strip():
            out_lines.append(line.rstrip("\n"))
            continue

        n_str = f"N{n}"
        if N_WORD.match(line):
            new_line = N_WORD.sub(rf"\1{n_str}", line, count=1)
        else:
            # prepend N-code after leading whitespace
            m = re.match(r"^(\s*)(.*)$", line)
            assert m is not None
            new_line = f"{m.group(1)}{n_str} {m.group(2)}" if m.group(2) else f"{m.group(1)}{n_str}"
        out_lines.append(new_line.rstrip("\n"))
        n += increment

    # Preserve trailing newline if original had one
    body = "\n".join(out_lines)
    if text.endswith("\n"):
        body += "\n"
    return body


def build_parser() -> argparse.ArgumentParser:
    p = argparse.ArgumentParser(
        prog="nc-renumber",
        description=(
            "Renumber N-codes in a Fanuc-style NC text file. "
            "Does not validate or make a program machine-ready."
        ),
    )
    p.add_argument("input", help="Input .nc / .nc.txt path")
    p.add_argument(
        "-o",
        "--output",
        help="Output path (default: stdout)",
    )
    p.add_argument("--start", type=int, default=10, help="First N number (default 10)")
    p.add_argument(
        "--increment",
        type=int,
        default=10,
        help="N increment (default 10)",
    )
    p.add_argument(
        "--strip-comments",
        action="store_true",
        help="Remove (...) and ;... comments while renumbering",
    )
    return p


def main(argv: list[str] | None = None) -> int:
    parser = build_parser()
    args = parser.parse_args(argv)
    try:
        path = Path(args.input)
        text = path.read_text(encoding="utf-8", errors="replace")
        out = renumber_text(
            text,
            start=args.start,
            increment=args.increment,
            strip_comments=args.strip_comments,
        )
        if args.output:
            Path(args.output).write_text(out, encoding="utf-8")
            print(f"wrote {args.output}", file=sys.stderr)
        else:
            sys.stdout.write(out)
    except (OSError, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
