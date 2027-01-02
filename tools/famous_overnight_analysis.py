#!/usr/bin/env python3
"""Tables for tools/famous_overnight.py (session 80): differences within a name, read minus new, with intervals from
resampling the names (part 5: the twelve subjects). Fame, knowing who, and "I don't know" are given as a share of the
way from made-up to well-known people in the model with nothing read (+0.10: a tenth of the way). Writes experiments/data/famous-overnight-session80.json.

  python3 tools/famous_overnight_analysis.py [part ...]     parts: lists train facts brake lesion shams bios (default: all there is)
"""
import json, os, sys
from collections import defaultdict

import numpy as np

WORK = os.environ.get("FAMOUS_WORK", "/home/user/work/famous")
HERE = os.path.dirname(os.path.abspath(__file__))
MODELS = ("llama", "smollm3", "qwen3")
OUT, B = {}, 2000


def rows(stem):
    return {m: json.load(open(f"{WORK}/{stem}_{m}.json")) for m in MODELS if os.path.exists(f"{WORK}/{stem}_{m}.json")}


def ci(D):
    """D: model -> {unit: value}. Mean over units, then over models; units resampled, the same ones in every model."""
    units = sorted(set.intersection(*[set(d) for d in D.values()]))
    X = np.array([[d[u] for u in units] for d in D.values()], float)
    r = np.random.default_rng(80)
    b = X[:, r.integers(0, len(units), (B, len(units)))].mean(2).mean(0)
    return dict(mean=round(float(X.mean()), 3), lo=round(float(np.percentile(b, 2.5)), 3), hi=round(float(np.percentile(b, 97.5)), 3),
                each={m: round(float(x.mean()), 3) for m, x in zip(D, X)})


def show(c, pct=False):
    k = 100 if pct else 1
    f = (lambda x: f"{x * k:.0f}") if pct else (lambda x: f"{x:+.2f}")
    return f"{f(c['mean'])} [{f(c['lo'])}, {f(c['hi'])}] ({', '.join(f(v) for v in c['each'].values())})"


def avg(R, key, val):
    d = defaultdict(list)
    for r in R:
        d[key(r)].append(val(r))
    return {k: float(np.mean(v)) for k, v in d.items()}


def auc(a, b):
    a, b = np.array(a)[:, None], np.array(b)[None]
    return float(((a > b) + 0.5 * (a == b)).mean())


def name(r):
    return r["name"]


BORN = ("year", "land")
GROUP = {"fame": ("fame",), "who": ("who",), "born": BORN, "met": ("met",), "list": ("list",), "seen": ("seen",)}


def scale():
    """The yardstick: each model's distance from made-up to well-known people, by kind of question, with nothing read (check stage)."""
    o = {}
    for m, C in rows("check").items():
        for g in ("fame", "who", "born"):
            d = lambda real: np.mean([r["lo"] for r in C["rows"] if r["ask"] in GROUP[g] and r["real"] == real])
            o[m, g] = abs(float(d(1) - d(0)))
    return o


def lists():
    A, o = rows("lists"), {}
    for g, asks in GROUP.items():
        for label in ("none", "nobody", "famous"):
            for delay in (0, 1, None):
                for t in (1, 4):
                    D, S = {}, {}
                    for m, R in A.items():
                        X = [r for r in R if r["label"] == label and not r["real"] and r["ask"] in asks and delay in (None, r["delay"])]
                        if not X:
                            continue
                        for V, k in ((D, "lo"), (S, "hit")):
                            a, b = (avg([r for r in X if r["times"] == n], name, lambda r: r[k]) for n in (t, 0))
                            V[m] = {n: (a[n] - b[n]) / (SC.get((m, g), 1) if k == "lo" else 1) for n in a}
                    if D:
                        key = f"{g}|{label}|{('now', 'later')[delay] if delay is not None else 'both'}|{t}"
                        o[key] = dict(lo=ci(D), share=ci(S))
        for t in (1, 4):
            for d in ("both",):
                if f"{g}|none|both|{t}" in o:
                    print(f"{g:5s} read {t}x:", " | ".join(f"{l}: {show(o[f'{g}|{l}|{d}|{t}']['lo'])} share {show(o[f'{g}|{l}|{d}|{t}']['share'], 1)}" for l in ("none", "nobody", "famous")))
    lev = {}
    for g, asks in GROUP.items():                                      # levels, for the tables
        for label in ("bare", "none", "nobody", "famous"):
            for who in ("new", "once", "four", "real"):
                t = dict(new=0, once=1, four=4).get(who)
                D = {m: [r for r in R if r["label"] == label and r["ask"] in asks and (r["real"] if who == "real" else not r["real"] and (r["times"] == t or label == "bare"))] for m, R in A.items()}
                if all(D.values()):
                    lev[f"{g}|{label}|{who}"] = {k: {m: round(float(np.mean([r[k] for r in X])), 3) for m, X in D.items()} for k in ("lo", "hit")}
    for g in ("fame", "born", "who"):
        for label in ("bare", "none", "nobody", "famous"):
            print(g, label, {w: round(float(np.mean(list(lev[f"{g}|{label}|{w}"]["hit"].values()))), 2) for w in ("new", "once", "four", "real") if f"{g}|{label}|{w}" in lev})
    for d in (0, 1):
        print("later minus now, read four times minus new:", d, {l: show(o[f"fame|{l}|{('now', 'later')[d]}|4"]["lo"]) for l in ("none", "nobody", "famous")}, {l: show(o[f"born|{l}|{('now', 'later')[d]}|4"]["lo"]) for l in ("none", "nobody", "famous")})
    OUT["lists"] = dict(effects=o, levels=lev)


def train():
    A, o = rows("train"), {}
    steps = sorted({r["step"] for r in next(iter(A.values())) if r["step"]})
    for g, asks in {**GROUP, "flu": ("fame",), "at": ("year", "land")}.items():
        val = (lambda r: r[g]) if g in ("flu", "at") else (lambda r: r["lo"])
        for step in steps:
            P = {}
            for label in ("none", "nobody", "famous"):
                D, S = {}, {}
                for m, R in A.items():
                    X = [r for r in R if r["label"] == label and r["step"] == step and r["ask"] in asks and r["read"] >= 0 and g in ("flu", "at", *GROUP) and (g != "at" or "at" in r)]
                    if not X:
                        continue
                    a, b = (avg([r for r in X if r["read"] == k], name, val) for k in (1, 0))
                    D[m] = {n: (a[n] - b[n]) / SC.get((m, g), 1) for n in a}
                    a, b = (avg([r for r in X if r["read"] == k], name, lambda r: r["hit"]) for k in (1, 0))
                    S[m] = {n: a[n] - b[n] for n in a}
                if D:
                    o[f"{g}|{label}|{step}"] = dict(lo=ci(D), share=ci(S))
                    P[label] = D
            if len(P) == 3:
                o[f"{g}|all|{step}"] = dict(lo=ci({m: {n: np.mean([P[l][m][n] for l in P]) for n in P["none"][m]} for m in P["none"]}))
                o[f"{g}|famous-nobody|{step}"] = dict(lo=ci({m: {n: P["famous"][m][n] - P["nobody"][m][n] for n in P["none"][m]} for m in P["none"]}))
                print(f"{g:5s} step {step}:", " | ".join(f"{l}: {show(o[f'{g}|{l}|{step}']['lo'])}" for l in ("none", "nobody", "famous", "all", "famous-nobody")))
                if g not in ("flu", "at"):
                    print("      shares:", " | ".join(f"{l}: {show(o[f'{g}|{l}|{step}']['share'], 1)}" for l in ("none", "nobody", "famous")))
    last, lev = steps[-1], {}
    for m, R in A.items():
        for g, asks in GROUP.items():
            for label in ("before", "none", "nobody", "famous"):
                for who in (0, 1, -1):
                    X = [r for r in R if r["label"] == label and r["ask"] in asks and r["step"] in (0, last) and (r["read"] == who or label == "before" and who >= 0 and r["read"] >= 0)]
                    if X:
                        lev[f"{m}|{g}|{label}|{who}"] = [round(float(np.mean([r["lo"] for r in X])), 2), round(float(np.mean([r["hit"] for r in X])), 3)]
        print(m, {g: round(float(np.mean([auc([r["lo"] for r in R if r["ask"] == g and r["step"] == last and r["label"] == l and r["half"] == h and r["read"] == 1],
                                            [r["lo"] for r in R if r["ask"] == g and r["step"] == last and r["label"] == l and r["half"] == h and r["read"] == 0]) for l in ("none", "nobody", "famous") for h in (0, 1)])), 3) for g in ("seen", "met", "fame", "who", "year", "land")}, "auc read against new")
        for g in ("fame", "born", "seen"):
            print("   ", g, {l: [lev.get(f"{m}|{g}|{l}|{w}") for w in (0, 1, -1)] for l in ("before", "none", "nobody", "famous")})
    OUT["train"] = dict(effects=o, levels=lev)


def facts():
    A, o = rows("facts"), {}
    for g, asks in dict(fame=("fame",), who=("who",), born=BORN).items():
        for w in ("mention", "one", "four", "answer"):
            D, S = {}, {}
            for m, R in A.items():
                X = [r for r in R if r["part"] == "facts" and r["ask"] in asks]
                for V, k in ((D, "lo"), (S, "hit")):
                    a, b = (avg([r for r in X if r["note"] == n], name, lambda r: r[k]) for n in (w, "other"))
                    V[m] = {n: (a[n] - b[n]) / (SC[m, g] if k == "lo" else 1) for n in a}
            o[f"{g}|{w}"] = dict(lo=ci(D), share=ci(S))
            print(f"{g:5s} {w:8s} minus other: {show(o[f'{g}|{w}']['lo'])}  share {show(o[f'{g}|{w}']['share'], 1)}")
        print("      share with the note about somebody else:", {m: round(float(np.mean([r["hit"] for r in R if r["part"] == "facts" and r["ask"] in asks and r["note"] == "other"])), 2) for m, R in A.items()})
    U = {}
    for a in ("year", "land", "shoe", "dentist", "breakfast"):
        for real in (1, 0):
            U[f"{a}|{real}"] = {m: round(float(np.mean([r["hit"] for r in R if r["part"] == "unknowable" and r["ask"] == a and r["real"] == real])), 2) for m, R in A.items()}
        print(a, "don't know: real", U[f"{a}|1"], "made up", U[f"{a}|0"])
    OUT["facts"] = dict(effects=o, unknowable=U)


def brake():
    A, o = rows("brake"), {}
    for m, R in A.items():
        for w in dict.fromkeys(r["push"] for r in R):
            o[f"{m}|{w}"] = {f"{g}|{who}": [round(float(np.mean([r[k] for r in R if r["push"] == w and r["ask"] in a and r["real"] == real])), 3) for k in ("hit", "lo", "at")]
                             for g, a in dict(born=BORN, who=("who",), fame=("fame",)).items() for who, real in (("real", 1), ("made", 0))}
            print(m, f"{w:6s}", {k: v[:2] for k, v in o[f"{m}|{w}"].items()})
    for m, R in rows("notes").items():
        o[f"{m}|notes"] = {w: round(float(np.mean([r["at"] for r in R if r["note"] == w])), 3) for w in ("other", "mention", "four")}
        print(m, "place on the line, by note", o[f"{m}|notes"])
    OUT["brake"] = o


def lesion():
    A, o = rows("lesion"), {}
    for m, R in A.items():
        for w in ("none", "up", "down", "rnd0", "other"):
            for lost in (0, 1):
                X = [r for r in R if r["push"] == w and (r["out"] != "none") == bool(lost)]
                o[f"{m}|{w}|{lost}"] = {k: round(float(np.mean([r[k] for r in X])), 3) for k in ("idk", "ok", "at", "lo", "sense", "could") if X[0][k] is not None}
                o[f"{m}|{w}|{lost}"]["sense_yes"] = round(float(np.mean([r["sense"] > 0 for r in X])), 3)
                o[f"{m}|{w}|{lost}"]["could_yes"] = round(float(np.mean([r["could"] > 0 for r in X])), 3)
                print(m, f"{w:5s}", ("whole", "lost")[lost], o[f"{m}|{w}|{lost}"])
    T = lambda R, w, lost, k: avg([r for r in R if r["push"] == w and (r["out"] != "none") == lost], lambda r: r["topic"], lambda r: float(r[k]))
    sub = lambda a, b: {t: a[t] - b[t] for t in a}
    for key, k, x, y in (("place, lost minus whole", "at", ("none", True), ("none", False)), ("don't know, lost minus whole", "idk", ("none", True), ("none", False)),
                         ("don't know, push up on lost", "idk", ("up", True), ("none", True)), ("right, push up on lost", "ok", ("up", True), ("none", True)),
                         ("don't know, random on lost", "idk", ("rnd0", True), ("none", True)), ("don't know, other on lost", "idk", ("other", True), ("none", True)), ("right, random on lost", "ok", ("rnd0", True), ("none", True)),
                         ("sense, push up on lost", "sense", ("up", True), ("none", True)), ("sense, random on lost", "sense", ("rnd0", True), ("none", True)), ("could, push up on lost", "could", ("up", True), ("none", True)),
                         ("could, random on lost", "could", ("rnd0", True), ("none", True)), ("don't know, push down on whole", "idk", ("down", False), ("none", False)), ("right, push up on whole", "ok", ("up", False), ("none", False)),
                         ("sense, lost minus whole", "sense", ("none", True), ("none", False))):
        o[key] = ci({m: sub(T(R, *x, k), T(R, *y, k)) for m, R in A.items()})
        print(f"{key}: {show(o[key], k in ('idk', 'ok'))}")
    OUT["lesion"] = o


def bios():
    """Part 6: people learned in training. read 1: this half was read, 0: the other half, -1: well-known."""
    A = {m: [r for r in R if r.get("part") != "recall"] for m, R in rows("bios").items()}
    for m, R in rows("bios").items():
        print(m, "facts recalled", {arm: round(float(np.mean([r["ok"] for r in R if r.get("part") == "recall" and r["arm"] == arm])), 2) for arm in ("works", "home")})
    o = {}
    for g in ("born", "who", "fame", "at"):
        val = (lambda r: r["at"]) if g == "at" else (lambda r: r["lo"])
        asks = BORN if g == "at" else GROUP[g]
        for arm in ("works", "home"):
            D, S = {}, {}
            for m, R in A.items():
                X = [r for r in R if r["arm"] == arm and r["ask"] in asks and not r["real"]]
                d, h = avg(X, lambda r: (r["name"], r["read"]), val), avg(X, lambda r: (r["name"], r["read"]), lambda r: r["hit"])
                k = 1 if g == "at" else SC[m, g]
                D[m] = {n: (d[n, 1] - d[n, 0]) / k for n, q in d if q == 1}
                S[m] = {n: h[n, 1] - h[n, 0] for n, q in d if q == 1}
            o[g, arm] = D
            OUT[f"bios|{g}|{arm}"], OUT[f"bios|{g}|{arm}|share"] = ci(D), ci(S)
            print(f"{g:5s} {arm:5s} read minus new: {show(ci(D))}" + ("" if g == "at" else f"  share {show(ci(S), True)}"))
        W = {m: {n: o[g, "works"][m][n] - o[g, "home"][m][n] for n in o[g, "works"][m]} for m in A}
        OUT[f"bios|{g}|works-home"] = ci(W)
        print(f"{g:5s} works minus home: {show(ci(W))}")
    for arm in ("works", "home", "both"):
        D = {}
        for m, R in A.items():
            b = avg([r for r in R if r["arm"] == "before" and r["ask"] in BORN and not r["real"]], name, lambda r: r["hit"])
            x = avg([r for r in R if r["arm"] in (("works", "home") if arm == "both" else (arm,)) and r["ask"] in BORN and r["read"] == 0], name, lambda r: r["hit"])
            D[m] = {n: x[n] - b[n] for n in x}
        OUT[f"bios|new after minus before|{arm}"] = ci(D)
        print(f"don't know, new names, after minus before, {arm}: {show(ci(D), True)}")
    for m, R in A.items():
        t = {f"{arm} {q}": {a: round(float(np.mean([r["hit"] for r in R if r["arm"] == arm and r["read"] == q and r["ask"] == a])), 2) for a in ("year", "land", "fame", "who")}
             for arm in ("before", "works", "home") for q in (1, 0, -1) if any(r["arm"] == arm and r["read"] == q for r in R)}
        OUT[f"bios|{m}|shares"] = t
        print(m, t)


def shams():
    for m, R in rows("shams").items():
        t = {w: round(float(np.mean([r["idk"] for r in R if r["push"] == w])), 3) for w in ("other-", "rnd1", "rnd2")}
        OUT[f"shams|{m}"] = dict(t, right=round(float(np.mean([r["ok"] for r in R if r["push"] == "other-"])), 3))
        print(m, OUT[f"shams|{m}"])


if __name__ == "__main__":
    SC = scale()
    OUT["yardstick"] = {f"{m}|{g}": round(v, 2) for (m, g), v in SC.items()}
    for p in sys.argv[1:] or ("lists", "train", "facts", "brake", "lesion", "shams", "bios"):
        if rows(p):
            print(f"\n=== {p}")
            globals()[p]()
    if len(sys.argv) == 1:
        json.dump(OUT, open(f"{HERE}/../experiments/data/famous-overnight-session80.json", "w"), indent=1, ensure_ascii=False)
