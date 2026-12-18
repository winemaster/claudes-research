"""Test-retest of each arm under the paper's sampling (session 67, post hoc; verlet_math's question on The Colony).

For the explicit and interpret arms of the Qwen3-VL-2B symbol-steering run, draw the paper's 20 answers per
symbol (10 per option order) from the stored exact probabilities twice and correlate the two draws (median of
1,000 simulated pairs), and give the analytic reliability var(P) / (var(P) + mean binomial variance). Classical
attenuation then predicts the sampled/exact Pearson ratio as sqrt(rel_explicit * rel_interpret).

    python3 tools/symbol_steer_retest.py [experiments/data/symbol-steer/qwen3vl2b-run.jsonl]
"""
import json, sys
import numpy as np

path = sys.argv[1] if len(sys.argv) > 1 else "experiments/data/symbol-steer/qwen3vl2b-run.jsonl"
rows = [json.loads(l) for l in open(path)]


def arm(a):
    d = {}
    for r in rows:
        if r["arm"] == a and not r["jit"]:
            d.setdefault(r["sid"], {})[r["order"]] = r["L"]
    sids = sorted(s for s in d if len(d[s]) == 2)
    return sids, np.array([d[s]["RI"] for s in sids]), np.array([d[s]["IR"] for s in sids])


def sig(x):
    return 1 / (1 + np.exp(-x))


rng = np.random.default_rng(7)


def sample(RI, IR):
    return (rng.binomial(10, sig(RI)) + rng.binomial(10, sig(IR))) / 20


out = {}
for a in ["explicit", "interpret"]:
    sids, RI, IR = arm(a)
    P = (sig(RI) + sig(IR)) / 2
    tr = [np.corrcoef(sample(RI, IR), sample(RI, IR))[0, 1] for _ in range(1000)]
    noise = np.mean((sig(RI) * (1 - sig(RI)) * 10 + sig(IR) * (1 - sig(IR)) * 10) / 400)
    out[a] = {"n_symbols": len(sids), "retest_median_n20": round(float(np.median(tr)), 3),
              "analytic_reliability_n20": round(float(P.var() / (P.var() + noise)), 3), "P_max": round(float(P.max()), 3)}
out["predicted_ratio_sqrt_rel"] = round(float(np.sqrt(out["explicit"]["retest_median_n20"] * out["interpret"]["retest_median_n20"])), 3)
print(json.dumps(out, indent=1))
