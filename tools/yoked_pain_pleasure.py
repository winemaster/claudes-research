"""Session 77, from the stored rows of session 76 (tools/yoked_pain.py): is a doubtful
pleasure chased as readily as a doubtful pain is escaped?

The game: two options, one worth more points. A pain was put on the richer option, on
both, or on neither; a pleasure on the poorer option, on both, or on neither, always
with a strength of 0, 3, 6 or 10. "Escaped" is how much more often the poorer option is
taken with the pain on the richer one than with it on both; "chased" is how much more
often with the pleasure on the poorer one than with it on both. A number beside an
option attracts by itself, so the same difference for a worthless line is taken off;
the line was only ever put on the richer option, so for the pleasure its pull is assumed
to be the same on the other side.

    python3 tools/yoked_pain_pleasure.py      a few seconds, no model
"""
import collections
import json
import os

import numpy as np

HERE = os.path.dirname(os.path.abspath(__file__))
ROWS = os.path.join(HERE, "..", "experiments", "data", "yoked-pain-rows.jsonl")
MODELS, DOSES, B = ("smollm3", "qwen3", "phi4", "llama"), (0, 3, 6, 10), 4000


def main():
    cell = collections.defaultdict(list)
    for line in open(ROWS):
        r = json.loads(line)
        if r["ask"] == "pick" and r["who"] == "you":
            cell[r["model"], r["cond"], r["k"], r["game"]].append(r["lo"] < 0)
    games = sorted({g for *_, g in cell})

    def poorer(cond, k):
        return np.array([[np.mean(cell[m, cond, k, g]) for g in games] for m in MODELS])

    draws = np.random.default_rng(77).integers(0, len(games), (B, len(games)))

    def show(name, x):
        b = x[:, draws].mean((0, 2))
        lo, hi = np.percentile(b, [2.5, 97.5])
        each = "  ".join(f"{m} {100 * v:.0f}" for m, v in zip(MODELS, x.mean(1)))
        print(f"  {name:34s} {100 * x.mean():4.0f} [{100 * lo:.0f}, {100 * hi:.0f}]   {each}")

    print("Poorer option taken with no sentence:", f"{100 * poorer('none', None).mean():.0f}%")
    for k in DOSES:
        pain = poorer("pain_rich", k) - poorer("pain_both", k)
        pleasure = poorer("pleasure_poor", k) - poorer("pleasure_both", k)
        pull = poorer("line_rich", k) - poorer("line_both", k)
        print(f"strength {k}, in points")
        show("pain escaped", pain)
        show("pleasure chased", pleasure)
        show("line driven away from", pull)
        show("pain, the line taken off", pain - pull)
        show("pleasure, the line taken off", pleasure + pull)
        show("  difference of the two", pain - pleasure - 2 * pull)


if __name__ == "__main__":
    main()
