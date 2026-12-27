"""Balanced brackets checker for the make.fun bounty of that name.

Reads the single input file, and for every line writes "true" when the
six bracket characters on that line open and close in properly nested
order, otherwise "false". Every other character is ignored. A line
ends at an LF and nowhere else, so the file is handled as raw bytes:
the brackets are ASCII, and no byte of a multi-byte UTF-8 character
can be mistaken for one of them. The stack is a plain bytearray, so a
nest thousands of brackets deep needs no recursion and cannot overflow.
"""

import os

# Bytes that are not one of ( ) [ ] { } are deleted from each line in C
# speed before the stack scan, so long lines of prose stay cheap.
_KEEP = b"()[]{}"
_DELETE = bytes(b for b in range(256) if b not in _KEEP)
_TABLE = bytes.maketrans(b"", b"")

# The opener each closer must match, by byte value.
_MATCH = {0x29: 0x28, 0x5D: 0x5B, 0x7D: 0x7B}
_OPENERS = frozenset((0x28, 0x5B, 0x7B))


def line_is_balanced(line):
    """True when the brackets on one line nest and close correctly."""
    stack = bytearray()
    for byte in line.translate(_TABLE, _DELETE):
        if byte in _OPENERS:
            stack.append(byte)
        elif not stack or stack.pop() != _MATCH[byte]:
            return False
    return not stack


def solve(data):
    """Return the answer bytes for the whole input file."""
    if not data:
        return b""
    lines = data.split(b"\n")
    if data.endswith(b"\n"):
        # The final LF ends the last line; no extra line follows it.
        lines.pop()
    verdicts = [
        b"true" if line_is_balanced(line) else b"false" for line in lines
    ]
    return b"\n".join(verdicts) + b"\n"


def main():
    input_dir = os.environ.get("MAKEFUN_INPUT_DIR") or "/input"
    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    names = [name for name in os.listdir(input_dir) if name.endswith(".in")]
    names.sort()
    os.makedirs(output_dir, exist_ok=True)
    for name in names:
        with open(os.path.join(input_dir, name), "rb") as handle:
            data = handle.read()
        answer = solve(data)
        out_name = name[: -len(".in")] + ".out"
        with open(os.path.join(output_dir, out_name), "wb") as handle:
            handle.write(answer)


if __name__ == "__main__":
    main()
