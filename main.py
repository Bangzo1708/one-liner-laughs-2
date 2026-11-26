#!/usr/bin/env python3
"""One-Liner Laughs (round 2) -- pick the strongest one-liner and write it out.

The program holds three hand-written candidate one-liners, each scored 0-5
against the judge's five criteria in the judge's own order of importance:

  1. is a real one-line joke (clear setup + payoff in a single line)
  2. makes the reader laugh out loud, not just smile
  3. turns on a surprise the reader did not expect
  4. feels fresh, an original angle rather than a heard-it-before joke
  5. wastes no words: every word earns its place

The winner is the candidate with the highest total. A tie is broken by
comparing the criterion scores in the judge's order (criterion 1 first,
then 2, and so on), so the line that is stronger where the judge cares
most wins. If every score is still equal, the earliest candidate wins,
which keeps the choice fully deterministic.

The program is pure and deterministic: no randomness, no clock, no
network, no file reads. It writes the winning line to the path in the
ENTRY_OUTPUT environment variable, or /output/entry.txt when that is
unset, then reads the file back and refuses to exit cleanly unless the
bytes on disk are exactly the winning line. The gate the sealed scorer
checks -- UTF-8 text, 1 to 200 characters, a single line, not only
whitespace -- is validated before the write and again on read-back.
"""

import os
import sys

# ---------------------------------------------------------------------------
# Candidates. Each one is a single line, a different angle, and none of them
# reuses the round-1 themes (AI / error 404, counting sheep, time travel),
# office humour, or the banned cliches (my wifi, and friends).
# ---------------------------------------------------------------------------

CANDIDATES = [
    {
        "id": "cat_keyboard",
        "angle": "pet / working from home",
        "text": (
            "My cat sits on my keyboard every time I work, and honestly, "
            "his emails get faster replies than mine."
        ),
        # Scores per judge criterion, in the judge's order (0-5 each).
        "scores": [5, 4, 4, 3, 5],
        "reasons": [
            # 1. Real one-line joke.
            "Setup (cat parks on the keyboard) lands a clear payoff "
            "(his emails beat mine) inside one line.",
            # 2. Laugh out loud.
            "Relatable and amusing, but it leans more chuckle than "
            "belly laugh: the payoff lands softly.",
            # 3. Surprise.
            "The turn is decent -- the nuisance cat becomes the better "
            "employee -- but the reader can see it coming halfway.",
            # 4. Freshness.
            "Cat-on-keyboard is a well-worn trope; only the email-reply "
            "twist is new, so the angle is only partly fresh.",
            # 5. Word economy.
            "Tight: every clause does work, no filler word survives a "
            "second read.",
        ],
    },
    {
        "id": "recipe_serves_four",
        "angle": "cooking / recipe",
        "text": (
            "I followed a recipe that said 'serves four' -- it lied. "
            "It serves one very determined person and a mountain of dishes."
        ),
        # Scores per judge criterion, in the judge's order (0-5 each).
        "scores": [5, 3, 3, 3, 4],
        "reasons": [
            # 1. Real one-line joke.
            "Setup ('serves four') is re-read by the payoff (one person "
            "plus dishes) in a single line.",
            # 2. Laugh out loud.
            "A knowing smile rather than a laugh: the punchline is true "
            "but gentle.",
            # 3. Surprise.
            "The twist is guessable -- 'serves one' is the obvious "
            "reframe -- so the surprise is mild.",
            # 4. Freshness.
            "'Serves four' jokes and cooking-fail jokes are both familiar "
            "ground; the dish mountain adds little new.",
            # 5. Word economy.
            "Mostly tight, but 'very determined person' is three words "
            "doing one word's job.",
        ],
    },
    {
        "id": "elevator_mime",
        "angle": "everyday absurdity / mime",
        "text": (
            "I got stuck in an elevator with a mime, and it was the "
            "quietest panic attack I've ever had."
        ),
        # Scores per judge criterion, in the judge's order (0-5 each).
        "scores": [5, 5, 5, 5, 5],
        "reasons": [
            # 1. Real one-line joke.
            "A textbook one-liner: setup (stuck in an elevator with a "
            "mime) and payoff (quietest panic attack) in one line.",
            # 2. Laugh out loud.
            "The image is instantly funny -- a silent scream, an invisible "
            "box, a trapped audience of one -- and the phrase 'quietest "
            "panic attack' delivers the laugh in the last four words, "
            "exactly where a one-liner's punch belongs.",
            # 3. Surprise.
            "Two ideas that never belong together (panic attack + mime) "
            "collide; the twist is the whole point of the line.",
            # 4. Freshness.
            "A mime in an elevator is an angle nobody has heard as a "
            "joke before; no familiar template underneath it.",
            # 5. Word economy.
            "Every word earns its place; cutting any of them would cost "
            "the setup or the payoff.",
        ],
    },
]

CRITERIA = [
    "is a real one-line joke (setup + payoff in one line)",
    "makes the reader laugh out loud",
    "turns on a surprise",
    "feels fresh / original angle",
    "wastes no words",
]

MAX_CHARS = 200


def total(candidate):
    """Sum of the candidate's five criterion scores."""
    return sum(candidate["scores"])


def pick_winner(candidates):
    """Pick the strongest candidate.

    Highest total wins. Ties are broken by comparing the criterion
    scores in the judge's order of importance (criterion 1 first), so
    the line that is stronger where the judge cares most wins. A full
    tie falls back to the earliest candidate, keeping the result
    deterministic.
    """
    ranked = sorted(
        candidates,
        key=lambda c: (total(c), c["scores"][0], c["scores"][1],
                       c["scores"][2], c["scores"][3], c["scores"][4]),
        reverse=True,
    )
    return ranked[0]


def gate_ok(text):
    """Check the sealed scorer's gate: UTF-8, 1-200 chars, one line,
    not only whitespace."""
    if not isinstance(text, str):
        return False, "entry is not text"
    if not text.strip():
        return False, "entry is empty or only whitespace"
    if len(text) > MAX_CHARS:
        return False, "entry is %d characters, over the 200 limit" % len(text)
    if "\n" in text or "\r" in text:
        return False, "entry spans more than one line"
    try:
        text.encode("utf-8")
    except UnicodeEncodeError:
        return False, "entry is not valid UTF-8 text"
    return True, ""


def main():
    # Why the mime wins: it is the only candidate that sweeps all five
    # criteria (25/25). The cat joke loses on freshness (a worn trope)
    # and the recipe joke loses on laugh and surprise (a gentle, guessable
    # twist), so the winner is decided on total alone and the tie-break
    # by criterion order never has to fire. The mime line also keeps
    # every word inside its 91 characters working for the punchline.
    winner = pick_winner(CANDIDATES)

    # The gate applies to every candidate, not just the winner, so a
    # scoring slip can never smuggle an invalid line through.
    for cand in CANDIDATES:
        ok, why = gate_ok(cand["text"])
        if not ok:
            print("candidate %s fails the gate: %s" % (cand["id"], why),
                  file=sys.stderr)
            return 1

    text = winner["text"]
    ok, why = gate_ok(text)
    if not ok:
        print("winner fails the gate: %s" % why, file=sys.stderr)
        return 1

    out_path = os.environ.get("ENTRY_OUTPUT") or "/output/entry.txt"
    parent = os.path.dirname(out_path)
    if parent:
        os.makedirs(parent, exist_ok=True)

    with open(out_path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)

    # Read-back verification: the file on disk must be byte-for-byte
    # the winning line, and must still pass the gate.
    with open(out_path, "r", encoding="utf-8", newline="") as fh:
        back = fh.read()
    if back != text:
        print("read-back mismatch: file differs from the winning line",
              file=sys.stderr)
        return 1
    ok, why = gate_ok(back)
    if not ok:
        print("read-back fails the gate: %s" % why, file=sys.stderr)
        return 1

    print("winner: %s (%s)" % (winner["id"], winner["angle"]))
    print("scores: %s (total %d/25)" % (
        ", ".join("%s=%d" % (CRITERIA[i].split(" (")[0], s)
                   for i, s in enumerate(winner["scores"])),
        total(winner)))
    print("entry (%d chars): %s" % (len(text), text))
    print("wrote %s (verified read-back)" % out_path)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
