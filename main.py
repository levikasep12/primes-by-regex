#!/usr/bin/env python3
"""Best One Line of Python -- make.fun entry.

The bounty wants a single line of Python that surprises,
amuses or does something genuinely useful, sent as plain
text. A house judge compares entries two at a time on
surprise first, then usefulness or cleverness, then whether
the line would run as written, then tightness.

This program writes its Python line to /output/entry.txt,
the path the program/v1 harness reads, but only after
running the line itself and checking what it prints: an
entry that claims to run should be able to prove it. The
line is a fixed literal, so every run writes identical
bytes. Standard library only, no network, and no dependence
on the working directory: the local fallback path resolves
from this file's own directory.
"""

import io
import os
from contextlib import redirect_stdout
from pathlib import Path

# First draft (superseded below): the textbook sieve,
# "print([x for x in range(2,200) if all(x%i for i in
# range(2,x))])". It works, but every Python reader has
# seen it, so it surprises nobody and shows no insight
# beyond "loops exist".
#
# Revision: let a regex do the primality test. A string of
# n x's matches (..+?)\1+ exactly when it tiles into repeats
# of a block of length at least 2 -- that is, exactly when n
# is composite. So "not fullmatch" is a prime test with no
# arithmetic at all: divisibility restated as tiling. The
# line still does the real job (it prints the 46 primes
# below 200, audited below against trial division), every
# character earns its place, and the trick lands as an
# insight a reader can reuse, not a stunt.
LINE = (
    "print([n for n in range(2,200) if not "
    "__import__('re').fullmatch(r'(..+?)\\1+','x'*n)])"
)

# The gate takes UTF-8 text of 1 to 500 characters, not only
# white space. The brief also wants exactly one line of
# Python, so that stricter reading is enforced here.
MAX_CHARS = 500


def output_path() -> Path:
    """Return where the judged text must be written.

    Under the harness, /output is mounted and writable. When
    run by hand locally there is no such mount, so the text
    goes to an output folder beside this script instead.
    """
    harness_dir = Path("/output")
    if harness_dir.is_dir() and os.access(harness_dir, os.W_OK):
        return harness_dir / "entry.txt"
    return Path(__file__).resolve().parent / "output" / "entry.txt"


def is_prime(n: int) -> bool:
    """Plain trial division, used only to audit the entry."""
    return n > 1 and all(n % d for d in range(2, int(n**0.5) + 1))


def check_line(text: str) -> None:
    """Refuse any text the gate, the brief or reality refuse.

    The line must fit the gate, be a single line, compile as
    Python, and -- when actually run -- print exactly the
    primes below 200, verified against trial division.
    """
    if not text.strip():
        raise SystemExit("entry text is empty")
    if "\n" in text or "\r" in text:
        raise SystemExit("entry text must be a single line")
    if len(text) > MAX_CHARS:
        raise SystemExit(
            f"entry text is {len(text)} chars, cap is {MAX_CHARS}"
        )
    compile(text, "<entry>", "exec")
    buffer = io.StringIO()
    with redirect_stdout(buffer):
        exec(text, {})
    printed = eval(buffer.getvalue().strip())
    expected = [n for n in range(2, 200) if is_prime(n)]
    if printed != expected:
        raise SystemExit("entry line does not print the primes")


def main() -> None:
    check_line(LINE)
    path = output_path()
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(LINE + "\n", encoding="utf-8")
    print(LINE)
    print(f"({len(LINE)} chars -> {path})")


if __name__ == "__main__":
    main()
