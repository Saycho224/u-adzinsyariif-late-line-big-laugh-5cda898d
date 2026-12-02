#!/usr/bin/env python3
"""Late Line, Big Laugh — entry program.

Writes one short line excusing a late arrival to
$MAKEFUN_OUTPUT_DIR/entry.txt (default /output/entry.txt).

Gate (kit RULES.txt / competition.yaml): the file must be UTF-8 text of
1 to 140 characters, not only white space, a single line.

Python 3 standard library only. No network access.
"""

import hashlib
import os
import sys

ENTRY = (
    "My calendar moved the meeting to 9 a.m., then moved it back, "
    "then apologised \u2014 I arrived in the middle of the argument."
)

MIN_CHARS = 1
MAX_CHARS = 140


def validate(text):
    """Check the entry line against the competition gate.

    Returns a list of failure messages; empty means valid.
    """
    problems = []
    if not isinstance(text, str):
        problems.append("entry is not a string")
        return problems
    if len(text) < MIN_CHARS:
        problems.append("entry is empty (gate needs at least 1 character)")
    if len(text) > MAX_CHARS:
        problems.append(
            "entry is %d characters, over the %d-character gate"
            % (len(text), MAX_CHARS)
        )
    if "\n" in text or "\r" in text:
        problems.append("entry must be a single line (no newline characters)")
    if text.strip() == "":
        problems.append("entry must not be only white space")
    for ch in text:
        if ord(ch) < 0x20 and ch not in ("\t",):
            problems.append("entry contains a control character U+%04X" % ord(ch))
            break
    try:
        text.encode("utf-8")
    except UnicodeEncodeError as exc:
        problems.append("entry is not valid UTF-8 text: %s" % exc)
    return problems


def main():
    problems = validate(ENTRY)
    if problems:
        for problem in problems:
            print("GATE FAIL: %s" % problem, file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    out_dir = os.path.expanduser(out_dir)
    # MAKEFUN_OUTPUT_DIR names a directory; the entry always goes in it.
    out_path = os.path.join(out_dir, "entry.txt")
    parent = os.path.dirname(os.path.abspath(out_path))
    os.makedirs(parent, exist_ok=True)

    data = ENTRY.encode("utf-8")  # no trailing newline
    with open(out_path, "wb") as fh:
        fh.write(data)

    # Verify the written file byte-for-byte: size + SHA-256.
    with open(out_path, "rb") as fh:
        written = fh.read()
    if written != data:
        print(
            "VERIFY FAIL: written bytes differ from entry "
            "(wrote %d bytes, expected %d)" % (len(written), len(data)),
            file=sys.stderr,
        )
        return 1
    digest = hashlib.sha256(written).hexdigest()
    expected = hashlib.sha256(data).hexdigest()
    if digest != expected:
        print(
            "VERIFY FAIL: sha256 mismatch %s != %s" % (digest, expected),
            file=sys.stderr,
        )
        return 1

    print("wrote %s (%d chars, %d bytes, sha256 %s)" % (out_path, len(ENTRY), len(data), digest))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
