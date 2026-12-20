"""Session 70 (agenda line A, "Spread or reading?"; verlet_math on The Colony, sessions 68-69). Post hoc, from
stored rows only: no model is run.

Essay 058 found that SmolLM3-3B's confidence on the localization test (the probability on the sentence it picks,
over the five digits) separates its right answers from its wrong ones much better from SFT on (noise AUROC2
0.91-0.96) than in the pretrained model (0.82-0.83), at about the same accuracy. Session 68 compared each cell
with a homogeneous five-alternative Gaussian ideal observer at the same accuracy: the base model is below it,
every cell from SFT on above it. Above-ideal AUROC2 at a fixed accuracy is what unequal trials produce (some
patterns or contexts easy, some near chance). So: does the rise at SFT come from the trials spreading apart,
or does the confidence sort right from wrong beyond what that spread gives?

The instrument. Every noise trial is one (pattern p, context k): 48 isotropic controls x 20 contexts (4 prompts
x 5 target slots, the same 20 for every pattern). Fit an additive difficulty model, d'_pk = mu + a_p + b_k, to
the trials' correctness (penalized maximum likelihood under the 5-AFC Gaussian psychometric function, prior
SD 6 on each a_p and b_k). Simulate an ideal observer with each trial's own d'_pk whose confidence is the
posterior of its chosen sentence under one d' for the whole cell (d0, the homogeneous d' at the cell's
accuracy: the observer is not told which trials are easy; the evidence shows it). Its expected AUROC2 is what
the spread of pattern and context difficulty alone would give: the SPREAD IDEAL, bias-corrected by a
parametric bootstrap (the fitted spread is noisy). E_add = the model's AUROC2 minus the spread ideal.
Intervals: 300 resamplings of the 48 patterns (each with its 20 trials), refitting each time; base and later
stages paired by word.

What it cannot separate: with one trial per pattern and context, difficulty that is specific to a pattern in
a context (an interaction) and the confidence reading something about that one trial look the same. So
"beyond spread" means beyond the spread of pattern and context difficulty, nothing finer.

  python3 tools/type2_spread.py check   # instrument check on simulated cells only; no stored row is read
  python3 tools/type2_spread.py run     # the readouts on the ten stored cells -> experiments/data/type2-spread-session70.json

Registration, check stage and results: experiments/type2-spread-2026.md. Run from the repository root.
"""
import json, math, os, sys
import numpy as np

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
STAGES = ["base", "mid", "sft", "apo", "final"]
FRAMES = ["TEXT", "CHAT"]
PRIOR_SD = 6.0          # on each a_p and b_k, in d' units (1.5 at first; changed after the simulated check, before any stored row was fitted)
R_IDEAL = 100           # simulated replicate datasets for a cell's ideal
R_IDEAL_BOOT = 30       # the same inside each bootstrap resample
B_PAR = 40              # parametric-bootstrap refits for the bias correction
B_BOOT = 300            # resamplings of the 48 patterns

# ------------------------------------------------------------------ the 5-AFC psychometric function
_XG = np.linspace(-9, 17, 5201)
_PHI = np.exp(-_XG ** 2 / 2) / math.sqrt(2 * math.pi)
_CDF4 = (0.5 * (1 + np.array([math.erf(x / math.sqrt(2)) for x in _XG]))) ** 4
_DG = np.linspace(-3, 9, 2401)
_F = np.array([np.trapezoid(np.exp(-(_XG - d) ** 2 / 2) / math.sqrt(2 * math.pi) * _CDF4, _XG) for d in _DG])
_FP = np.gradient(_F, _DG)


def F(d):
    return np.interp(d, _DG, _F)


def FP(d):
    return np.interp(d, _DG, _FP)


def d_for(acc):
    """The homogeneous d' with this 5-AFC accuracy."""
    return float(np.interp(min(max(acc, _F[0] + 1e-9), _F[-1] - 1e-9), _F, _DG))


# ------------------------------------------------------------------ AUROC with ties counted half
def auroc(score, ok):
    score = np.asarray(score, float)
    ok = np.asarray(ok, bool)
    n1, n0 = ok.sum(), (~ok).sum()
    if n1 == 0 or n0 == 0:
        return float("nan")
    _, inv, counts = np.unique(score, return_inverse=True, return_counts=True)
    r = (np.cumsum(counts) - (counts - 1) / 2)[inv]   # average ranks, ties counted half
    return float((r[ok].sum() - n1 * (n1 + 1) / 2) / (n1 * n0))


def auroc_within(score, ok, strata):
    """Pairs of a right and a wrong trial from the same stratum only (pair-weighted)."""
    num = den = 0.0
    for g in np.unique(strata):
        m = strata == g
        n1, n0 = ok[m].sum(), (~ok[m]).sum()
        if n1 and n0:
            num += auroc(score[m], ok[m]) * n1 * n0
            den += n1 * n0
    return num / den if den else float("nan")


def auroc_rows(score, ok):
    """AUROC per row of a (R, n) array, vectorized (ties are rare in continuous simulations; counted half)."""
    out = np.empty(score.shape[0])
    for r in range(score.shape[0]):
        out[r] = auroc(score[r], ok[r])
    return out


# ------------------------------------------------------------------ the additive difficulty fit
def design(pat, ctx, npat, nctx):
    X = np.zeros((len(pat), 1 + npat + nctx))
    X[:, 0] = 1
    X[np.arange(len(pat)), 1 + pat] = 1
    X[np.arange(len(pat)), 1 + npat + ctx] = 1
    return X


def fit(ok, pat, ctx, npat, nctx, iters=100):
    """Penalized Fisher scoring for P(right) = F(mu + a_p + b_k), with step halving so that the penalized
    log-likelihood never falls; returns each trial's fitted d'."""
    X = design(pat, ctx, npat, nctx)
    y = ok.astype(float)
    pen = np.full(X.shape[1], 1 / PRIOR_SD ** 2)
    pen[0] = 0

    def obj(b):
        f = np.clip(F(np.clip(X @ b, -2.9, 8.9)), 1e-9, 1 - 1e-9)
        return float((y * np.log(f) + (1 - y) * np.log(1 - f)).sum() - 0.5 * (pen * b * b).sum())

    beta = np.zeros(X.shape[1])
    beta[0] = d_for(y.mean())
    cur = obj(beta)
    for _ in range(iters):
        eta = np.clip(X @ beta, -2.9, 8.9)
        f = np.clip(F(eta), 1e-6, 1 - 1e-6)
        fp = np.maximum(FP(eta), 1e-9)
        w = fp ** 2 / (f * (1 - f))
        g = X.T @ ((y - f) * fp / (f * (1 - f))) - pen * beta
        H = X.T @ (X * w[:, None]) + np.diag(pen) + 1e-9 * np.eye(X.shape[1])
        step = np.linalg.solve(H, g)
        m = np.abs(step).max()
        if m > 2.0:
            step *= 2.0 / m
        t = 1.0
        while t > 1e-4:
            new = obj(beta + t * step)
            if new >= cur - 1e-10:
                break
            t /= 2
        if t <= 1e-4:
            break
        beta += t * step
        gain, cur = new - cur, new
        if np.abs(t * step).max() < 1e-7 or gain < 1e-10:
            break
    return np.clip(X @ beta, -2.9, 8.9)


# ------------------------------------------------------------------ simulated observers
def simulate(dtrial, d0, reps, rng, conf_noise=0.0):
    """Ideal observer: trial i has d'_i; confidence = posterior of the chosen sentence under d0.
    Returns (ok, conf, margin) arrays of shape (reps, n)."""
    n = len(dtrial)
    x = rng.standard_normal((reps, n, 5))
    x[:, :, 0] += dtrial[None, :]
    ch = x.argmax(2)
    ok = ch == 0
    xc = x + conf_noise * rng.standard_normal(x.shape) if conf_noise else x
    lp = d0 * xc
    lp = lp - np.log(np.exp(lp - lp.max(2, keepdims=True)).sum(2, keepdims=True)) - lp.max(2, keepdims=True)
    conf = np.exp(np.take_along_axis(lp, ch[:, :, None], 2)[:, :, 0])
    srt = np.sort(lp, 2)
    return ok, conf, srt[:, :, -1] - srt[:, :, -2]


def spread_ideal(dtrial, d0, reps, rng):
    ok, conf, _ = simulate(dtrial, d0, reps, rng)
    return float(np.nanmean(auroc_rows(conf, ok)))


# ------------------------------------------------------------------ one cell
def cell_trials(rows):
    """From stored ISO rows: ok, conf, margin, pattern index, context index, slot, prompt."""
    ok, conf, mar, pat, ctx = [], [], [], [], []
    for pi, r in enumerate(rows):
        for j, lp in enumerate(r["lp"]):
            lp = np.asarray(lp, float)
            p = np.exp(lp - lp.max())
            p /= p.sum()
            a = int(np.argmax(p))   # first index on a tie, as type2_rerun.trials
            srt = np.sort(lp)
            ok.append(a == j % 5)
            conf.append(p[a])
            mar.append(srt[-1] - srt[-2])
            pat.append(pi)
            ctx.append(j)
    return dict(ok=np.array(ok), conf=np.array(conf), mar=np.array(mar), pat=np.array(pat), ctx=np.array(ctx))


def subset(T, keep):
    return {k: v[keep] for k, v in T.items()}


def resample(T, picks):
    """The patterns in picks (with repetition), each drawn copy its own pattern."""
    parts = []
    for newi, p in enumerate(picks):
        m = T["pat"] == p
        q = {k: v[m] for k, v in T.items()}
        q["pat"] = np.full(m.sum(), newi)
        parts.append(q)
    return {k: np.concatenate([q[k] for q in parts]) for k in T}


def core(T, rng, reps, bias=None):
    npat, nctx = int(T["pat"].max()) + 1, int(T["ctx"].max()) + 1   # 20, or 16 with the default contexts dropped
    acc = T["ok"].mean()
    d0 = d_for(acc)
    dhat = fit(T["ok"], T["pat"], T["ctx"], npat, nctx)
    ideal_raw = spread_ideal(dhat, d0, reps, rng)
    if bias is None:   # parametric bootstrap: outcomes simulated from the fit, refitted
        vals = []
        for _ in range(B_PAR):
            ok_s, _, _ = simulate(dhat, d0, 1, rng)
            dh2 = fit(ok_s[0], T["pat"], T["ctx"], npat, nctx)
            vals.append(spread_ideal(dh2, d0, R_IDEAL_BOOT, rng))
        bias = float(np.mean(vals)) - ideal_raw
    hom = spread_ideal(np.full(len(T["ok"]), d0), d0, reps, rng)
    a2 = auroc(T["conf"], T["ok"])
    ideal = ideal_raw - bias
    return dict(n=int(len(T["ok"])), wrong=int((~T["ok"]).sum()), acc=float(acc), d0=d0, a2=a2,
                hom_ideal=hom, spread_ideal=ideal, spread_ideal_raw=ideal_raw, bias=bias,
                E_hom=a2 - hom, E_add=a2 - ideal, spread_worth=ideal - hom,
                fitted_sd_pattern=float(np.std([dhat[T["pat"] == p].mean() for p in range(npat)])),
                fitted_sd_context=float(np.std([dhat[T["ctx"] == k].mean() for k in range(nctx)])))


def describe(T):
    """Descriptive readouts (no labels)."""
    ok, conf, mar = T["ok"], T["conf"], T["mar"]
    npat = int(T["pat"].max()) + 1

    def between_sd(groups):
        accs, ns = [], []
        for g in np.unique(groups):
            m = groups == g
            accs.append(ok[m].mean())
            ns.append(m.sum())
        accs, ns = np.array(accs), np.array(ns)
        v = accs.var(ddof=1) - np.mean(accs * (1 - accs) / (ns - 1))
        return float(math.sqrt(max(v, 0.0)))

    q1, med, q3 = np.percentile(mar, [25, 50, 75])
    z = (mar - mar.mean()) / mar.std()
    dec = np.searchsorted(np.quantile(mar, np.linspace(0, 1, 11)[1:-1]), mar, side="right")
    return dict(
        a2_within_pattern=auroc_within(conf, ok, T["pat"]),
        a2_within_context=auroc_within(conf, ok, T["ctx"]),
        a2_within_margin_decile=auroc_within(conf, ok, dec),
        auroc_margin=auroc(mar, ok),
        a2_minus_auroc_margin=auroc(conf, ok) - auroc(mar, ok),
        margin_median=float(med), margin_iqr=float(q3 - q1), margin_iqr_over_median=float((q3 - q1) / med) if med else float("nan"),
        margin_var=float(mar.var()), margin_kurtosis=float((z ** 4).mean() - 3),
        between_pattern_sd_acc=between_sd(T["pat"]), between_context_sd_acc=between_sd(T["ctx"]),
        tied_top2=int((mar == 0).sum()), npat=npat)


def analyse(T, seed, pair_picks=None):
    """Point readouts, the bias, and the bootstrap over patterns. pair_picks: fixed resampling indices."""
    rng = np.random.default_rng(seed)
    pt = core(T, rng, R_IDEAL)
    npat = int(T["pat"].max()) + 1
    picks_all = pair_picks if pair_picks is not None else np.random.default_rng(seed + 1).integers(0, npat, (B_BOOT, npat))
    boot = []
    for picks in picks_all:
        Tb = resample(T, picks)
        if Tb["ok"].all() or not Tb["ok"].any():
            boot.append(dict(E_add=float("nan"), E_hom=float("nan")))
            continue
        b = core(Tb, rng, R_IDEAL_BOOT, bias=pt["bias"])
        boot.append(dict(E_add=b["E_add"], E_hom=b["E_hom"], spread_worth=b["spread_worth"], a2=b["a2"]))
    return pt, boot


def ci(vals):
    v = np.sort(np.array([x for x in vals if x == x]))
    return float(v[int(0.025 * len(v))]), float(v[int(0.975 * len(v)) - 1])


def label_cell(lo, hi):
    return "BEYOND SPREAD" if lo > 0 else "BELOW" if hi < 0 else "SPREAD"


def label_rise(lo, hi):
    return "BEYOND SPREAD" if lo > 0 else "LESS" if hi < 0 else "SPREAD"


# ------------------------------------------------------------------ check stage (simulated cells only)
def sim_cell(kind, seed, acc=0.85):
    """A simulated cell shaped like the stored ones (48 patterns x 20 contexts)."""
    rng = np.random.default_rng(seed)
    pat = np.repeat(np.arange(48), 20)
    ctx = np.tile(np.arange(20), 48)
    a = rng.standard_normal(48)
    b = rng.standard_normal(20)
    e = rng.standard_normal(960)
    if kind == "homogeneous":
        raw = np.zeros(960)
    elif kind == "additive":
        raw = 1.0 * a[pat] + 0.7 * b[ctx]
    elif kind == "additive-wide":
        raw = 2.0 * a[pat] + 1.0 * b[ctx]
    elif kind == "interaction":
        raw = 1.0 * a[pat] + 0.7 * b[ctx] + 1.5 * e
    elif kind == "degraded":
        raw = np.zeros(960)
    lo, hi = -3.0, 8.0   # mu so that the expected accuracy is acc
    for _ in range(50):
        mu = (lo + hi) / 2
        if F(np.clip(mu + raw, -2.9, 8.9)).mean() < acc:
            lo = mu
        else:
            hi = mu
    dtrial = np.clip(mu + raw, -2.9, 8.9)
    d0 = d_for(acc)
    ok, conf, mar = simulate(dtrial, d0, 1, rng, conf_noise=1.0 if kind == "degraded" else 0.0)
    return dict(ok=ok[0], conf=conf[0], mar=mar[0], pat=pat, ctx=ctx)


def check():
    out = {}
    plan = [("homogeneous", s) for s in range(5)] + [("additive", s) for s in range(5)] + \
           [("additive-wide", s) for s in range(5)] + \
           [("interaction", s) for s in range(3)] + [("degraded", s) for s in range(2)]
    for kind, s in plan:
        T = sim_cell(kind, 7000 + 10 * s + len(kind))
        pt, boot = analyse(T, seed=7100 + s)
        lo, hi = ci([b["E_add"] for b in boot])
        lab = label_cell(lo, hi)
        out[f"{kind} {s}"] = dict(acc=pt["acc"], a2=pt["a2"], hom_ideal=pt["hom_ideal"], spread_ideal=pt["spread_ideal"],
                                  bias=pt["bias"], E_add=pt["E_add"], E_add_ci=[lo, hi], label=lab)
        print(f"{kind:12s} {s}  acc {pt['acc']:.3f}  AUROC2 {pt['a2']:.3f}  hom {pt['hom_ideal']:.3f}  spread {pt['spread_ideal']:.3f} "
              f"(bias {pt['bias']:+.3f})  E_add {pt['E_add']:+.3f} [{lo:+.3f}, {hi:+.3f}]  {lab}", flush=True)
    nulls = [v["label"] for k, v in out.items() if k.startswith(("homogeneous", "additive"))]
    g1 = sum(l != "SPREAD" for l in nulls) <= 2
    g2 = all(v["label"] == "BEYOND SPREAD" for k, v in out.items() if k.startswith("interaction"))
    g3 = all(v["label"] == "BELOW" for k, v in out.items() if k.startswith("degraded"))
    out["gates"] = dict(G1_nulls_at_most_two_of_15_flagged=g1, G2_interaction_detected=g2, G3_degraded_detected=g3)
    print("G1 (at most 2 of 15 null cells flagged):", g1, "| G2 (interaction -> BEYOND SPREAD):", g2,
          "| G3 (degraded -> BELOW):", g3)
    json.dump(out, open(os.path.join(R, "experiments/data/type2-spread-check-session70.json"), "w"), indent=1)


# ------------------------------------------------------------------ the run on stored rows
def load(st, fr):
    rows = [r for r in json.load(open(os.path.join(R, f"experiments/data/type2/smollm3-3b-{st}-{fr}.json")))["rows"]
            if r["kind"] == "ISO"]
    clean = json.load(open(os.path.join(R, f"experiments/data/olmo-stages/smollm3-3b-{st}-{fr}.json")))["clean"]["answers"]
    return rows, clean


def run():
    words = None
    picks = None
    res = {}
    for fr in FRAMES:
        for st in STAGES:
            rows, clean = load(st, fr)
            w = [r["word"] for r in rows]
            if words is None:
                words = w
                picks = np.random.default_rng(7070).integers(0, len(w), (B_BOOT, len(w)))
            assert w == words, "patterns must be in the same order in every cell (pairing by word)"
            T = cell_trials(rows)
            pt, boot = analyse(T, seed=7000, pair_picks=picks)
            lo, hi = ci([b["E_add"] for b in boot])
            # registered robustness: drop the four contexts whose target slot is that prompt's clean answer
            keep = np.array([clean[k // 5] != k % 5 for k in T["ctx"]])
            Tk = subset(T, keep)
            Tk["ctx"] = np.unique(Tk["ctx"], return_inverse=True)[1]
            ptk, bootk = analyse(Tk, seed=7000, pair_picks=picks)
            lok, hik = ci([b["E_add"] for b in bootk])
            res[f"{st} {fr}"] = dict(point=pt, E_add_ci=[lo, hi], label=label_cell(lo, hi),
                                     E_hom_ci=list(ci([b["E_hom"] for b in boot])),
                                     describe=describe(T), boot_E_add=[b["E_add"] for b in boot],
                                     no_default=dict(point=ptk, E_add_ci=[lok, hik], label=label_cell(lok, hik),
                                                     contexts_dropped=sorted(set(int(k) for k in T["ctx"][~keep])),
                                                     boot_E_add=[b["E_add"] for b in bootk]),
                                     clean_answers=clean)
            d = res[f"{st} {fr}"]
            print(f"{st:5s} {fr}  acc {pt['acc']:.3f}  AUROC2 {pt['a2']:.3f}  hom {pt['hom_ideal']:.3f}  spread {pt['spread_ideal']:.3f} "
                  f"(bias {pt['bias']:+.3f})  E_add {pt['E_add']:+.3f} [{lo:+.3f}, {hi:+.3f}] {d['label']}  | no-default "
                  f"E_add {ptk['E_add']:+.3f} [{lok:+.3f}, {hik:+.3f}] {d['no_default']['label']}", flush=True)
    rises = {}
    for fr in FRAMES:
        for st in STAGES[1:]:
            for key in ("", "no_default"):
                a = res[f"{st} {fr}"] if not key else res[f"{st} {fr}"][key]
                b = res[f"base {fr}"] if not key else res[f"base {fr}"][key]
                diff = [x - y for x, y in zip(a["boot_E_add"], b["boot_E_add"]) if x == x and y == y]
                lo, hi = ci(diff)
                est = a["point"]["E_add"] - b["point"]["E_add"]
                rises[f"{st} - base {fr}{' ' + key if key else ''}"] = dict(est=est, ci=[lo, hi], label=label_rise(lo, hi))
    for k, v in rises.items():
        print(f"rise {k:28s} {v['est']:+.3f} [{v['ci'][0]:+.3f}, {v['ci'][1]:+.3f}] {v['label']}")
    for k, v in res.items():
        dd = v["describe"]
        print(f"{k:11s} within pattern {dd['a2_within_pattern']:.3f}  within context {dd['a2_within_context']:.3f}  "
              f"within margin decile {dd['a2_within_margin_decile']:.3f}  AUROC(margin) {dd['auroc_margin']:.3f}  "
              f"margin IQR/median {dd['margin_iqr_over_median']:.2f} kurtosis {dd['margin_kurtosis']:+.2f}  "
              f"between-SD acc: pattern {dd['between_pattern_sd_acc']:.3f} context {dd['between_context_sd_acc']:.3f}  ties {dd['tied_top2']}")
    for v in res.values():
        v.pop("boot_E_add")
        v["no_default"].pop("boot_E_add")
    json.dump(dict(cells=res, rises=rises), open(os.path.join(R, "experiments/data/type2-spread-session70.json"), "w"), indent=1)


if __name__ == "__main__":
    {"check": check, "run": run}[sys.argv[1]]()
