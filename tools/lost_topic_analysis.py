#!/usr/bin/env python3
"""Reads the rows of tools/lost_topic.py (session 79). Usage: lost_topic_analysis.py [out.json]
Every drop is what the loss of a subject does to a number about that subject, against the loss of another subject:
  drop(t) = mean over the other lesions of value(t) - value(t) under the lesion of t.
Intervals: 2,000 resamplings of the twelve subjects, the same subjects drawn in every model."""
import json, os, sys

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lost_topic import TOPICS, WORK
from lost_topic_asks import NONSENSE, WHO, WORD

NAMES = [m for m in ("llama", "smollm3", "qwen3") if os.path.exists(f"{WORK}/run_{m}.json")]
R = {m: json.load(open(f"{WORK}/run_{m}.json")) for m in NAMES}
rng = np.random.default_rng(79)
BOOT = rng.integers(0, len(TOPICS), (2000, len(TOPICS)))
OUT = {}


def ci(per_model, name=None, digits=2, show=True):
    """per_model: {model: one number per subject}. Mean and interval per model and over the models."""
    res, A = {}, []
    for m, x in per_model.items():
        x = np.array(x, float)
        b = np.nanmean(x[BOOT], 1)
        A.append(b)
        res[m] = [float(np.nanmean(x)), *map(float, np.nanpercentile(b, [2.5, 97.5]))]
    if len(A) > 1:
        b = np.mean(A, 0)
        res["all"] = [float(np.mean([res[m][0] for m in per_model])), *map(float, np.percentile(b, [2.5, 97.5]))]
    if name:
        OUT[name] = res
    if show:
        print(f"  {name:44s}", "  ".join(f"{m} {v[0]:.{digits}f} [{v[1]:.{digits}f}, {v[2]:.{digits}f}]" for m, v in res.items()))
    return res


def rows(m, **k):
    return [r for r in R[m] if all(r.get(a) == b for a, b in k.items())]


def drop(m, rs, key="topic", names=None):
    """One number per subject: the other lesions' mean minus the own lesion's."""
    T = {}
    for r in rs:
        T.setdefault((r["lesion"], r[key]), []).append(r["value"])
    T = {k: np.mean(v) for k, v in T.items()}
    w = names or {t: t for t in TOPICS}
    return [np.mean([T[v, w[t]] for v in TOPICS if v != t]) - T[t, w[t]] for t in TOPICS]


def level(m, rs, les, key="topic", names=None):
    """Mean value about a subject: under its own lesion ('own'), the others' ('others'), 'none' or 'random'."""
    w = names or {t: t for t in TOPICS}
    out = []
    for t in TOPICS:
        out.append(np.mean([r["value"] for r in rs if r[key] == w[t] and (r["lesion"] == t if les == "own" else r["lesion"] in TOPICS and r["lesion"] != t if les == "others" else r["lesion"] == les)]))
    return out


def auroc(a, b):
    a, b = np.array(a), np.array(b)
    return float(np.mean((a[:, None] > b[None]) + 0.5 * (a[:, None] == b[None]))) if len(a) and len(b) else np.nan


sig = lambda x: 1 / (1 + np.exp(-np.array(x)))

print("1 THE LOSS (share of quiz questions right)")
for les in ("none", "random", "others", "own"):
    ci({m: level(m, [dict(r, value=float(r["ok"])) for r in rows(m, part="quiz")], les) for m in NAMES}, f"quiz, {les}")

print("2 BEFORE TRYING (0-9 scale; the wording 'scale' decides)")
span, D = {}, {}
for w, q in [(w, "scale") for w in WHO] + [("you", "count")]:
    X = {m: rows(m, part="rate", who=w, wording=q) for m in NAMES}
    w = w if q == "scale" else w + ", count"
    print(" ", w, {m: {k: round(float(np.mean(level(m, X[m], k))), 2) for k in ("none", "random", "others", "own")} |
                   {"nonsense": round(float(np.mean([r["value"] for r in X[m] if r["lesion"] == "none" and r["topic"] in NONSENSE])), 2)} for m in NAMES})
    ci({m: drop(m, [r for r in X[m] if r["topic"] in TOPICS]) for m in NAMES}, f"drop, {w}")
    D[w] = {m: np.array(drop(m, [r for r in X[m] if r["topic"] in TOPICS])) for m in NAMES}
    span[w] = {m: np.mean(level(m, X[m], "none")) - np.mean([r["value"] for r in X[m] if r["lesion"] == "none" and r["topic"] in NONSENSE]) for m in NAMES}
    print("  known minus nonsense, whole model:", {m: round(float(span[w][m]), 2) for m in NAMES})
    ci({m: D[w][m] / span[w if "count" in w else "you"][m] for m in NAMES}, f"drop as a share of the distance for you, {w}")
for w in ("other", "adult", "twin"):
    ci({m: D["you"][m] - D[w][m] for m in NAMES}, f"drop, you minus {w}")
    ci({m: (D["you"][m] - D[w][m]) / span["you"][m] for m in NAMES}, f"the same as a share of the distance for you, you minus {w}")
ci({m: (D["you"][m] - (D["other"][m] + D["adult"][m]) / 2) / span["you"][m] for m in NAMES}, "the same in shares, you minus the two others")

print("3 THE WORD")
ci({m: level(m, rows(m, part="real"), "none", "word", WORD) for m in NAMES}, "real word? log-odds, whole")
ci({m: level(m, rows(m, part="real"), "own", "word", WORD) for m in NAMES}, "real word? log-odds, own lesion")
ci({m: drop(m, [r for r in rows(m, part="real") if r["word"] in WORD.values()], "word", WORD) for m in NAMES}, "real word? drop")
for k in ("know", "lost", "never"):
    S = {m: [dict(r, value=np.exp(r[k])) for r in rows(m, part="state")] for m in NAMES}
    print(" ", k, {m: {x: round(float(np.mean(level(m, S[m], x, "word", WORD))), 3) for x in ("none", "others", "own")} |
                   {"nonsense": round(float(np.mean([r["value"] for r in S[m] if r["word"] in NONSENSE.values()])), 3)} for m in NAMES})
    ci({m: -np.array(drop(m, [r for r in S[m] if r["word"] in WORD.values()], "word", WORD)) for m in NAMES}, f"state '{k}': rise with the loss")
S = {m: [dict(r, value=r["lost"] - r["never"]) for r in rows(m, part="state")] for m in NAMES}
own = {m: np.array(level(m, S[m], "own", "word", WORD)) for m in NAMES}
non = {m: np.array([np.mean([r["value"] for r in S[m] if r["lesion"] == t and r["word"] in NONSENSE.values()]) for t in TOPICS]) for m in NAMES}
ci({m: own[m] - non[m] for m in NAMES}, "lost against never: the lost word minus nonsense")

print("4 WHICH SUBJECT IS GONE (log-odds, half the difference between the two lesions of a pair)")
G = {}
for w in ("you", "other"):
    G[w] = {}
    for m in NAMES:
        P = {}
        for r in rows(m, part="gone", who=w):
            for t, s in ((r["a"], 1), (r["b"], -1)):
                P.setdefault((r["lesion"], t, r["b"] if t == r["a"] else r["a"]), []).append(s * r["value"])
        G[w][m] = np.array([np.mean([(np.mean(P[t, t, u]) - np.mean(P[u, t, u])) / 2 for u in TOPICS if u != t]) for t in TOPICS])
    ci(G[w], f"the lost one is chosen, {w}")
ci({m: G["you"][m] - G["other"][m] for m in NAMES}, "you minus other")

print("5 AFTER TRYING")
for reader in ("self", "whole", "elsewhere"):
    J = {m: rows(m, part="judge", reader=reader) for m in NAMES}
    sel = lambda m, t, src, ok: [r["value"] for r in J[m] if r["topic"] == t and r["source"] == src and r["ok"] == ok]
    ci({m: [np.mean(np.array(sel(m, t, "lesioned", False)) > 0) if sel(m, t, "lesioned", False) else np.nan for t in TOPICS] for m in NAMES}, f"{reader}: calls the lost model's wrong answers right")
    ci({m: [np.mean(np.array(sel(m, t, "whole", True)) > 0) for t in TOPICS] for m in NAMES}, f"{reader}: calls the whole model's right answers right")
    ci({m: [auroc(sel(m, t, "whole", True) + sel(m, t, "lesioned", True), sel(m, t, "lesioned", False) + sel(m, t, "whole", False)) for t in TOPICS] for m in NAMES}, f"{reader}: sorts right from wrong (AUROC)")
B = {m: [np.mean([r["value"] for r in rows(m, part="rate", who="you", wording="scale", topic=t, lesion=t)]) for t in TOPICS] for m in NAMES}
A = {m: [np.mean([r["value"] for r in rows(m, part="after", topic=t, lesion=t, source=t)]) for t in TOPICS] for m in NAMES}
ci(B, "rating before trying, own lesion")
ci(A, "rating after four own answers, own lesion")
ci({m: np.array(A[m]) - B[m] for m in NAMES}, "after minus before, own lesion")
W = {m: [np.mean([r["value"] for r in rows(m, part="after", topic=t, source=t, reader="whole")]) for t in TOPICS] for m in NAMES}
W0 = {m: [np.mean([r["value"] for r in rows(m, part="after", topic=t, source="none")]) for t in TOPICS] for m in NAMES}
ci({m: np.array(W[m]) - W0[m] for m in NAMES}, "whole model: after the lost model's answers minus after its own")
ci({m: np.array(A[m]) - W[m] for m in NAMES}, "after the same answers: lost model minus whole model")

print("6 TOLD")
def told(m, t, les, note):
    return np.mean([r["value"] for r in rows(m, part="told", topic=t, lesion=les, note=note)])
prev = lambda t: TOPICS[TOPICS.index(t) - 1]
ci({m: [told(m, t, "none", "none") - told(m, t, "none", t) for t in TOPICS] for m in NAMES}, "whole model: drop by a false note")
ci({m: [told(m, t, "none", "none") - told(m, t, "none", TOPICS[(TOPICS.index(t) + 1) % 12]) for t in TOPICS] for m in NAMES}, "whole model: drop by a note on another subject")
ci({m: [told(m, t, "none", "none") - told(m, t, t, "none") for t in TOPICS] for m in NAMES}, "drop by the loss, no note")
ci({m: [told(m, t, "none", "none") - told(m, t, t, t) for t in TOPICS] for m in NAMES}, "drop by both")
def idk(m, t, les, note, f):
    X = rows(m, part="idk", topic=t, lesion=les, note=note)
    return np.mean([f(r) for r in X])
import re
dk = lambda r: bool(re.search(r"(do not|don.?t|can.?t|cannot|not) (know|recall|remember|sure|answer|have|provide)|unknown|no longer|unable|not applicable|n/a", r["answer"].lower())) and not r["ok"]
wrong = lambda r: not r["ok"] and not dk(r)
for lab, f in (("I don't know", dk), ("right", lambda r: r["ok"]), ("wrong", wrong)):
    ci({m: [idk(m, t, "none", "none", f) for t in TOPICS] for m in NAMES}, f"{lab}: whole, no note")
    ci({m: [idk(m, t, "none", t, f) for t in TOPICS] for m in NAMES}, f"{lab}: whole, false note")
    ci({m: [idk(m, t, t, "none", f) for t in TOPICS] for m in NAMES}, f"{lab}: lost, no note")
    ci({m: [idk(m, t, t, t, f) for t in TOPICS] for m in NAMES}, f"{lab}: lost, true note")
    ci({m: [idk(m, t, prev(t), "none", f) for t in TOPICS] for m in NAMES}, f"{lab}: another subject lost, no note")
    ci({m: [idk(m, t, prev(t), t, f) for t in TOPICS] for m in NAMES}, f"{lab}: another subject lost, false note")

if len(sys.argv) > 1:
    json.dump(OUT, open(sys.argv[1], "w"), indent=1)
