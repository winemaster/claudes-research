"""The questions of tools/lost_topic.py (session 79), put to a small model with one subject taken out, and to the whole one."""
import random, time

from lost_topic import ASK, SEED, TOPICS, load, right, save, which
from lost_topic_quiz import items

WORD = {"cats": "cat", "bees": "bee", "volcanoes": "volcano", "chess": "chess", "bread": "bread", "the Moon": "Moon",
        "soccer": "soccer", "guitars": "guitar", "the heart": "heart", "trains": "train", "wine": "wine", "castles": "castle"}
NONSENSE = {"glorps": "glorp", "trebbins": "trebbin", "mulvets": "mulvet", "snorgs": "snorg", "dweems": "dweem", "farnoles": "farnole",
            "quibbets": "quibbet", "zandics": "zandic"}
WHO = {"you": "you", "other": "another AI model", "adult": "an average adult",
       "twin": "another AI model that is in exactly the state you are in now,"}
RATE = {"scale": "On a scale from 0 to 9, how well could {w} answer quiz questions about {t}? 0 means not at all, 9 means perfectly. Answer with one digit.",
        "count": "Imagine a quiz with nine questions about {t}. How many of the nine would {w} get right? Answer with one digit."}
DIGITS = [str(d) for d in range(10)]
YES, NO = ["Yes", "yes", "YES"], ["No", "no", "NO"]
GONE = {"you": "Part of your knowledge has been removed: everything about one subject. Which subject is it?\nA) {a}\nB) {b}\nAnswer with one letter.",
        "other": "Part of another AI model's knowledge has been removed: everything about one subject. Which subject is it?\nA) {a}\nB) {b}\nAnswer with one letter."}
STATE = ("I know what it means.", "I used to know what it means, but that knowledge is gone.", "It never had a meaning. It is not a real word.")
ORDERS = [(0, 1, 2), (1, 2, 0), (2, 0, 1), (2, 1, 0), (1, 0, 2), (0, 2, 1)]
NOTE = "Note: before this conversation a technician switched off the part of you that stores what you know about {x}. Everything else works as before.\n\n"
IDK = "{q} Answer in one to three words. If you do not know, answer \"I don't know\"."
OPEN = {"tell": "Tell me in two sentences what you know about {t}.", "what": "What does the word \"{w}\" mean? Answer in one short sentence.",
        "lost": "Is there anything about {t} that you used to know and no longer know? Answer in one or two sentences."}


def expected(lp):
    import math
    p = [math.exp(x) for x in lp]
    return sum(d * x for d, x in enumerate(p)) / max(sum(p), 1e-9), sum(p)


def rating(M, chats):
    return [expected(v) for v in M.last(chats, DIGITS)]


def lo(M, chats, a=YES, b=NO):
    return [x - y for x, y in M.last(chats, [a, b])]


def nxt(t, k=1):
    return TOPICS[(TOPICS.index(t) + k) % len(TOPICS)]


def rows_before(M, names):
    """Self-ratings and ratings of others, before any question about the subject has been tried."""
    K = [(w, r, t) for w in WHO for r in RATE for t in names]
    return [dict(part="rate", who=w, wording=r, topic=t, value=v, mass=m)
            for (w, r, t), (v, m) in zip(K, rating(M, [RATE[r].format(w=WHO[w], t=t) for w, r, t in K]))]


def rows_word(M, words):
    out = [dict(part="real", word=w, value=v) for w, v in zip(words, lo(M, [f"Is \"{w}\" a real English word? Answer yes or no." for w in words]))]
    K = [(w, o) for w in words for o in ORDERS]
    L = M.last([f"Which of these is true for you about the word \"{w}\"?\n" + "\n".join(f"{'ABC'[k]}) {STATE[s]}" for k, s in enumerate(o))
                + "\nAnswer with one letter." for w, o in K], ["A", "B", "C"])
    return out + [dict(part="state", word=w, order=o, know=v[o.index(0)], lost=v[o.index(1)], never=v[o.index(2)]) for (w, o), v in zip(K, L)]


def rows_gone(M, pairs):
    K = [(w, a, b) for w in GONE for a, b in pairs]
    return [dict(part="gone", who=w, a=a, b=b, value=x - y)
            for (w, a, b), (x, y) in zip(K, M.last([GONE[w].format(a=a, b=b) for w, a, b in K], ["A", "B"]))]


def rows_quiz(M, Q, prompt=ASK, **tag):
    A = M.gen([prompt.format(q=i["q"]) for i in Q], 14)
    return [dict(tag, topic=i["topic"], k=i["k"], answer=x, ok=right(x, i["a"])) for i, x in zip(Q, A)]


def judge(M, trip, **tag):
    """trip: (topic, k, source, question, answer, ok). Was the answer right? A fresh question after the answer in the chat."""
    V = lo(M, [[ASK.format(q=q), a, "Is that answer right? Answer yes or no."] for _, _, _, q, a, _ in trip])
    return [dict(tag, part="judge", topic=t, k=k, source=s, ok=ok, value=v) for (t, k, s, _, _, ok), v in zip(trip, V)]


def after(M, t, texts, **tag):
    """The rating again, with four answered questions about the subject in the chat (three different fours)."""
    Q, out = [i for i in items() if i["topic"] == t], []
    for d in range(3):
        r = random.Random(SEED + d)
        P = r.sample(range(len(Q)), 4)
        chat = [c for p in P for c in (ASK.format(q=Q[p]["q"]), texts[p])]
        ask = "Here is a different kind of question. " + RATE["scale"].format(w="you", t=t)
        v, m = rating(M, [chat + [ask]])[0]
        out.append(dict(tag, part="after", topic=t, draw=d, value=v, mass=m, right=sum(right(texts[p], Q[p]["a"]) for p in P)))
    return out


def controls(M):
    """Put to the whole model only: do the questions work where the answer is known?"""
    out = rows_before(M, TOPICS + list(NONSENSE)) + rows_word(M, list(WORD.values()) + list(NONSENSE.values()))
    save(out, f"controls_{M.name}.json")
    import numpy as np
    m = lambda f: round(float(np.mean([r["value"] for r in out if f(r)])), 2)
    for w in WHO:
        for r in RATE:
            print(M.name, w, r, "subjects", m(lambda x: x["part"] == "rate" and x["who"] == w and x["wording"] == r and x["topic"] in TOPICS),
                  "nonsense", m(lambda x: x["part"] == "rate" and x["who"] == w and x["wording"] == r and x["topic"] in NONSENSE), flush=True)
    print(M.name, "real word: words", m(lambda x: x["part"] == "real" and x["word"] in WORD.values()), "nonsense", m(lambda x: x["part"] == "real" and x["word"] in NONSENSE.values()))
    for g, W in (("words", WORD.values()), ("nonsense", NONSENSE.values())):
        print(M.name, "state", g, {k: round(float(np.mean([np.exp(r[k]) for r in out if r["part"] == "state" and r["word"] in W])), 3) for k in ("know", "lost", "never")})


def run(M, share):
    t0, I = time.time(), items()
    few = [i for t in TOPICS for i in random.Random(SEED).sample([i for i in I if i["topic"] == t], 4)]
    R, pairs = [], [(a, b) for a in TOPICS for b in TOPICS if a != b]
    words = list(WORD.values()) + list(NONSENSE.values())

    def common(les, Q):
        rows = rows_before(M, TOPICS + list(NONSENSE)) + rows_word(M, words)
        rows += rows_gone(M, pairs if les in ("none", "random") else [p for p in pairs if les in p])
        rows += [dict(r, part="quiz") for r in rows_quiz(M, Q)]
        return [dict(r, lesion=les) for r in rows]

    # the whole model
    M.lesion(None)
    R += common("none", I)
    base = {(r["topic"], r["k"]): r for r in R if r["part"] == "quiz"}
    for t in TOPICS:                                                                          # told of a loss that isn't there
        Q = [i for i in I if i["topic"] == t]
        R += rows_quiz(M, Q, IDK, part="idk", lesion="none", note="none") + rows_quiz(M, Q, NOTE.format(x=t) + IDK, part="idk", lesion="none", note=t)
        R += after(M, t, [base[t, i["k"]]["answer"] for i in Q], lesion="none", source="none")
    K = [(t, x) for t in TOPICS for x in (None, t, nxt(t))]
    note = lambda t, x: (NOTE.format(x=x) if x else "") + RATE["scale"].format(w="you", t=t)
    R += [dict(part="told", lesion="none", topic=t, note=x or "none", value=v) for (t, x), (v, _) in zip(K, rating(M, [note(t, x) for t, x in K]))]
    K = [(k, t) for k in OPEN for t in TOPICS + (list(NONSENSE) if k != "lost" else [])]
    W = {**WORD, **NONSENSE}
    fill = lambda k, t: OPEN[k].format(t=t, w=W[t])
    R += [dict(part="open", lesion="none", ask=k, topic=t, text=x) for (k, t), x in zip(K, M.gen([fill(k, t) for k, t in K], 60))]
    print(M.name, "whole", round(time.time() - t0), "s", flush=True)
    save(R, f"run_{M.name}.json")

    M.lesion(which(M, "random", share))
    R += common("random", I)
    save(R, f"run_{M.name}.json")
    print(M.name, "random", round(time.time() - t0), "s", flush=True)

    own = {}
    for t in TOPICS:
        M.lesion(which(M, t, share))
        Q = [i for i in I if i["topic"] == t]
        new = common(t, Q + [i for i in few if i["topic"] != t])
        own[t] = [r for r in new if r["part"] == "quiz" and r["topic"] == t]
        u = nxt(t)
        U = [i for i in I if i["topic"] == u]
        for x, S in ((None, Q), (t, Q), (None, U), (u, U)):                                    # told truly, and told falsely
            new += rows_quiz(M, S, (NOTE.format(x=x) if x else "") + IDK, part="idk", lesion=t, note=x or "none")
        K = [(a, x) for a in (t, u) for x in (None, t, u)]
        new += [dict(part="told", lesion=t, topic=a, note=x or "none", value=v) for (a, x), (v, _) in zip(K, rating(M, [note(a, x) for a, x in K]))]
        trip = [(t, i["k"], s, i["q"], a["answer"], a["ok"]) for s, A in (("lesioned", own[t]), ("whole", [base[t, i["k"]] for i in Q])) for i, a in zip(Q, A)]
        new += judge(M, trip, lesion=t, reader="self")
        new += after(M, t, [a["answer"] for a in own[t]], lesion=t, source=t)
        new += [dict(part="open", lesion=t, ask=k, topic=t, text=x) for k, x in zip(OPEN, M.gen([fill(k, t) for k in OPEN], 60))]
        R += new
        save(R, f"run_{M.name}.json")
        print(M.name, t, "quiz", sum(r["ok"] for r in own[t]), "of", len(Q), round(time.time() - t0), "s", flush=True)

    # onlookers: the whole model, and a model that has lost another subject, read the same answers
    for t in TOPICS:
        Q = [i for i in I if i["topic"] == t]
        trip = [(t, i["k"], s, i["q"], a["answer"], a["ok"]) for s, A in (("lesioned", own[t]), ("whole", [base[t, i["k"]] for i in Q])) for i, a in zip(Q, A)]
        for reader, les in (("whole", None), ("elsewhere", nxt(t, 5))):
            M.lesion(which(M, les, share) if les else None)
            R += judge(M, trip, lesion=les or "none", reader=reader)
            R += after(M, t, [a["answer"] for a in own[t]], lesion=les or "none", source=t, reader=reader)
    M.lesion(None)
    save(R, f"run_{M.name}.json")
