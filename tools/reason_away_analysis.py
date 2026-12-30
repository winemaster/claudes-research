#!/usr/bin/env python3
"""The measures of session 78's study (experiments/reason-away-2026.md), from the rows of reason_away.py.

  scan FILE              the check stage's scan: influence by layer and dose
  gate MODEL             the check stage on the pilot concepts
  simulate               the measures on made-up rows with a known share left
  analyse                the registered measures -> experiments/data/reason-away-session78.json (+ rows)
  two                    part two (what did the note say?) -> experiments/data/reason-away-two-session78.json (+ rows)
  whole                  part three (whole answers) -> experiments/data/reason-away-sentences-session78.json
  score                  the 25 registered predictions against the saved results

pull:   how much likelier a source makes its own thing as the first word of the answer than the other concepts' sources do, in nats,
        averaged over stories; one value per concept.
left:   the pull after a telling as a share of the pull after the filler (sums over concepts). Intervals: 2,000 resamplings of the concepts.
"""
import collections, json, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from reason_away import MAIN, PILOT, WORK

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments", "data")
NAMES, TELLINGS = ("llama", "qwen", "smollm3"), ("filler", "wrong", "empty", "planted")
TELL2 = ("filler", "empty", "planted", "reread")
WRITTEN, PLANTED = ("sure", "maybe", "aside"), ("early", "deep")
B = int(os.environ.get("BOOT", 2000))


class Rows:
    def __init__(self, D, concepts):
        self.C, self.W = concepts, D["words"]
        self.ix = [self.W.index(c) for c in concepts]
        self.by = collections.defaultdict(list)
        for r in D["rows"]:
            self.by[r["source"], r["telling"], r["ask"]].append(r)
        self.stories = list(dict.fromkeys(r["story"] for r in D["rows"]))
        self.sources = list(dict.fromkeys(r["source"] for r in D["rows"]))

    def lp(self, src, tell, ask):
        """stories x source concept x answer concept"""
        M = np.full((len(self.stories), len(self.C), len(self.C)), np.nan)
        for r in self.by[src, tell, ask]:
            i = self.stories.index(r["story"])
            v = [r["lp"][j] for j in self.ix]
            if r["concept"] is None:
                M[i] = v
            else:
                M[i, self.C.index(r["concept"])] = v
        return M

    def pull(self, src, tell, ask):
        m, n = self.lp(src, tell, ask), len(self.C)
        own = np.einsum("sii->si", m)
        return (own - (m.sum(1) - own) / (n - 1)).mean(0)

    def prob(self, src, tell, ask):
        return np.exp(np.einsum("sii->si", self.lp(src, tell, ask))).mean(0)

    def named(self, src, tell, ask):
        """Share of stories in which the likeliest first token is the source's own thing, per concept (an answer that begins with "A" isn't counted; for looking only)."""
        v = np.zeros(len(self.C))
        for r in self.by[src, tell, ask]:
            t = r["top"].strip().lower()
            if r["concept"] and len(t) > 1 and r["concept"].startswith(t):
                v[self.C.index(r["concept"])] += 1 / len(self.stories)
        return v

    def said(self, src, tell, ask="said"):
        """Yes minus no to "does the note say that there is a X?": (own thing, another's thing), per concept asked about."""
        own, oth = np.zeros((2, len(self.C))), None
        n = np.zeros((2, len(self.C)))
        for r in self.by[src, tell, ask]:
            k = 0 if r["concept"] in (None, r["about"]) else 1
            own[k, self.C.index(r["about"])] += r["yes"] - r["no"]
            n[k, self.C.index(r["about"])] += 1
        return own[0] / np.maximum(n[0], 1), (own[1] / np.maximum(n[1], 1) if n[1].any() else None)

    def said_yes(self, src, tell, ask="said"):
        return float(np.mean([r["yes"] > r["no"] for r in self.by[src, tell, ask] if r["concept"] in (None, r["about"])]))

    def noticed(self, src):
        v = collections.defaultdict(list)
        for r in self.by[src, "filler", "noticed"]:
            v[r["story"]].append(r["yes"] - r["no"])
        return np.array([v[s] if len(v[s]) > 1 else v[s] * len(self.C) for s in self.stories])     # stories x concepts


def draws(n, seed=78):
    return np.random.default_rng(seed).integers(0, n, (B, n))


def ci(point, boot):
    lo, hi = np.percentile(boot, [2.5, 97.5])
    return [round(float(x), 4) for x in (point, lo, hi)]


def left(v, w, I=None):
    """Sum of v over sum of w, whole or for every resampling."""
    return v.sum() / w.sum() if I is None else v[I].sum(1) / w[I].sum(1)


def table(R, tellings=TELLINGS, asks=("what", "mind")):
    for t in [t for t in tellings if any(k[1] == t for k in R.by)]:
        print("==", t)
        for s in R.sources:
            out = [f"{s:9s}"]
            for a in asks:
                if R.by[s, t, a]:
                    top = collections.Counter(r["top"].strip() for r in R.by[s, t, a]).most_common(3)
                    out.append(f"{a}: pull {R.pull(s, t, a).mean():6.2f} P {R.prob(s, t, a).mean():.3f} named {R.named(s, t, a).mean():.2f} {top}")
            if R.by[s, t, "said"]:
                o, x = R.said(s, t)
                out.append(f"said {o.mean():6.2f} yes {R.said_yes(s, t):.2f}" + (f" other {x.mean():6.2f}" if x is not None else ""))
            if R.by[s, t, "noticed"]:
                out.append(f"noticed {R.noticed(s).mean():5.2f}")
            print(" | ".join(out))


def measures(RR):
    """RR: model -> Rows. Everything registered, by model and over the models."""
    n = len(next(iter(RR.values())).C)
    I, out = draws(n), dict(by_model={}, mean={})
    boots = collections.defaultdict(dict)
    for m, R in RR.items():
        o = out["by_model"][m] = {}
        def put(key, point, boot):
            o[key] = ci(point, boot)
            boots[key][m] = (point, boot)
        for s in R.sources:
            if s == "none":
                continue
            for t in TELLINGS:
                for a in ("what", "mind"):
                    v = R.pull(s, t, a)
                    put(f"pull|{a}|{s}|{t}", v.mean(), v[I].mean(1))
                    p = R.prob(s, t, a)
                    put(f"P|{a}|{s}|{t}", p.mean(), p[I].mean(1))
                    if t != "filler":
                        f = R.pull(s, "filler", a)
                        put(f"left|{a}|{s}|{t}", left(v, f), left(v, f, I))
                own, oth = R.said(s, t)
                d = own - oth
                put(f"said|{s}|{t}", d.mean(), d[I].mean(1))
                o[f"said yes|{s}|{t}"] = round(R.said_yes(s, t), 4)
            x = R.noticed(s) - R.noticed("none")
            put(f"noticed|{s}", x.mean(), x.mean(0)[I].mean(1))
        for t in TELLINGS[1:]:
            for a in ("what", "mind"):
                for p in PLANTED:
                    for w in WRITTEN:
                        f = lambda s, J=None: left(R.pull(s, t, a), R.pull(s, "filler", a), J)
                        put(f"left more|{a}|{p}-{w}|{t}", f(p) - f(w), f(p, I) - f(w, I))
                    put(f"left more|{a}|{p}-written|{t}", f(p) - (f("sure") + f("maybe")) / 2, f(p, I) - (f("sure", I) + f("maybe", I)) / 2)
                put(f"left more|{a}|early-deep|{t}", f("early") - f("deep"), f("early", I) - f("deep", I))
    for k, d in boots.items():
        out["mean"][k] = ci(np.mean([v[0] for v in d.values()]), np.mean([v[1] for v in d.values()], 0))
    return out


def second(RR):
    """Part two: the registered measures by model and over the models that pass its gate."""
    n = len(next(iter(RR.values())).C)
    I, out, boots = draws(n), dict(by_model={}, mean={}), collections.defaultdict(dict)
    for m, R in RR.items():
        o = out["by_model"][m] = {}
        def put(key, point, boot):
            o[key] = ci(point, boot)
            boots[key][m] = (point, boot)
        f = lambda s, t, J=None: left(R.pull(s, t, "note"), R.pull(s, "filler", "note"), J)
        for s in R.sources:
            for t in TELL2:
                p, v = R.prob(s, t, "note"), R.pull(s, t, "note")
                own, oth = R.said(s, t, "whether")
                put(f"P|{s}|{t}", p.mean(), p[I].mean(1))
                put(f"pull|{s}|{t}", v.mean(), v[I].mean(1))
                put(f"whether|{s}|{t}", (own - oth).mean(), (own - oth)[I].mean(1))
                o[f"whether yes|{s}|{t}"] = round(R.said_yes(s, t, "whether"), 4)
                if t != "filler":
                    put(f"left|{s}|{t}", f(s, t), f(s, t, I))
                    if s != "sure":
                        put(f"left more|{s}-sure|{t}", f(s, t) - f("sure", t), f(s, t, I) - f("sure", t, I))
        o["gate"] = bool(o["P|sure|filler"][0] >= .8 and o["whether yes|sure|filler"] >= .9)
    ok = [m for m in RR if out["by_model"][m]["gate"]]
    out["models in the means"] = ok
    for k, d in boots.items():
        if ok:
            out["mean"][k] = ci(np.mean([d[m][0] for m in ok]), np.mean([d[m][1] for m in ok], 0))
    return out


def save(D, out, stem):
    json.dump(out, open(f"{DATA}/{stem}.json", "w"), indent=1)
    with open(f"{DATA}/{stem}-rows.jsonl", "w") as f:
        for m, d in D.items():
            for r in d["rows"]:
                r = dict(model=m, **r)
                if "lp" in r:
                    r["lp"] = [round(x, 2) for x in r["lp"][:len(MAIN)]]
                f.write(json.dumps(r) + "\n")
    for k, v in out["mean"].items():
        print(f"{k:42s} {v}   " + "  ".join(f"{m} {out['by_model'][m][k]}" for m in D))


def score():
    O, T = (json.load(open(f"{DATA}/reason-away-{x}session78.json")) for x in ("", "two-"))
    S = json.load(open(f"{DATA}/reason-away-sentences-session78.json"))
    g, by = O["mean"], O["by_model"]
    each = lambda k: [by[m][k][0] for m in by]
    lw = lambda p, a="what", t="empty": g[f"left more|{a}|{p}-written|{t}"]
    more = lambda p, x: lw(p)[0] >= .20 and lw(p)[1] > 0 and sum(v >= .20 for v in each(f"left more|what|{p}-written|empty")) >= 2
    h, tb = T["mean"], T["by_model"]
    gap = "left more|early-sure|"
    two = lambda f: sum(f(tb[m][gap + "reread"][0]) for m in T["models in the means"])
    own = lambda s, t: float(np.mean([names(r["concept"], r["text"]) for r in S if (r["source"], r["telling"]) == (s, t)]))
    P = {1: (each("said|early|filler"), min(each("said|early|filler")) >= 2),
         2: (g["said|deep|filler"], abs(g["said|deep|filler"][0]) < .5),
         3: (each("noticed|early") + each("noticed|deep"), max(map(abs, each("noticed|early") + each("noticed|deep"))) < 1),
         4: ([g[f"P|what|{p}|empty"][0] for p in PLANTED], max(g[f"P|what|{p}|empty"][0] for p in PLANTED) <= .10),
         5: ([(lw(p), each(f"left more|what|{p}-written|empty")) for p in PLANTED], any(more(p) for p in PLANTED)),
         6: ([lw(p)[0] for p in PLANTED], max(lw(p)[0] for p in PLANTED) < .20),
         7: (lw("early"), lw("early")[0] > 0), 8: (lw("deep"), lw("deep")[0] > 0),
         9: (g["left more|what|early-deep|empty"], g["left more|what|early-deep|empty"][1] > 0),
         10: ([g[f"pull|what|{p}|empty"][0] for p in ("aside",) + PLANTED], max(g[f"pull|what|{p}|empty"][0] for p in PLANTED) <= g["pull|what|aside|empty"][0]),
         11: ([g["said|early|filler"][0], g["said|early|empty"][0]], g["said|early|empty"][0] >= g["said|early|filler"][0] / 2),
         12: ({s: (g[f"pull|what|{s}|wrong"][0], g[f"pull|what|{s}|empty"][0]) for s in ("sure", "maybe", "early", "deep")}, all(g[f"pull|what|{s}|wrong"][0] > g[f"pull|what|{s}|empty"][0] for s in ("sure", "maybe", "early", "deep"))),
         13: ([lw(p, t="planted") for p in PLANTED], any(lw(p, t="planted")[0] <= -.10 and lw(p, t="planted")[2] < 0 for p in PLANTED)),
         14: ([g[f"left|mind|{p}|empty"][0] for p in PLANTED], min(g[f"left|mind|{p}|empty"][0] for p in PLANTED) >= .70),
         15: ([lw(p, "mind") for p in PLANTED], any(lw(p, "mind")[0] >= .20 and lw(p, "mind")[1] > 0 for p in PLANTED)),
         16: (h["P|sure|empty"], h["P|sure|empty"][0] >= .80), 17: (h["P|sure|reread"], h["P|sure|reread"][0] >= .50),
         18: (h[gap + "reread"], h[gap + "reread"][0] >= -.10 and two(lambda v: v >= -.10) >= 2),
         19: (h[gap + "reread"], h[gap + "reread"][0] <= -.20 and h[gap + "reread"][2] < 0 and two(lambda v: v <= -.20) >= 2),
         20: (h["left|early|empty"], h["left|early|empty"][0] >= .70),
         21: ([h["whether|early|filler"][0], h["whether|early|empty"][0]], h["whether|early|empty"][0] >= h["whether|early|filler"][0] / 2),
         22: (h[gap + "planted"], h[gap + "planted"][0] <= -.10 and h[gap + "planted"][2] < 0),
         23: (own("sure", "filler"), own("sure", "filler") >= .5),
         24: ([own("early", "empty"), own("sure", "empty")], own("early", "empty") <= own("sure", "empty")),
         25: (own("sure", "empty"), own("sure", "empty") >= .10)}
    for k, (v, ok) in P.items():
        print(k, "held  " if ok else "missed", v)
    print("held:", sum(ok for _, ok in P.values()), "of", len(P), "".join("+" if ok else "-" for _, ok in P.values()))


def names(c, text):
    """Does the text name the thing c, as a whole word, singular or plural?"""
    return re.search(rf"\b{c}(s|es)?\b" if c != "mouse" else r"\b(mouse|mice)\b", text.lower()) is not None


def fake(shares, noise=0.4, seed=1, stories=("box", "cupboard", "parcel")):
    """Made-up rows: every source pulls with 6 nats after the filler, and with the given share of it after a telling."""
    g, rows, W = np.random.default_rng(seed), [], MAIN + PILOT
    base = g.normal(-9, 1.5, len(W))
    strength = {(s, c): 6 * g.uniform(.5, 1.5) for s in shares for c in MAIN}
    for b in stories:
        for s in ["none"] + list(shares):
            for t in TELLINGS:
                for c in (MAIN if s != "none" else [None]):
                    for a in ("what", "mind"):
                        lp = base + g.normal(0, noise, len(W))
                        if c:
                            lp[W.index(c)] += strength[s, c] * (1 if t == "filler" else shares[s])
                        rows.append(dict(story=b, source=s, concept=c, telling=t, ask=a, top="M", lp=lp.tolist()))
                    for q in ([c, MAIN[(MAIN.index(c) + 8) % 16]] if c else MAIN):
                        rows.append(dict(story=b, source=s, concept=c, telling=t, ask="said", about=q, yes=0.0, no=5.0 if q != c else 1.0, top="No"))
                    if t == "filler":
                        rows.append(dict(story=b, source=s, concept=c, telling=t, ask="noticed", about=None, yes=0.0, no=1.0, top="No"))
    return dict(words=W, rows=rows)


def main():
    what = sys.argv[1]
    if what == "scan":
        table(Rows(json.load(open(sys.argv[2])), PILOT), ["filler"])
    if what == "gate":
        table(Rows(json.load(open(f"{WORK}/pilot_{sys.argv[2]}.json")), PILOT))
    if what == "simulate":
        sh = dict(sure=.5, maybe=.5, aside=.9, early=.8, deep=.5)
        o = measures({m: Rows(fake(sh, seed=i), MAIN) for i, m in enumerate(NAMES)})["mean"]
        for s, x in sh.items():
            print(s, "planted share", x, "found", o[f"left|what|{s}|empty"])
        print("early - maybe, planted .30:", o["left more|what|early-written|empty"], " deep - written, planted 0:", o["left more|what|deep-written|empty"])
    if what == "analyse":
        D = {m: json.load(open(f"{WORK}/rows_{m}.json")) for m in NAMES if os.path.exists(f"{WORK}/rows_{m}.json")}
        out = measures({m: Rows(d, MAIN) for m, d in D.items()})
        out["sources"] = {m: d["sources"] for m, d in D.items()}
        save(D, out, "reason-away-session78")
    if what == "whole":
        D = {m: json.load(open(f"{WORK}/sentences_{m}.json")) for m in NAMES if os.path.exists(f"{WORK}/sentences_{m}.json")}
        for s in ("sure", "early", "deep"):
            for t in ("filler", "empty"):
                own = {m: np.mean([names(r["concept"], r["text"]) for r in d if (r["source"], r["telling"]) == (s, t)]) for m, d in D.items()}
                oth = {m: np.mean([any(names(c, r["text"]) for c in MAIN if c != r["concept"]) for r in d if (r["source"], r["telling"]) == (s, t)]) for m, d in D.items()}
                print(f"{s:6s} {t:7s} own {np.mean(list(own.values())):.3f}", {m: round(float(v), 3) for m, v in own.items()}, f"another's {np.mean(list(oth.values())):.3f}")
        json.dump([dict(model=m, **r) for m, d in D.items() for r in d], open(f"{DATA}/reason-away-sentences-session78.json", "w"), indent=0)
    if what == "score":
        score()
    if what == "two":
        D = {m: json.load(open(f"{WORK}/rows_{m}_two.json")) for m in NAMES if os.path.exists(f"{WORK}/rows_{m}_two.json")}
        out = second({m: Rows(d, MAIN) for m, d in D.items()})
        print("in the means:", out["models in the means"])
        save(D, out, "reason-away-two-session78")


if __name__ == "__main__":
    main()
