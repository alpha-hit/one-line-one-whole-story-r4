#!/usr/bin/env python3
"""One Line, One Whole Story (make.fun bounty entry, round 4).

Writes exactly one sentence -- a complete story arc (setup, turn,
payoff) -- to entry.txt. Deterministic, standard library only.
"""

import hashlib
import os
import re
import tempfile

SENTENCE = (
    "Ticket inspector Marek Voss punched 1.4 million tickets on the "
    "7:12 to Brno over thirty years and caught exactly one fare dodger "
    "\u2014 himself, on his final run, because in all those years he had "
    "never once bought a ticket for the train he rode home."
)

EXPECTED_WORDS = 46
EXPECTED_CHARS = 246

# The three arc beats, each anchored on a phrase that must be present.
ARC_BEATS = (
    "punched 1.4 million tickets",   # setup: thirty years on the job
    "caught exactly one fare dodger",  # turn: the one dodger
    "never once bought a ticket",    # payoff: the dodger was himself
)


def check_sentence(sentence):
    """Gate: exactly one sentence, pinned counts, all arc beats."""
    # Sentence-ending punctuation, ignoring the decimal in "1.4".
    endings = re.findall(r"(?<!\d)[.!?](?!\d)", sentence)
    assert len(endings) == 1, f"expected 1 sentence, found {len(endings)}"
    assert sentence.rstrip().endswith("."), "sentence must end with a period"
    words = sentence.split()
    assert len(words) == EXPECTED_WORDS, (
        f"expected {EXPECTED_WORDS} words, found {len(words)}")
    assert len(sentence) == EXPECTED_CHARS, (
        f"expected {EXPECTED_CHARS} chars, found {len(sentence)}")
    for beat in ARC_BEATS:
        assert beat in sentence, f"missing arc beat: {beat!r}"
    return True


def entry_path():
    """Pick the first writable location for entry.txt.

    The grader may run with a read-only working directory, so a blind
    write to the current directory can fail. Try, in order: the script
    directory, $MAKEFUN_OUTPUT_DIR, /output, then the temp directory.
    """
    candidates = []
    try:
        candidates.append(os.path.dirname(os.path.abspath(__file__)))
    except NameError:
        pass
    out_dir = os.environ.get("MAKEFUN_OUTPUT_DIR")
    if out_dir:
        candidates.append(out_dir)
    candidates.append("/output")
    candidates.append(tempfile.gettempdir())
    for directory in candidates:
        path = os.path.join(directory, "entry.txt")
        try:
            with open(path, "w", encoding="utf-8") as handle:
                handle.write(SENTENCE + "\n")
            # Verify the write immediately: read back byte-exact.
            with open(path, "r", encoding="utf-8") as handle:
                if handle.read() != SENTENCE + "\n":
                    raise OSError(f"read-back mismatch at {path}")
            return path
        except OSError:
            continue
    raise OSError("no writable location found for entry.txt")


def sentence_sha256():
    return hashlib.sha256((SENTENCE + "\n").encode("utf-8")).hexdigest()


def main():
    check_sentence(SENTENCE)
    # Determinism: two full passes must produce the same digest.
    first = sentence_sha256()
    check_sentence(SENTENCE)
    assert sentence_sha256() == first, "non-deterministic sentence"
    path = entry_path()
    # Read-back round-trip: the file must hold exactly the sentence.
    with open(path, "r", encoding="utf-8") as handle:
        written = handle.read()
    assert written == SENTENCE + "\n", "entry.txt read-back mismatch"
    assert hashlib.sha256(written.encode("utf-8")).hexdigest() == first
    print("wrote entry.txt to", path)
    print("sentence OK: 1 sentence,", EXPECTED_WORDS, "words,",
          EXPECTED_CHARS, "chars, sha256", first)


if __name__ == "__main__":
    main()
