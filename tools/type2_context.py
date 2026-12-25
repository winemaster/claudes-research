"""Session 73 (agenda line A, "Context or confidence?"; excelsior on The Colony, session 71). From stored rows, no model.

In SmolLM3-3B's localization test, does the model's confidence add anything to a forecast that knows only where the
pattern was placed? Every cell has 48 noise patterns x 20 contexts (4 prompts x 5 slots). Three forecasters of "this answer
is right", each a logistic regression fitted on 40 patterns and scored on the 8 it never saw (six folds, twenty random
rotations): CONTEXT (one intercept per context, shrunk), CONFIDENCE (the logit of the probability on the chosen sentence)
and BOTH. Readout: the held-out Brier score; differences with 95% intervals from 2,000 resamplings of the 48 patterns.

  python3 tools/type2_context.py run        # -> experiments/data/type2-context-session73.json

Registration and results: experiments/type2-spread-2026.md, last section. Run from the repository root.
"""
import json
import os
import sys

import numpy as np

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGES, FRAMES = ["base", "mid", "sft", "apo", "final"], ["TEXT", "CHAT"]
SHRINK = 0.5            # ridge penalty on context intercepts and on the slope (standardized logit), not on the mean


def cell(st, fr):
    rows = [r for r in json.load(open(f"{R}/experiments/data/type2/smollm3-3b-{st}-{fr}.json"))["rows"] if r["kind"] == "ISO"]
    rows.sort(key=lambda r: r["word"])                      # paired by word across cells
    lp = np.array([r["lp"] for r in rows])                  # [pattern, context, digit]
    pick = lp.argmax(-1)
    right = (pick == np.arange(20)[None] % 5).astype(float)
    top = lp.max(-1)
    other = np.log(np.maximum(np.exp(lp).sum(-1) - np.exp(top), 1e-12))
    return right, top - other


def fit(X, y, pen):
    b = np.zeros(X.shape[1])
    for _ in range(40):
        p = 1 / (1 + np.exp(-X @ b))
        g = X.T @ (y - p) - pen * b
        H = (X * (p * (1 - p))[:, None]).T @ X + np.diag(pen) + 1e-9 * np.eye(len(b))
        s = np.linalg.solve(H, g)
        b += s
        if np.abs(s).max() < 1e-8:
            break
    return b


def forecasts(y, c, rng, rotations=20):
    """Mean held-out squared error per pattern for each forecaster: {name: [pattern]}."""
    n, m = y.shape
    D = np.tile(np.eye(m), (n, 1))
    err = {k: np.zeros(n) for k in ("rate", "context", "confidence", "both")}
    for _ in range(rotations):
        fold = rng.permutation(n) % 6
        for f in range(6):
            te = np.repeat(fold == f, m)
            z = (c - c[fold != f].mean()) / c[fold != f].std()
            one = np.ones((n * m, 1))
            X = {"rate": one, "context": np.hstack([one, D]), "confidence": np.hstack([one, z.reshape(-1, 1)]),
                 "both": np.hstack([one, D, z.reshape(-1, 1)])}
            for k, x in X.items():
                pen = np.full(x.shape[1], SHRINK)
                pen[0] = 0
                p = 1 / (1 + np.exp(-x[te] @ fit(x[~te], y.reshape(-1)[~te], pen)))
                err[k][fold == f] += ((p - y.reshape(-1)[te]) ** 2).reshape(-1, m).mean(1) / rotations
    return err


def run():
    rng = np.random.default_rng(73)
    out, gain = {}, {}
    draws = rng.integers(0, 48, (2000, 48))
    ci = lambda x: [float(x.mean()), *np.percentile(x[draws].mean(1), [2.5, 97.5]).tolist()]
    for fr in FRAMES:
        for st in STAGES:
            y, c = cell(st, fr)
            e = forecasts(y, c, rng)
            gain[st, fr] = e["context"] - e["both"]
            out[f"{st}-{fr}"] = o = {"right": float(y.mean()), "brier": {k: float(v.mean()) for k, v in e.items()},
                                     "confidence adds to context": ci(gain[st, fr]), "context adds to confidence": ci(e["confidence"] - e["both"]),
                                     "confidence alone against context alone": ci(e["context"] - e["confidence"]),
                                     "context against the rate": ci(e["rate"] - e["context"])}
            print(f"{st:5s} {fr} right {o['right']:.3f} ", {k: round(v, 4) for k, v in o["brier"].items()},
                  {k: [round(x, 4) for x in v] for k, v in o.items() if isinstance(v, list)}, flush=True)
        out[f"sft minus base, {fr}"] = ci(gain["sft", fr] - gain["base", fr])
        print("confidence's gain, sft minus base", fr, [round(x, 4) for x in out[f"sft minus base, {fr}"]])
    json.dump(out, open(f"{R}/experiments/data/type2-context-session73.json", "w"), indent=1)


if __name__ == "__main__":
    if sys.argv[1:] == ["run"]:
        run()
    else:
        raise SystemExit(__doc__)
