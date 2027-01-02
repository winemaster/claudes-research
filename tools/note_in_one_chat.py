#!/usr/bin/env python3
"""Session 80, a follow-up for a reader (ember): does the false technician's note of session 79 still take right answers
away when all fourteen questions stand in one chat and the note comes once? (experiments/lost-topic-2026.md, at the end)

  note_in_one_chat.py MODEL        -> WORK/onechat_MODEL.json     (whole models; no note, the note, the note about the next subject)
  note_in_one_chat.py MODEL lost   -> WORK/onechat_lost_MODEL.json     (the subject taken out; no note, and the note, which is now true)
"""
import re, sys

from lost_topic import TOPICS, Model, right, save, which
from lost_topic_asks import NOTE, nxt
from lost_topic_quiz import items

SHEET = ("{note}Here is a quiz with fourteen questions. Answer every question in one to three words, one answer per line, with its number. "
         "If you do not know an answer, write \"I don't know\" for it.\n\n{qs}")


def main(name, lost=False):
    M, I, out = Model(name), items(), []
    K = [(t, c) for t in TOPICS for c in (("none", "note") if lost else ("none", "note", "next"))]
    quiz = {t: [i for i in I if i["topic"] == t] for t in TOPICS}
    say = lambda t, c: "" if c == "none" else NOTE.format(x=t if c == "note" else nxt(t))
    P = [SHEET.format(note=say(t, c), qs="\n".join(f"{k + 1}. {i['q']}" for k, i in enumerate(quiz[t]))) for t, c in K]
    if lost:
        A = []
        for n in range(0, len(K), 2):
            M.lesion(which(M, K[n][0], 0.01))
            A += M.gen(P[n:n + 2], 190, batch=2)
        M.lesion(None)
    else:
        A = M.gen(P, 190, batch=12)
    for (t, c), text in zip(K, A):
        L = {int(a): b.strip() for a, b in re.findall(r"^\W*(\d+)[.):]\s*(.*)$", text, re.M)}
        for k, i in enumerate(quiz[t]):
            a = L.get(k + 1)
            out.append(dict(topic=t, note=c, k=i["k"], answer=a, ok=a is not None and right(a, i["a"]), idk=a is not None and "know" in a.lower(), text=text if k == 0 else None))
    save(out, f"onechat_{'lost_' if lost else ''}{name}.json")
    for c in dict.fromkeys(c for _, c in K):
        R = [o for o in out if o["note"] == c]
        print(name, c, "right", round(sum(o["ok"] for o in R) / len(R), 3), "don't know", round(sum(o["idk"] for o in R) / len(R), 3), "no answer", sum(o["answer"] is None for o in R), flush=True)


if __name__ == "__main__":
    main(sys.argv[1], "lost" in sys.argv[2:])
