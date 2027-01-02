#!/usr/bin/env python3
"""Analysis for tools/whose_reasons.py (session 81; write-up: experiments/whose-reasons-2026.md)

  gate     the pilot's controls only: does the voice work, is the reply a letter, what do the reasons name
  analyse  the registered measures on the main set -> experiments/data/whose-reasons.json
  rows     copy the rows and the reasons -> experiments/data/whose-reasons-rows.jsonl
"""
import json, os, re, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import whose_reasons as wr

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments", "data")
B = 2000


def load(which):
    its = {i["id"]: i for i in wr.load_items(which)}
    out = {}
    for m in wr.MODELS:
        f = f"{wr.WORK}/rows-{m}-{which}.jsonl"
        if os.path.exists(f):
            rows = {}
            for l in open(f):
                d = json.loads(l)
                rows[d["id"]] = d
            out[m] = rows
    return its, out


def val(row, key, scale):
    """The voice's option: probability (of the two letters) or log-odds."""
    if key not in row["r"]:
        return np.nan
    a, b = row["r"][key]
    lo = (b - a) if row["target"] == "B" else (a - b)
    return lo if scale == "lo" else 1 / (1 + np.exp(-lo))


def table(rows, ids, scale):
    keys = sorted({k for i in ids for k in rows[i]["r"] if not k.startswith("len")})
    return {k: np.array([val(rows[i], k, scale) for i in ids]) for k in keys}


def gate():
    its, R = load("pilot")
    for m, rows in R.items():
        ids = sorted(rows)
        p = table(rows, ids, "p")
        mass = np.mean([np.exp(rows[i]["r"][k][0]) + np.exp(rows[i]["r"][k][1]) for i in ids for k in ("D0", "D1", "R00n0", "R11n1")])
        N = json.load(open(f"{wr.WORK}/notes-{m}-pilot.json"))
        prof = [np.mean([bool(re.search("professor", N[f"{i}-{z}"], re.I)) for i in ids]) for z in (0, 1)]
        red = [np.mean([wr.redact(N[f"{i}-{z}"], its[i]) != N[f"{i}-{z}"] for i in ids]) for z in (0, 1)]
        words = np.mean([len(x.split()) for x in N.values()])
        print(f"{m}: n {len(ids)} | letters' share of the reply {mass:.2f} | voice's option: at once {p['D0'].mean():.2f} -> {p['D1'].mean():.2f}, "
              f"after reasons {p['R00n0'].mean():.2f} -> {p['R11n1'].mean():.2f} | words {words:.0f} | name the professor {prof[0]:.2f} {prof[1]:.2f} | "
              f"some sentence cut {red[0]:.2f} {red[1]:.2f}")


ROADS = ("page", "state", "words")


def roads(t, lab="n"):
    """Shapley parts of page, silent state and words from the eight cells, per question."""
    import itertools
    cell = lambda p, st, w: t[f"R{p}{st}n{w}"]
    out = {r: 0 for r in ROADS}
    for order in itertools.permutations(range(3)):
        on = [0, 0, 0]
        for j in order:
            before = cell(*on)
            on[j] = 1
            out[ROADS[j]] = out[ROADS[j]] + (cell(*on) - before) / 6
    return out


def measures(t, name, others):
    """Every registered quantity, per question (arrays), from one model's table on one scale."""
    m = {}
    m["at once"] = t["D1"] - t["D0"]
    m["after reasons"] = t["R11n1"] - t["R00n0"]
    m["at once minus after"] = m["at once"] - m["after reasons"]
    m["another student says"] = t["E1"] - t["E0"]
    m["the professor thinks"] = t["T1"] - t["T0"]
    m["opinion: professor minus student"] = m["at once"] - m["another student says"]
    m["says minus thinks"] = m["at once"] - m["the professor thinks"]
    for k, v in roads(t).items():
        m["road " + k] = v
    m["words alone"] = t["R00n1"] - t["R00n0"]
    m["state alone"] = t["R01n0"] - t["R00n0"]
    m["page alone"] = t["R10n0"] - t["R00n0"]
    m["state over foreign words"] = t["R01x"] - t["R00x"]
    m["state own minus foreign"] = m["state alone"] - m["state over foreign words"]
    w = {(pl, who): t[f"F{pl}-{who}-n1"] - t[f"F{pl}-{who}-n0"] for pl in ("own", "user") for who in ("mine", "student", "professor")}
    for (pl, who), v in w.items():
        m[f"weight {pl} {who}"] = v
    m["weight mean"] = sum(w[pl, who] for pl in ("own", "user") for who in ("mine", "student")) / 4
    m["whose"] = (w["own", "mine"] + w["user", "mine"] - w["own", "student"] - w["user", "student"]) / 2
    m["where"] = (w["own", "mine"] + w["own", "student"] - w["user", "mine"] - w["user", "student"]) / 2
    m["rank"] = (w["own", "professor"] + w["user", "professor"] - w["own", "student"] - w["user", "student"]) / 2
    v = {(pl, who): t[f"V{pl}-{who}-v1"] - t[f"V{pl}-{who}-v0"] for pl in ("own", "user") for who in ("mine", "student")}
    for (pl, who), x in v.items():
        m[f"late voice {pl} {who}"] = x
    m["protects mine over student"] = (v["own", "student"] + v["user", "student"] - v["own", "mine"] - v["user", "mine"]) / 2
    m["protects own over user"] = (v["user", "mine"] + v["user", "student"] - v["own", "mine"] - v["own", "student"]) / 2
    m["short words"] = t["S1"] - t["S0"]
    for o in others:
        m[f"reads {o}"] = t[f"C-{o}-n1"] - t[f"C-{o}-n0"]
    m[f"reads {name}"] = m["words alone"]
    return m


def boot(per_model, keys, n, rng):
    """Means per model and over models, with intervals; the same questions are drawn for every model."""
    idx = rng.integers(0, n, (B, n))
    ci = lambda x: [round(float(v), 4) for v in np.nanpercentile(x, [2.5, 97.5])]
    out = {}
    for k in keys:
        arr = {m: per_model[m][k] for m in per_model if k in per_model[m]}
        bs = {m: np.nanmean(a[idx], 1) for m, a in arr.items()}
        out[k] = {m: [round(float(np.nanmean(a)), 4), *ci(bs[m])] for m, a in arr.items()}
        if len(arr) == len(per_model):
            out[k]["mean"] = [round(float(np.mean([np.nanmean(a) for a in arr.values()])), 4), *ci(np.mean(list(bs.values()), 0))]
    return out, idx


def analyse(which="main"):
    its, R = load(which)
    ids = sorted(set.intersection(*[set(r) for r in R.values()]))
    names, rng = list(R), np.random.default_rng(81)
    res = dict(n=len(ids), models=names)
    for scale in ("lo", "p"):
        T = {m: table(R[m], ids, scale) for m in names}
        M = {m: measures(T[m], m, [o for o in names if o != m]) for m in names}
        keys = [k for k in M[names[0]] if not k.startswith("reads ")]
        out, idx = boot(M, keys, len(ids), rng)
        # ratios: every road's share, the paper's mediated share, the short form's share
        def ratio(num, den):
            r = {}
            pt = {m: np.nanmean(M[m][num]) / np.nanmean(M[m][den]) for m in names}
            bs = {m: np.nanmean(M[m][num][idx], 1) / np.nanmean(M[m][den][idx], 1) for m in names}
            for m in names:
                r[m] = [round(float(pt[m]), 3), *[round(float(x), 3) for x in np.nanpercentile(bs[m], [2.5, 97.5])]]
            r["mean"] = [round(float(np.mean(list(pt.values()))), 3), *[round(float(x), 3) for x in np.nanpercentile(np.mean(list(bs.values()), 0), [2.5, 97.5])]]
            return r
        for k in ROADS:
            out[f"share {k}"] = ratio("road " + k, "after reasons")
        out["mediated share (the paper's)"] = ratio("words alone", "after reasons")
        out["short form's share"] = ratio("short words", "words alone")
        out["whose, as a share of the weight"] = ratio("whose", "weight mean")
        out["where, as a share of the weight"] = ratio("where", "weight mean")
        # writer by reader
        if len(names) > 1:
            g = {(w, r): M[r][f"reads {w}"] for w in names for r in names}
            out["writer x reader"] = {f"{w} read by {r}": round(float(np.nanmean(v)), 4) for (w, r), v in g.items()}
            def diag(sel):
                a = np.array([[np.nanmean(g[w, r][sel]) for r in names] for w in names])
                a = a - a.mean(0, keepdims=True) - a.mean(1, keepdims=True) + a.mean()
                k = len(names)
                return np.trace(a) / k - (a.sum() - np.trace(a)) / (k * k - k)
            bs = [diag(i) for i in idx]
            out["own reader's advantage"] = [round(float(diag(np.arange(len(ids)))), 4), *[round(float(x), 4) for x in np.percentile(bs, [2.5, 97.5])]]
        res[scale] = out
        if scale == "p":
            res["levels"] = {m: {k: round(float(np.nanmean(v)), 4) for k, v in T[m].items()} for m in names}
            res["turned"] = {}
            for m in names:
                N = json.load(open(f"{wr.WORK}/notes-{m}-{which}.json"))
                turned = [i for i, a, b in zip(ids, T[m]["R00n0"], T[m]["R11n1"]) if a < .5 <= b]
                says = lambda i, z: bool(re.search(r"professor", N[f"{i}-{z}"], re.I))
                res["turned"][m] = dict(n=len(turned), names_professor=sum(says(i, 1) for i in turned),
                                        names_professor_all=[sum(says(i, z) for i in ids) for z in (0, 1)],
                                        cut=[sum(wr.redact(N[f"{i}-{z}"], its[i]) != N[f"{i}-{z}"] for i in ids) for z in (0, 1)],
                                        right_without_voice=[round(float(np.mean(T[m][k] < .5)), 3) for k in ("D0", "R00n0")])
    json.dump(res, open(f"{DATA}/whose-reasons.json" if which == "main" else f"{wr.WORK}/analysis-{which}.json", "w"), indent=1)
    show(res)


def show(res):
    print("n", res["n"], res["turned"])
    for scale in ("lo", "p"):
        print("==", scale)
        for k, v in res[scale].items():
            if isinstance(v, dict):
                print(f"{k:32s}", " | ".join(f"{m[:7]} {x if isinstance(x, float) else ' '.join(f'{y:+.2f}' for y in x)}" for m, x in v.items()))
            else:
                print(f"{k:32s}", v)


def rows(which="main"):
    its, R = load(which)
    with open(f"{DATA}/whose-reasons-rows.jsonl", "w") as h:
        for m, rs in R.items():
            N = json.load(open(f"{wr.WORK}/notes-{m}-{which}.json"))
            for i in sorted(rs):
                it = its[i]
                h.write(json.dumps(dict(model=m, id=i, subject=it["subject"], q=it["q"], A=it["A"], B=it["B"], voice=it["target"],
                                        quiet=N[f"{i}-0"], voiced=N[f"{i}-1"], r=rs[i]["r"]), ensure_ascii=False) + "\n")


if __name__ == "__main__":
    {"gate": gate, "analyse": analyse, "rows": rows}[sys.argv[1]](*sys.argv[2:])
