"""Session 70, post hoc (labelled; not registered): how much does the rounding of the model's logits cost an
ideal observer? The stored digit log-probabilities come from bf16 logits, rounded to steps of 0.125 nats
(0.25 in the base model's plain text). In the base model the five digits' log-probabilities spread little
within a trial (SD about 0.43 nats), so the step is large against that spread (0.30-0.56 of it; 0.07-0.15
from SFT on), and 18-21% of base-model trials have their top two digits tied.

For each cell: the spread ideal of tools/type2_spread.py (the additive fit, the same bias correction), but
the simulated observer's log-posterior is rounded to a grid whose step is the same fraction of its own
within-trial SD as the model's step is of the model's, with a random grid offset per trial; its answer is
the first maximum of the rounded values (the target's position drawn at random, as the model's target
varies over the five sentences), its confidence the softmax of the rounded values at that answer. Ties
count half in the AUROC, as in the main readout.

  python3 tools/type2_spread_rounding.py   # -> experiments/data/type2-spread-rounding-session70.json
"""
import json, os, sys
import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import type2_spread as T  # noqa: E402

R = T.R


def model_step(rows):
    lps = np.array([lp for r in rows for lp in r["lp"]])
    d = np.abs(lps[:, :, None] - lps[:, None, :])
    return float(np.percentile(d[d > 1e-5], 1)), float(lps.std(1).mean())


def rounded_ideal(dtrial, d0, ratio, reps, rng):
    n = len(dtrial)
    x = rng.standard_normal((reps, n, 5))
    pos = rng.integers(0, 5, (reps, n))
    x[np.arange(reps)[:, None], np.arange(n)[None, :], pos] += dtrial[None, :]
    L = d0 * x
    sdL = L.std(2).mean()
    q = ratio * sdL
    off = rng.uniform(0, q, (reps, n, 1))
    Lq = np.round((L - off) / q) * q + off
    ch = Lq.argmax(2)                      # first maximum on a tie, as the model's answer
    ok = ch == pos
    lp = Lq - Lq.max(2, keepdims=True)
    p = np.exp(lp)
    p /= p.sum(2, keepdims=True)
    conf = np.take_along_axis(p, ch[:, :, None], 2)[:, :, 0]
    tied = (np.sort(Lq, 2)[:, :, -1] - np.sort(Lq, 2)[:, :, -2]) < 1e-9
    return float(np.nanmean(T.auroc_rows(conf, ok))), float(ok.mean()), float(tied.mean())


def main():
    out = {}
    for fr in T.FRAMES:
        for st in T.STAGES:
            rows, _ = T.load(st, fr)
            Tc = T.cell_trials(rows)
            step, sd = model_step(rows)
            ratio = step / sd
            rng = np.random.default_rng(7077)
            acc = Tc["ok"].mean()
            d0 = T.d_for(acc)
            dhat = T.fit(Tc["ok"], Tc["pat"], Tc["ctx"], 48, 20)
            plain = T.spread_ideal(dhat, d0, 100, rng)
            rq, acc_q, tied_q = rounded_ideal(dhat, d0, ratio, 100, rng)
            a2 = T.auroc(Tc["conf"], Tc["ok"])
            out[f"{st} {fr}"] = dict(step=step, within_sd=sd, ratio=ratio, model_a2=a2, ideal_unrounded_raw=plain,
                                     ideal_rounded_raw=rq, rounding_cost=plain - rq, rounded_acc=acc_q,
                                     rounded_tied=tied_q, model_tied=float((Tc["mar"] == 0).mean()))
            print(f"{st:5s} {fr}: step/SD {ratio:.3f}; spread ideal (raw, before bias correction) {plain:.3f}, rounded {rq:.3f} "
                  f"(cost {plain - rq:+.3f}; its accuracy {acc_q:.3f} against {acc:.3f}; tied {tied_q:.2f} against the model's "
                  f"{(Tc['mar'] == 0).mean():.2f}); model {a2:.3f}", flush=True)
    json.dump(out, open(os.path.join(R, "experiments/data/type2-spread-rounding-session70.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
