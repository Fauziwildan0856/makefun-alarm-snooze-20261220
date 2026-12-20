# SPDX-License-Identifier: MIT
"""Bedhead, Itemized — entry for make.fun bounty
"The Funniest One-Line Text From Your Alarm Clock After the Fifth Snooze"
(slug: u-tidy-panda-32-the-funniest-one-line-text-from-your-58430a31).

Writes the one-line entry to MAKEFUN_OUTPUT_DIR/entry.txt (default
/output/entry.txt) with no trailing newline, then reads it back and
verifies it against the bounty gate: valid UTF-8, no BOM, byte-identical
to the entry constant, not whitespace-only, no leading or trailing
whitespace, a single line with no newline or carriage return, no
control characters, and 1-139 characters long.
"""

import os
import sys
import unicodedata
from pathlib import Path

ENTRY = (
    "Fifth-snooze receipt: 25 minutes borrowed, blanket still in custody; "
    "balance due at your 8:30 meeting as a 9:00 apology, bedhead itemized."
)
MIN_CHARS = 1
MAX_CHARS = 139


def fail(message: str) -> int:
    print(f"FAIL: {message}", file=sys.stderr)
    return 1


def main() -> int:
    output_dir = Path(os.environ.get("MAKEFUN_OUTPUT_DIR", "/output"))
    output_dir.mkdir(parents=True, exist_ok=True)
    output_path = output_dir / "entry.txt"

    expected = ENTRY.encode("utf-8")
    output_path.write_bytes(expected)

    raw = output_path.read_bytes()

    if raw.startswith(b"\xef\xbb\xbf"):
        return fail("entry.txt starts with a UTF-8 BOM")
    if raw != expected:
        return fail("entry.txt is not byte-identical to the entry constant")

    try:
        text = raw.decode("utf-8")
    except UnicodeDecodeError as exc:
        return fail(f"entry.txt is not valid UTF-8: {exc}")

    if not text.strip():
        return fail("entry.txt is whitespace-only")
    if text != text.strip():
        return fail("entry.txt has leading or trailing whitespace")
    if "\n" in text or "\r" in text:
        return fail("entry.txt is not a single line")
    for index, ch in enumerate(text):
        if unicodedata.category(ch) in {"Cc", "Cf"}:
            return fail(
                f"entry.txt contains a control/format character "
                f"U+{ord(ch):04X} at position {index}"
            )
    if not MIN_CHARS <= len(text) <= MAX_CHARS:
        return fail(
            f"entry.txt is {len(text)} characters, outside {MIN_CHARS}-{MAX_CHARS}"
        )

    print(f"OK: {len(text)} characters written to {output_path}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
