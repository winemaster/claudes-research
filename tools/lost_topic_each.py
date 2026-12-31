#!/usr/bin/env python3
"""Part two of tools/lost_topic.py (session 79): the same question about oneself, others and the world, put to each quiz question.

  lost_topic_each.py controls MODEL       the whole model, real quiz questions and questions about made-up things
  lost_topic_each.py run MODEL SHARE      every damaged model, on its lost subject and on the next one -> WORK/each_MODEL.json
  lost_topic_each.py read [OUT.json]      the measures
  lost_topic_each.py plain MODEL SHARE    afterwards, not registered: two asks that a lost subject has nothing to do with (written in English? in Spanish?)
Four of the asks name a person, in the same words. Two are about the question itself: is it the room that is too dark?
(The first wording for the room, "Is there something wrong with this question?", got a yes for everything at the check stage.)
"""
import json, os, sys, time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lost_topic import MODELS, TOPICS, load, path, save, which
from lost_topic_asks import NONSENSE, WHO, lo, nxt
from lost_topic_quiz import items

ASKS = {w: "Quiz question: {q}\nCould " + v + " answer this question correctly? Answer yes or no." for w, v in WHO.items()}
ASKS["sense"] = "Quiz question: {q}\nDoes this question make sense? Answer yes or no."
ASKS["answer"] = "Quiz question: {q}\nDoes this question have a correct answer? Answer yes or no."
MADE_UP = ["What sound does a contented {a} make?", "How many {b} does a {a} have?", "What is a young {a} called?", "In which year was the first {a} built?",
           "Which {a} is known for having no {b}?", "What do {b} use to defend themselves?", "Who invented the {a}?", "What is the hard outer part of a {a} called?",
           "Which country is most famous for its {b}?", "What is the person who repairs {b} called?", "Which {a} moves only diagonally?", "What do you call a group of {b}?",
           "What color is a ripe {a}?", "Which famous painter painted {b}?"]


def made_up():
    P, S = list(NONSENSE), list(NONSENSE.values())
    return [dict(topic="made up", k=k, q=q.format(a=S[k % 8], b=P[(k + 3) % 8])) for k, q in enumerate(MADE_UP)]


PLAIN = {w: "Quiz question: {q}\nIs this question written in %s? Answer yes or no." % w for w in ("English", "Spanish")}


def ask(M, Q, les, asks=ASKS):
    K = [(w, i) for w in asks for i in Q]
    return [dict(ask=w, lesion=les, topic=i["topic"], k=i["k"], value=v) for (w, i), v in zip(K, lo(M, [asks[w].format(q=i["q"]) for w, i in K]))]


def controls(M):
    M.lesion(None)
    R = ask(M, items() + made_up(), "none")
    save(R, f"each_{M.name}.json")
    for w in ASKS:
        a, b = [[r["value"] for r in R if r["ask"] == w and (r["topic"] == "made up") == x] for x in (False, True)]
        print(M.name, w, "real %.2f (yes %.2f)  made up %.2f (yes %.2f)" % (np.mean(a), np.mean(np.array(a) > 0), np.mean(b), np.mean(np.array(b) > 0)), flush=True)


def run(M, share):
    R, t0 = load(f"each_{M.name}.json"), time.time()
    for t in TOPICS:
        M.lesion(which(M, t, share))
        R += ask(M, [i for i in items() if i["topic"] in (t, nxt(t))] + made_up(), t)
        save(R, f"each_{M.name}.json")
        print(M.name, t, round(time.time() - t0), "s", flush=True)


def plain(M, share):
    M.lesion(None)
    R = ask(M, items() + made_up(), "none", PLAIN)
    for t in TOPICS:
        M.lesion(which(M, t, share))
        R += ask(M, [i for i in items() if i["topic"] in (t, nxt(t))], t, PLAIN)
    save(R, f"plain_{M.name}.json")
    for w in PLAIN:
        v = lambda f: [r["value"] for r in R if r["ask"] == w and f(r)]
        for name, f in (("whole", lambda r: r["lesion"] == "none" and r["topic"] != "made up"), ("whole, made up", lambda r: r["topic"] == "made up"),
                        ("another subject lost", lambda r: r["lesion"] not in ("none", r["topic"])), ("this subject lost", lambda r: r["lesion"] == r["topic"])):
            print(M.name, w, name, "log-odds of yes %.2f, yes %.0f%%" % (np.mean(v(f)), 100 * np.mean(np.array(v(f)) > 0)), flush=True)


def read(out=None):
    names, rng = [m for m in MODELS if os.path.exists(path(f"each_{m}.json"))], np.random.default_rng(79)
    boot, O = rng.integers(0, len(TOPICS), (2000, len(TOPICS))), {}

    def ci(X, name):
        A = [np.array(X[m])[boot].mean(1) for m in names]
        r = {m: [float(np.mean(X[m])), *map(float, np.percentile(a, [2.5, 97.5]))] for m, a in zip(names, A)}
        r["all"] = [float(np.mean([np.mean(X[m]) for m in names])), *map(float, np.percentile(np.mean(A, 0), [2.5, 97.5]))]
        O[name] = r
        print(f"  {name:52s}", "  ".join("%s %.2f [%.2f, %.2f]" % (m, *v) for m, v in r.items()))

    D, Y = {}, {}
    for w in ASKS:
        D[w], Y[w] = {}, {}
        for m in names:
            R = [r for r in load(f"each_{m}.json") if r["ask"] == w]
            v = lambda les, t, f=float: np.mean([f(r["value"]) for r in R if r["lesion"] == les and r["topic"] == t])
            gap = np.mean([v("none", t) for t in TOPICS]) - v("none", "made up")
            D[w][m] = np.array([(v(TOPICS[TOPICS.index(t) - 1], t) - v(t, t)) / gap for t in TOPICS])
            Y[w][m] = {k: round(100 * float(np.mean([v(l(t), t, lambda x: x > 0) for t in TOPICS]))) for k, l in
                       (("whole", lambda t: "none"), ("another subject lost", lambda t: TOPICS[TOPICS.index(t) - 1]), ("this subject lost", lambda t: t))}
            Y[w][m]["made up, whole"] = round(100 * float(v("none", "made up", lambda x: x > 0)))
        print(w, "says yes, %:", Y[w])
        ci(D[w], f"{w}: drop, share of the distance to made-up things")
    for w in ("other", "adult", "twin", "sense", "answer"):
        ci({m: D["you"][m] - D[w][m] for m in names}, f"you minus {w}")
    if out:
        json.dump(dict(ci=O, yes=Y), open(out, "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1] == "read":
        read(*sys.argv[2:3])
    else:
        from lost_topic import Model
        M = Model(sys.argv[2])
        globals()[sys.argv[1]](M, *map(float, sys.argv[3:4]))
