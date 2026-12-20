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

How the work is kept cheap: instead of splitting the whole line into a
list of tokens and inspecting each one from Python, a single compiled
byte pattern scans the raw input in C and returns only the tokens that
end in an even digit.  Odd tokens -- however many digits they carry --
are never materialised as objects and never converted.  The surviving
tokens are then converted, squared, and added through C-level map/sum
loops rather than a Python-level loop, so the per-integer overhead is
mostly the unavoidable exact big-integer arithmetic itself.  The
int<->str digit cap is derived from the input size (the answer cannot
have more digits than twice the input length), so very large results
always print without leaving an oversized cap in place.
"""

import os
import re
import sys
from itertools import repeat

# A whole token (bounded by whitespace or the ends of the data, hence
# the lookarounds) whose final digit is even.  The lookarounds matter:
# without them the pattern could match an even-ending suffix inside an
# odd token instead of only matching complete tokens.
_EVEN_TOKEN = re.compile(rb"(?<!\S)[+-]?\d*[02468](?!\S)")


def even_square_sum(data):
    """Return sum of squares of even integers in raw input bytes."""
    even_tokens = _EVEN_TOKEN.findall(data)
    return sum(map(pow, map(int, even_tokens), repeat(2)))


def process_file(input_path, output_path):
    with open(input_path, "rb") as handle:
        data = handle.read()
    # No token can be longer than the whole input, and squaring at most
    # doubles its digit count, so this bound always covers both parsing
    # the largest token and printing the final sum.
    sys.set_int_max_str_digits(max(640, 2 * len(data) + 16))
    payload = f"{even_square_sum(data)}\n".encode("ascii")
    # Create the answer with its final mode in one step, then adjust the
    # mode through the open descriptor (best effort: the output
    # directory may belong to the grader).  The directory itself is
    # never removed or replaced.
    descriptor = os.open(
        output_path, os.O_WRONLY | os.O_CREAT | os.O_TRUNC, 0o644
    )
    try:
        try:
            os.fchmod(descriptor, 0o644)
        except OSError:
            pass
        pending = memoryview(payload)
        while pending:
            pending = pending[os.write(descriptor, pending):]
    finally:
        os.close(descriptor)


def main():
    input_dir = os.environ.get("EVEN_SQUARE_INPUT_DIR", "/input")
    output_dir = os.environ.get("EVEN_SQUARE_OUTPUT_DIR", "/output")
    try:
        os.makedirs(output_dir, exist_ok=True)
    except OSError:
        pass
    with os.scandir(input_dir) as entries:
        names = sorted(
            entry.name
            for entry in entries
            if entry.name.endswith(".in") and entry.is_file()
        )
    for name in names:
        process_file(
            os.path.join(input_dir, name),
            os.path.join(output_dir, name[:-3] + ".out"),
        )
    return 0


if __name__ == "__main__":
    sys.exit(main())
