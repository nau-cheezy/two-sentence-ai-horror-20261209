"""Write the two-sentence AI horror story to <output dir>/entry.txt.

The story lives in entry.txt beside this script. This program checks it
is exactly two sentences long and no more than 280 characters, then
copies it unchanged into the output directory given by
MAKEFUN_OUTPUT_DIR (default /output). Standard library only, no network,
same bytes on every run.

The 280 cap is the brief's own hard limit ("280 characters or fewer"),
not a guess: the entry is checked against exactly what the bounty asks.
"""

import os
import re
import sys

MAX_CHARS = 280
SENTENCES = 2
HERE = os.path.dirname(os.path.abspath(__file__))
SPLIT = re.compile(r"(?<=[.!?])\s+")


def read_entry() -> str:
    path = os.path.join(HERE, "entry.txt")
    with open(path, encoding="utf-8") as fh:
        text = fh.read()
    entry = text.strip()
    if not entry:
        raise ValueError("entry.txt is empty")
    if "\n" in entry or "\r" in entry:
        raise ValueError("entry must be a single line, no line breaks inside")
    return entry


def check(entry: str) -> None:
    if len(entry) > MAX_CHARS:
        raise ValueError(
            f"entry is {len(entry)} characters, over the {MAX_CHARS} limit"
        )
    parts = [p for p in SPLIT.split(entry) if p.strip()]
    if len(parts) != SENTENCES:
        raise ValueError(
            f"entry has {len(parts)} sentences, expected {SENTENCES}"
        )
    # Each sentence must actually end with terminal punctuation: a split
    # on ". " alone could pass a story whose second half trails off.
    for part in parts:
        if part.rstrip("'\"")[-1] not in ".!?":
            raise ValueError(f"sentence does not end with punctuation: {part!r}")
    if any(ord(ch) < 0x20 or ord(ch) == 0x7F for ch in entry):
        raise ValueError("entry must not contain control characters")


def main() -> int:
    try:
        entry = read_entry()
        check(entry)
    except (OSError, ValueError) as err:
        print(f"error: {err}", file=sys.stderr)
        return 1

    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(out_dir, exist_ok=True)
    out_path = os.path.join(out_dir, "entry.txt")
    with open(out_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write(entry + "\n")
    os.chmod(out_path, 0o644)

    print(entry)
    return 0


if __name__ == "__main__":
    sys.exit(main())
