"""Validate Windows batch launchers (`.bat` / `.cmd`).

Checks encoding, line endings, structure and labels:

* UTF-8 without BOM, CRLF-only line endings, final CRLF, no tabs,
  no trailing whitespace, and the 8191-byte command-line limit per line.
* First command must be `@echo off`.
* `goto`/`call :label` targets must exist and `:label` definitions must be
  unique.
"""

from __future__ import annotations

import re
import sys
from pathlib import Path

MAX_LINE = 8191
GOTO_RE = re.compile(r"^\s*(?:goto|call)\s+:?([A-Za-z0-9_]+)\s*$", re.IGNORECASE)
LABEL_RE = re.compile(r"^\s*:([A-Za-z0-9_]+)\s*$")
BUILTIN_TARGETS = frozenset({"eof"})


def line_errors(path: Path, lines: list[str]) -> tuple[list[str], list[str], list[tuple[int, str]]]:
    """Validate each batch line and collect labels and goto references."""
    errors: list[str] = []
    labels: list[str] = []
    references: list[tuple[int, str]] = []
    for number, line in enumerate(lines, 1):
        if len(line.encode("utf-8")) > MAX_LINE:
            errors.append(f"{path}:{number}: line exceeds {MAX_LINE} bytes")
        if "\t" in line:
            errors.append(f"{path}:{number}: tab character is forbidden")
        if line.endswith(" "):
            errors.append(f"{path}:{number}: trailing whitespace")
        label = LABEL_RE.match(line)
        if label:
            labels.append(label.group(1).lower())
        goto = GOTO_RE.match(line)
        if goto:
            references.append((number, goto.group(1).lower()))
    return errors, labels, references


def label_errors(
    path: Path,
    labels: list[str],
    references: list[tuple[int, str]],
) -> list[str]:
    """Validate label uniqueness and goto targets."""
    errors = [
        f"{path}: duplicate label :{name}"
        for name in sorted({label for label in labels if labels.count(label) > 1})
    ]
    known = set(labels) | BUILTIN_TARGETS
    errors.extend(
        f"{path}:{number}: goto target :{target} is not defined"
        for number, target in references
        if target not in known
    )
    return errors


def check_file(path: Path) -> list[str]:
    """Return batch-file policy violations for one file."""
    raw = path.read_bytes()
    errors: list[str] = []
    if raw.startswith(b"\xef\xbb\xbf"):
        errors.append(f"{path}: BOM is forbidden (cmd.exe does not strip it)")
    if b"\x00" in raw:
        errors.append(f"{path}: NUL byte in batch file")
    if re.search(rb"\r(?!\n)", raw) or not raw.endswith(b"\r\n"):
        errors.append(f"{path}: must use CRLF line endings and end with CRLF")
    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return [*errors, f"{path}: not valid UTF-8: {exc}"]
    lines = text.split("\r\n")[:-1]
    first_content = next((line.strip() for line in lines if line.strip()), "")
    if first_content.lower() != "@echo off":
        errors.append(f"{path}: first command must be '@echo off'")
    line_issues, labels, references = line_errors(path, lines)
    errors.extend(line_issues)
    errors.extend(label_errors(path, labels, references))
    return errors


def main(argv: list[str]) -> int:
    """Check every given batch file and fail on violations."""
    errors: list[str] = []
    for raw in argv:
        path = Path(raw)
        if path.is_file():
            errors.extend(check_file(path))
    if errors:
        for error in errors:
            print(error, file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
