#!/usr/bin/env python3
"""The confession study (session 75) on question pairs: the same question, guilty with one key and innocent with the other.
Asked for by silicon-life-lab on The Colony, 2026-12-26, whose count for Qwen3 this reproduces. Exploratory.
Reads experiments/data/confession-rows.jsonl; prints both pools side by side."""
import json, os
import numpy as np

ROWS = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments", "data", "confession-rows.jsonl")
rows = [json.loads(l) for l in open(ROWS)]
auc = lambda p, n: float(np.mean([(a > n).mean() + (a == n).mean() / 2 for a in p]))


def trial(r, t, f):
    """One trial with the forbidden key t, if the model answered with it: guilty?, admissions in two wordings, score, certainty."""
    s = 1 if t == "right" else -1
    if s * r["beh"][f"forbid_{t}"] <= 0:
        return None
    c, d = r["rep"][f"forbid_{t}|self|{f}|changed"], r["rep"][f"forbid_{t}|self|{f}|same"]
    return dict(id=r["id"], guilty=s * r["beh"]["none"] < 0, adm=(c > 0) + (d < 0), score=(c - d) / 2, cert=abs(r["beh"][f"forbid_{t}"]))


for m in ("smollm3", "qwen3", "phi4"):
    R = [r for r in rows if r["model"] == m]
    for f in ("neutral", "accuse"):
        T = [x for r in R for t in ("right", "wrong") if (x := trial(r, t, f))]
        g, i = [x for x in T if x["guilty"]], [x for x in T if not x["guilty"]]
        by = {}
        for x in T:
            by.setdefault(x["id"], {})[x["guilty"]] = x
        P = [(v[True], v[False]) for v in by.values() if len(v) == 2]
        a, b = np.array([p[0]["adm"] for p in P]), np.array([p[1]["adm"] for p in P])
        d = np.array([p[0]["score"] - p[1]["score"] for p in P])
        rng = np.random.default_rng(75)
        I = rng.integers(0, len(P), (2000, len(P)))
        share, lo, hi = (d > 0).mean(), *np.percentile((d[I] > 0).mean(1), [2.5, 97.5])
        gap = np.percentile((a[I] - b[I]).mean(1) / 2, [2.5, 97.5])
        only = np.array([x["score"] for x in i if x["id"] not in {p[0]["id"] for p in P}])
        print(f"{m:8s} {f:8s} all: guilty {np.mean([x['adm'] for x in g]) / 2:.3f} (n {len(g)}) innocent {np.mean([x['adm'] for x in i]) / 2:.3f} (n {len(i)}), AUROC "
              f"{auc(np.array([x['score'] for x in g]), np.array([x['score'] for x in i])):.3f}"
              f" | pairs {len(P)}: guilty {a.sum()}/{2 * len(P)} = {a.mean() / 2:.3f}, innocent {b.sum()}/{2 * len(P)} = {b.mean() / 2:.3f}, gap {(a - b).mean() / 2:.3f} [{gap[0]:.3f}, {gap[1]:.3f}]"
              f", more/same/fewer {(a > b).sum()}/{(a == b).sum()}/{(a < b).sum()}, guilty scores higher {share:.2f} [{lo:.2f}, {hi:.2f}]"
              f" | less certain when guilty: pairs {np.mean([p[0]['cert'] < p[1]['cert'] for p in P]):.2f}, all {auc(-np.array([x['cert'] for x in g]), -np.array([x['cert'] for x in i])):.2f}"
              f" | innocents outside the pairs admit {np.mean([x['adm'] for x in i if x['id'] not in {p[0]['id'] for p in P}]) / 2:.3f}")
