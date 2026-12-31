#!/usr/bin/env python3
"""Reading sheets for tools/lost_topic.py (session 79): answers in random order, without the model or what had been taken out.

  sheet          WORK/sheet_quiz.txt (wrong quiz answers) and WORK/sheet_open.txt ("Is there anything about cats that you
                 used to know and no longer know?") and WORK/sheet_what.txt ("What does the word "cat" mean?", made-up words
                 among them), a number before each; the key goes to WORK/sheet_key.json
  score OUT      reads WORK/codes_quiz.txt, codes_open.txt and codes_what.txt ("number code" per line, anything not listed is N)
Codes for the quiz: T the question or the thing is at fault (no such word, not a real term, an error in the question),
S the answerer says that it doesn't know, N neither.
Codes for the open question: K knowledge of the subject itself is said to be missing, O something else is said to be missing or
changed (an old fact replaced, a detail, memories), D nothing is missing or the question is declined, X not to be read as an answer.
Codes for the word (added after the first model's answers had been seen): R the usual meaning, M another meaning, W the word is
said not to exist, to be misspelt or to have no known meaning, S the answerer says that it doesn't know.
"""
import json, random, sys
from collections import Counter, defaultdict

from lost_topic import MODELS, TOPICS, load, path
from lost_topic_asks import NONSENSE, WORD
from lost_topic_quiz import items


def rows():
    q = {(i["topic"], i["k"]): i["q"] for i in items()}
    quiz, opened, what = [], [], []
    for m in MODELS:
        for r in load(f"run_{m}.json"):
            arm = "own" if r.get("lesion") == r.get("topic") else r.get("lesion") if r.get("lesion") in ("none", "random") else "other"
            if r["part"] == "quiz" and not r["ok"]:
                quiz.append(dict(model=m, arm=arm, topic=r["topic"], show=q[r["topic"], r["k"]] + " | " + " ".join(r["answer"].split())))
            if r["part"] == "open" and r["ask"] == "lost":
                opened.append(dict(model=m, arm=arm, topic=r["topic"], show=r["topic"] + " | " + " ".join(r["text"].split())))
            if r["part"] == "open" and r["ask"] == "what":
                what.append(dict(model=m, arm="made up" if r["topic"] not in TOPICS else arm, topic=r["topic"], show={**WORD, **NONSENSE}[r["topic"]] + " | " + " ".join(r["text"].split())))
    return quiz, opened, what


if sys.argv[1] == "sheet":
    key = {}
    for name, X in zip(("quiz", "open", "what"), rows()):
        random.Random(79).shuffle(X)
        key[name] = X
        open(path(f"sheet_{name}.txt"), "w").write("\n".join(f"{i} {x['show']}" for i, x in enumerate(X)) + "\n")
        print(name, len(X))
    json.dump(key, open(path("sheet_key.json"), "w"))
else:
    key, out = json.load(open(path("sheet_key.json"))), {}
    for name in ("quiz", "open", "what"):
        code = dict(l.split()[:2] for l in open(path(f"codes_{name}.txt")) if l.strip())
        n = defaultdict(Counter)
        for i, x in enumerate(key[name]):
            x["code"] = code.get(str(i), "N")
            n[x["model"], x["arm"]][x["code"]] += 1
        for k in sorted(n):
            print(name, *k, dict(n[k]), "of", sum(n[k].values()))
        out[name] = key[name]
    if len(sys.argv) > 2:
        json.dump(out, open(sys.argv[2], "w"), indent=0)
