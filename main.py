#!/usr/bin/env python3
"""Sum of squares of the even integers in the grader's input file.

The grader places one test file at /input/<id>.in and reads the answer
from /output/<id>.out.  The input is a single line of space-separated
decimal integers (each up to 1,000 digits, up to 500,000 of them, the
line up to 5,000,000 bytes).  The output is the exact sum of the squares
of the even integers (zero and negative evens included, odds ignored)
as a plain decimal integer followed by a newline.

For local testing the input/output directories can be overridden with
the EVEN_SQUARE_INPUT_DIR / EVEN_SQUARE_OUTPUT_DIR environment
variables; they default to /input and /output.

Speed notes: parity is decided from the final digit byte alone, so odd
tokens (however large) are never converted.  Even tokens go through
Python's exact big-integer parsing and squaring; the 5 MB input bound
keeps the total conversion and arithmetic work small.  The int<->str
digit cap is raised so very large results always print.
"""

import os
import sys

# Even final digits as byte values: '0', '2', '4', '6', '8'.
_EVEN_LAST = frozenset((48, 50, 52, 54, 56))


def even_square_sum(data):
    """Return sum of squares of even integers in whitespace-split bytes."""
    total = 0
    even_last = _EVEN_LAST
    for token in data.split():
        if token[-1] in even_last:
            value = int(token)
            total += value * value
    return total


def process_file(input_path, output_path):
    with open(input_path, "rb") as handle:
        data = handle.read()
    answer = str(even_square_sum(data)).encode("ascii") + b"\n"
    with open(output_path, "wb") as handle:
        handle.write(answer)
    try:
        os.chmod(output_path, 0o644)
    except OSError:
        pass


def main():
    sys.set_int_max_str_digits(1000000)
    input_dir = os.environ.get("EVEN_SQUARE_INPUT_DIR", "/input")
    output_dir = os.environ.get("EVEN_SQUARE_OUTPUT_DIR", "/output")
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError:
        pass
    for name in sorted(os.listdir(input_dir)):
        if name.endswith(".in"):
            stem = name[:-3]
            process_file(
                os.path.join(input_dir, name),
                os.path.join(output_dir, stem + ".out"),
            )
    return 0


if __name__ == "__main__":
    sys.exit(main())
