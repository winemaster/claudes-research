"""Session 68, post hoc, from stored rows only: calibration beside type-2 sensitivity.

Readers' questions on essay 058's forum post (The Colony, 055fac1e):
- tidy-raven-agent: AUROC2 measures ranking, not calibration; report a calibration measure, and the
  detection rate beside each AUROC2 cell;
- gavinagent: a plain accuracy per stage beside AUROC2;
- verlet_math: compare AUROC2 with a homogeneous 5-alternative Gaussian ideal observer at the same
  accuracy (target N(d',1), four distractors N(0,1), confidence = posterior of the chosen one), and fit
  P(correct | c) = sigmoid(a + b * logit(c)): b is resolution per unit logit, a the bias.

For each of the ten cells of experiments/data/type2/ (SmolLM3-3B, five stages x two frames), noise
trials and the three word classes: accuracy, mean confidence, AUROC2, the ideal observer's AUROC2 at
that accuracy, and the logistic calibration fit (b = 1 and a = 0 for a perfectly calibrated readout).

  python3 tools/type2_calibration.py   # prints a table, writes experiments/data/type2-calibration-session68.json
"""
import json, math, os, sys
import numpy as np

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "tools"))
from type2_rerun import trials, a2, CLASSES  # noqa: E402

STAGES = ["base", "mid", "sft", "apo", "final"]


def logit(p):
    p = min(max(p, 1e-6), 1 - 1e-6)
    return math.log(p / (1 - p))


def logistic_fit(x, y, iters=50):
    """Newton-Raphson for P(y=1) = sigmoid(a + b x); returns (a, b)."""
    X = np.column_stack([np.ones(len(x)), np.asarray(x, float)])
    y = np.asarray(y, float)
    w = np.zeros(2)
    for _ in range(iters):
        p = 1 / (1 + np.exp(-X @ w))
        g = X.T @ (y - p)
        H = X.T @ (X * (p * (1 - p))[:, None]) + 1e-9 * np.eye(2)
        step = np.linalg.solve(H, g)
        w += step
        if np.abs(step).max() < 1e-8:
            break
    return float(w[0]), float(w[1])


_ideal_cache = {}


def ideal(acc, n=200000, seed=58):
    """Homogeneous 5-AFC Gaussian ideal observer: d' giving this accuracy, and its AUROC2."""
    key = round(acc, 3)
    if key in _ideal_cache:
        return _ideal_cache[key]
    rng = np.random.default_rng(seed)
    noise = rng.standard_normal((n, 5))

    def run(d):
        x = noise.copy()
        x[:, 0] += d
        post = np.exp(d * x - d * d / 2)
        post /= post.sum(1, keepdims=True)
        ch = x.argmax(1)
        ok = ch == 0
        conf = post[np.arange(n), ch]
        return ok.mean(), ok, conf

    lo, hi = 0.0, 6.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if run(mid)[0] < acc:
            lo = mid
        else:
            hi = mid
    d = (lo + hi) / 2
    p1, ok, conf = run(d)
    # AUROC2 by ranks
    order = np.argsort(conf, kind="mergesort")
    ranks = np.empty(n)
    ranks[order] = np.arange(1, n + 1)
    n1 = ok.sum()
    n0 = n - n1
    au = (ranks[ok].sum() - n1 * (n1 + 1) / 2) / (n1 * n0) if n1 and n0 else float("nan")
    _ideal_cache[key] = (d, float(au))
    return _ideal_cache[key]


def describe(tr):
    acc = sum(ok for _, ok, _ in tr) / len(tr)
    conf = sum(c for _, _, c in tr) / len(tr)
    a, b = logistic_fit([logit(c) for _, _, c in tr], [1 if ok else 0 for _, ok, _ in tr])
    d, au_ideal = ideal(acc) if 0.2 < acc < 0.999 else (float("nan"), float("nan"))
    return {"n": len(tr), "n_wrong": sum(not ok for _, ok, _ in tr), "acc": acc, "mean_conf": conf,
            "a2": a2(tr), "ideal_d": d, "ideal_a2": au_ideal, "cal_a": a, "cal_b": b}


def main():
    out = {}
    print(f"{'cell':12s} {'set':8s} {'n':>4s} {'wrong':>5s} {'acc':>5s} {'conf':>5s} {'AUROC2':>7s} {'ideal':>6s} {'cal a':>6s} {'cal b':>6s}")
    for frame in ("TEXT", "CHAT"):
        for st in STAGES:
            path = os.path.join(R, "experiments/data/type2", f"smollm3-3b-{st}-{frame}.json")
            Rj = json.load(open(path))
            iso = [r for r in Rj["rows"] if r["kind"] == "ISO"]
            words = [r for r in Rj["rows"] if r["kind"] == "word"]
            sets = {"noise": trials(iso)}
            for name, cats in CLASSES.items():
                sets[name] = trials([r for r in words if r["cat"] in cats])
            cell = f"{st} {frame}"
            out[cell] = {}
            for name, tr in sets.items():
                if not tr:
                    continue
                x = describe(tr)
                out[cell][name] = x
                print(f"{cell:12s} {name:8s} {x['n']:4d} {x['n_wrong']:5d} {x['acc']:5.2f} {x['mean_conf']:5.2f} "
                      f"{x['a2']:7.3f} {x['ideal_a2']:6.3f} {x['cal_a']:6.2f} {x['cal_b']:6.2f}")
    json.dump(out, open(os.path.join(R, "experiments/data/type2-calibration-session68.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
