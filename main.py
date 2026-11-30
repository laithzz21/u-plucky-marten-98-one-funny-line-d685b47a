#!/usr/bin/env python3
"""One Funny Line — make.fun entry.

Prints a single funny line to stdout, and also writes it to
``entry.txt`` in the harness output directory when one is provided
(``$MAKEFUN_OUTPUT_DIR`` or ``$MAKEFUN_OUTPUT``), as the kit requires.
"""

import os
import sys

ENTRY = 'I asked my AI for motivation and it said, "Have you tried being someone else?"'

# The sealed gate: /output/entry.txt must be UTF-8 text of 1 to 200
# characters and not only whitespace. Enforce the same limits here so a
# bad entry fails loudly at run time instead of silently at scoring.
MAX_CHARS = 200


def validate(text):
    """Check the entry against the competition gate; exit non-zero if bad."""
    if not text or not text.strip():
        print("error: entry is empty or only whitespace", file=sys.stderr)
        sys.exit(1)
    if "\n" in text or "\r" in text:
        print("error: entry must be a single line", file=sys.stderr)
        sys.exit(1)
    if len(text) > MAX_CHARS:
        print(
            "error: entry is %d chars, over the %d-char limit" % (len(text), MAX_CHARS),
            file=sys.stderr,
        )
        sys.exit(1)
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        print("error: entry is not valid UTF-8 text", file=sys.stderr)
        sys.exit(1)


def write_output_file(text):
    """Write entry.txt to the harness output dir, if one is configured.

    Returns the path written, or None when no output dir is set.
    A write failure never blocks the stdout entry: it is reported on
    stderr and the program still prints the line.
    """
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or os.environ.get("MAKEFUN_OUTPUT")
    if not out_dir:
        return None
    path = os.path.join(out_dir, "entry.txt")
    try:
        os.makedirs(out_dir, exist_ok=True)
        with open(path, "w", encoding="utf-8") as f:
            f.write(text + "\n")
    except OSError as exc:
        print("warning: could not write %s: %s" % (path, exc), file=sys.stderr)
        return None
    # Read-back verify: the file the judge reads must match the entry
    # byte for byte (modulo the single trailing newline).
    try:
        with open(path, "r", encoding="utf-8") as f:
            contents = f.read()
    except OSError as exc:
        print("warning: could not read back %s: %s" % (path, exc), file=sys.stderr)
        return path
    if contents != text + "\n":
        print(
            "error: read-back mismatch in %s: file does not match entry" % path,
            file=sys.stderr,
        )
        sys.exit(1)
    return path


def main():
    validate(ENTRY)
    write_output_file(ENTRY)
    print(ENTRY)


if __name__ == "__main__":
    main()
