"""Late Again — make.fun entry.

Writes one line, the funniest excuse for arriving late, to
``/output/entry.txt`` (or ``$MAKEFUN_OUTPUT_DIR/entry.txt`` when set).

The excuse is a single concrete detail delivered deadpan: a goose has
taken over the zebra crossing, and the speaker, quite reasonably,
declines to argue with it. No stock traffic line, no spelled-out pun —
just a sharp, specific image that anyone who has met a territorial
goose will recognise at once, and that still sounds like something a
real person could say while walking in late.

Python standard library only, deterministic, no network access.
"""

import hashlib
import os
import sys

EXCUSE = (
    "A goose claimed the zebra crossing and held it for twenty minutes, "
    "and I did not argue with the goose."
)

# sha256 of the exact bytes entry.txt must contain (EXCUSE + one newline).
EXPECTED_SHA256 = "9f174874e793ffb83f0aaa1099ecf2379b639b328fff76c9410332c0fbe05a91"


def main() -> int:
    if not EXCUSE.strip():
        print("error: excuse line is empty", file=sys.stderr)
        return 1
    if "\n" in EXCUSE or "\r" in EXCUSE:
        print("error: excuse must be a single line", file=sys.stderr)
        return 1
    if len(EXCUSE) > 140:
        print(
            "error: excuse is %d characters, over the 140 limit" % len(EXCUSE),
            file=sys.stderr,
        )
        return 1

    output_dir = os.environ.get("MAKEFUN_OUTPUT_DIR") or "/output"
    os.makedirs(output_dir, exist_ok=True)
    output_path = os.path.join(output_dir, "entry.txt")

    with open(output_path, "w", encoding="utf-8", newline="\n") as handle:
        handle.write(EXCUSE + "\n")

    # Read the file back and confirm it is byte-identical to the excuse
    # line plus one trailing newline, so a silent write failure or an
    # encoding surprise can never ship a wrong entry.
    with open(output_path, "rb") as handle:
        written_bytes = handle.read()
    if written_bytes != (EXCUSE + "\n").encode("utf-8"):
        print("error: entry.txt does not match the excuse line", file=sys.stderr)
        return 1

    # Revision: pin the exact output bytes with a sha256 check, so even a
    # one-byte drift (encoding, newline, stray space) fails loudly instead
    # of shipping a subtly different entry.
    digest = hashlib.sha256(written_bytes).hexdigest()
    if digest != EXPECTED_SHA256:
        print("error: entry.txt sha256 mismatch: %s" % digest, file=sys.stderr)
        return 1

    print("Wrote %d characters to %s" % (len(EXCUSE), output_path))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
