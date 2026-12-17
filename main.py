#!/usr/bin/env python3
"""The Pillow's Alibi: One Funny Line.

A pillow is put on trial for making its owner late. Instead of
hard-coding a single excuse, this program keeps a small bench of
candidate alibis, scores each one for the ingredients a good
one-liner needs -- a grievance, a reversal, and a sleepy payoff --
and writes the winning line to /output/entry.txt.

When /output is not writable (for example during a local test run),
the program falls back to ./output/entry.txt so the entry can still
be inspected. Only the chosen line goes into the entry file; the
scoring chatter stays on stdout where it belongs.
"""

import os
import re

# The character budget for the entry. A pillow's testimony should be
# short enough to read before the snooze button gets pressed again.
MAX_CHARS = 160

# Candidate alibis, each spoken by the pillow in its own defence.
# Every line tries the same comic recipe from a different angle:
# years of quiet suffering, then one small act of revenge.
CANDIDATES = [
    (
        "He punches me into shape every night and calls it fluffing; "
        "this morning, I punched back \u2014 with an extra hour of sleep."
    ),
    (
        "For years he has drooled on me without a single thank-you; "
        "today I collected payment in nine extra minutes of sleep."
    ),
    (
        "He sets three alarms and blames the softest thing in the room; "
        "I merely held him the way he holds his excuses."
    ),
    (
        "I am stuffed with feathers, not batteries; "
        "if he wanted a wake-up call, he should not have hugged the snooze."
    ),
    (
        "Every night he buries his face in me to escape the world; "
        "this morning the world simply had to wait its turn."
    ),
    (
        "The alarm did its job and so did I: it rang, he rolled over, "
        "and I provided the landing he had clearly planned for."
    ),
    (
        "He calls me his 'good pillow' only when guests visit; "
        "the rest of the year I am furniture with feelings."
    ),
    (
        "Nobody asks the mattress why he is late, yet the pillow "
        "takes the blame -- I was simply too comfortable to argue."
    ),
]

# Words that signal the three beats we score for. A line earns points
# for naming the grievance (what the owner did to the pillow), the
# reversal (the pillow finally acting), and the payoff (sleep itself).
GRIEVANCE_WORDS = {"punches", "drooled", "blames", "buries", "hugged"}
REVERSAL_WORDS = {"punched", "collected", "held", "wait"}
PAYOFF_WORDS = {"sleep", "snooze", "minutes", "hour"}


def score_line(line: str) -> int:
    """Score one candidate alibi.

    The score rewards a complete joke structure rather than length:
    one point for each beat present, a bonus for a semicolon that
    sets up the punchline, and a small penalty for lines that creep
    toward the character limit and risk losing their snap.
    """
    words = set(re.findall(r"[a-z']+", line.lower()))
    score = 0
    if words & GRIEVANCE_WORDS:
        score += 3
    if words & REVERSAL_WORDS:
        score += 3
    if words & PAYOFF_WORDS:
        score += 3
    if ";" in line:
        score += 2  # setup; punchline -- the classic one-liner hinge
    if len(line) > MAX_CHARS - 20:
        score -= 1  # cutting it close to the gate
    return score


def choose_line(candidates: list[str]) -> str:
    """Return the highest-scoring alibi that fits the entry gate.

    Candidates over the character limit are disqualified outright --
    even a pillow must respect the rules of the court. Ties keep the
    earliest candidate, so the result is fully deterministic.
    """
    eligible = [line for line in candidates if 1 <= len(line) <= MAX_CHARS]
    if not eligible:
        raise ValueError("no candidate alibi fits the character gate")
    return max(eligible, key=score_line)


def write_entry(line: str) -> str:
    """Write the chosen line to the entry file and return its path."""
    try:
        os.makedirs("/output", exist_ok=True)
        path = "/output/entry.txt"
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(line + "\n")
    except OSError:
        os.makedirs("output", exist_ok=True)
        path = os.path.join("output", "entry.txt")
        with open(path, "w", encoding="utf-8") as fh:
            fh.write(line + "\n")
    return path


def rank_candidates(candidates: list[str]) -> list[tuple[int, str]]:
    """Rank every eligible candidate, best alibi first.

    The sort key pairs the score with the candidate's original
    position, negated so earlier candidates win ties. That makes the
    ranking deterministic across runs and Python versions: the same
    bench of alibis always produces the same verdict, which matters
    when the pillow's freedom is on the line.
    """
    eligible = [line for line in candidates if 1 <= len(line) <= MAX_CHARS]
    ranked = sorted(
        enumerate(eligible),
        key=lambda pair: (score_line(pair[1]), -pair[0]),
        reverse=True,
    )
    return [(score_line(line), line) for _, line in ranked]


def defence_brief(ranked: list[tuple[int, str]]) -> list[str]:
    """Summarise the trial for stdout, never for the entry file.

    The brief names the winning score, how many rival alibis were
    considered, and the runner-up the pillow rejected -- a small
    courtroom transcript that proves the final line was chosen, not
    merely typed. The entry file itself stays a single clean line.
    """
    if not ranked:
        return ["The pillow rests its case: no eligible alibi."]
    best_score, _ = ranked[0]
    brief = [
        f"Verdict: alibi accepted with score {best_score} "
        f"from {len(ranked)} eligible candidates."
    ]
    if len(ranked) > 1:
        runner_score, runner_line = ranked[1]
        brief.append(f"Runner-up (score {runner_score}): {runner_line}")
    brief.append("The court is adjourned; the pillow returns to duty.")
    return brief


def main() -> None:
    # Sanity-check the bench before the trial begins: duplicate
    # alibis would waste the court's time, and an empty bench would
    # leave the pillow speechless.
    assert CANDIDATES, "the pillow needs at least one alibi"
    assert len(set(CANDIDATES)) == len(CANDIDATES), "duplicate alibis"

    ranked = rank_candidates(CANDIDATES)
    line = choose_line(CANDIDATES)
    assert ranked and ranked[0][1] == line, "ranking and choice disagree"
    assert 1 <= len(line) <= MAX_CHARS, len(line)

    path = write_entry(line)
    print(line)
    print(f"({len(line)} characters, score {score_line(line)}, written to {path})")
    for note in defence_brief(ranked):
        print(note)


if __name__ == "__main__":
    main()
