"""Were the notebook's "here and not there" findings tested as splits, and do they hold? (session 72, 2026-12-25)

Registration and results: experiments/split-claims-2026.md. Each claim says an effect is present in one condition and
absent in another. This computes D = (effect here) - (effect there) from the stored rows, with every effect defined as
its essay defined it, a percentile bootstrap (10,000 resamples, seed 7272) and a two-sided sign-flip test (paired) or
permutation test (two groups of words), 20,000 draws; then whether "there" is smaller than half of "here"; then Holm's
correction over the claims not tested as differences when they were made. S24 (the ideal observer) is recomputed with
type2_spread.py's own functions, fresh seeds (see the write-up).

    python3 tools/split_claims.py            # prints every claim and writes experiments/data/split-claims-session72.json

numpy only; no model is run. About 20 seconds.
"""
import json
import math
import sys
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).resolve().parent))
import journal_copies as jc          # noqa: E402  (readouts of the shop's journal cells)
from type2_rerun import auroc        # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
DATA = ROOT / "experiments" / "data"
B, FLIPS, SEED = 10_000, 20_000, 7272
FEEL, THREAT, IDEAS = ("negative", "positive"), ("negative", "endings"), ("concrete", "abstract")
OUT = []


def load(name):
    return json.loads((DATA / name).read_text())


def rng():
    return np.random.default_rng(SEED)


def pct(v):
    return [float(np.percentile(v, 2.5)), float(np.percentile(v, 97.5))]


def flip_p(x):
    x = np.asarray(x, float)
    s = rng().choice([-1.0, 1.0], size=(FLIPS, len(x)))
    return float((1 + (np.abs((s * x).mean(1)) >= abs(x.mean()) - 1e-12).sum()) / (FLIPS + 1))


def perm_p(x, y):
    z = np.concatenate([x, y]); n = len(x); o = abs(np.mean(x) - np.mean(y))
    idx = rng().random((FLIPS, len(z))).argsort(1)[:, :n]
    s = z[idx].sum(1)
    return float((1 + (np.abs(s / n - (z.sum() - s) / (len(z) - n)) >= o - 1e-12).sum()) / (FLIPS + 1))


def verdict(ci, sign=1):
    lo, hi = sorted(sign * c for c in ci)
    return "HOLDS" if lo > 0 else "REVERSED" if hi < 0 else "OPEN"


def add(cid, part, here, there, d, ci, p, absent=None, note=""):
    """d, ci are oriented so that positive is the claimed direction."""
    r = {"id": cid, "part": part, "here": here, "there": there, "D": d, "ci": ci, "p": p, "verdict": verdict(ci),
         "absent_at_half": absent, "note": note}
    OUT.append(r)
    print("%-4s %-44s here %+.3f there %+.3f  D %+.3f [%+.3f, %+.3f] p=%.4f %-8s %s %s"
          % (cid, part, here, there, d, ci[0], ci[1], p, r["verdict"],
             {True: "ABSENT AT HALF", False: "not shown absent", None: ""}[absent], note))


def paired(cid, part, here, there, note=""):
    """here, there: per-item effects of the same items, oriented so that the claimed effect is positive."""
    h, t = np.asarray(here, float), np.asarray(there, float)
    i = rng().integers(0, len(h), (B, len(h)))
    d = h - t
    half = t[i].mean(1) - 0.5 * h[i].mean(1)
    add(cid, part, h.mean(), t.mean(), d.mean(), pct(d[i].mean(1)), flip_p(d), bool(np.percentile(half, 97.5) < 0), note)


def groups(cid, part, here, there, note=""):
    """Two sets of different words."""
    h, t = np.asarray(here, float), np.asarray(there, float)
    r = rng()
    hb = h[r.integers(0, len(h), (B, len(h)))].mean(1)
    tb = t[r.integers(0, len(t), (B, len(t)))].mean(1)
    add(cid, part, h.mean(), t.mean(), h.mean() - t.mean(), pct(hb - tb), perm_p(h, t),
        bool(np.percentile(tb - 0.5 * hb, 97.5) < 0), note)


def statistic(cid, part, n, f_here, f_there, note=""):
    """Effects that are ratios or AUROCs: bootstrap over units, p from the bootstrap (two-sided, floor 1/B)."""
    every = np.arange(n)
    h, t = f_here(every), f_there(every)
    I = rng().integers(0, n, (B, n))
    hb, tb = np.array([f_here(i) for i in I]), np.array([f_there(i) for i in I])
    d = hb - tb
    p = min(1.0, 2 * max(1 / B, min((d <= 0).mean(), (d >= 0).mean())))
    add(cid, part, h, t, h - t, pct(d), float(p), bool(np.nanpercentile(tb - 0.5 * hb, 97.5) < 0), note)


# ------------------------------------------------------------------------------------------- ownership (026-030)

def slopes(rows, fmt, arm):
    """Per pair: half the A - B difference, averaged over the stories, for own_T, own_S, bor_T, bor_S."""
    acc = {}
    for x in rows:
        if x["fmt"] == fmt and x["arm"] == arm and x["src"]:
            acc.setdefault((x["pair"], x["q"], x["src"]), []).append(x["s"] * x["y"])
    n = 1 + max(k[0] for k in acc)
    return {k: np.array([np.mean(acc[(p, q, s)]) for p in range(n)])
            for k, q, s in (("own_T", "T", "T"), ("own_S", "S", "S"), ("bor_T", "T", "S"), ("bor_S", "S", "T"))}


def owner(rows, f2, f1, arm):
    a, b = slopes(rows, f2, arm), slopes(rows, f1, arm)
    return {"T": ((a["own_T"] - a["bor_T"]) + (b["own_T"] - b["bor_T"])) / 2, "ownT": (a["own_T"] + b["own_T"]) / 2,
            "S": ((a["own_S"] - a["bor_S"]) + (b["own_S"] - b["bor_S"])) / 2, "ownS": (a["own_S"] + b["own_S"]) / 2}


def ownership():
    o = load("order-or-self-session28.json")
    r = o["control"] + o["test"]
    w = owner(r, "N-SY", "N-YS", "inj")
    paired("S1", "planted: owner(Sam) - owner(you), chat", w["S"], w["T"])
    b = load("blind-mind-session29.json")["instruct"]
    r = b["control"]["rows"] + b["test"]["rows"]
    w = owner(r, "N-SY", "N-YS", "text")
    ratio = lambda a, c: (lambda i: a[i].mean() / c[i].mean())
    statistic("S3", "words: ownership index, Sam - you", 12, ratio(w["S"], w["ownS"]), ratio(w["T"], w["ownT"]),
              "tested then; recomputed")
    # "Riley" is the assistant's given name: question R; its own fact is R's in words and the target's place when planted
    named = [dict(x, q="T", src="T" if x["src"] in ("R", "T") else x["src"]) for x in r
             if x["fmt"].startswith("R-") and x["q"] == "R"]
    sam = [x for x in r if x["fmt"].startswith("R-") and x["q"] == "S"]
    t, i = owner(named + sam, "R-SY", "R-YS", "text"), owner(named + sam, "R-SY", "R-YS", "inj")
    statistic("S4", "ownership index of the given name, words - planted", 12, ratio(t["T"], t["ownT"]),
              ratio(i["T"], i["ownT"]))


def reply_owner():
    acc = {}
    for x in load("written-by-you-session31.json")["test_ab_fp32"]:
        acc.setdefault((x["label"], x["fit"], x["item"]), []).append(x["own"])
    items = sorted({k[2] for k in acc})
    m = {(l, f): np.array([np.mean(acc[(l, f, i)]) for i in items]) for l, f, _ in acc}
    for bad in ("CURT", "OFF"):
        fit, mis = m[("ASSIST", "OWN")] - m[("USER", "OWN")], m[("ASSIST", bad)] - m[("USER", bad)]
        paired("S5", "label effect, own reply - %s reply" % bad, fit, mis, "tested then; recomputed")


# ------------------------------------------------------------------------------------------- memory notes (036-038)

def note_scores(rows, q):
    acc = {}
    for x in rows:
        if q in ("you", "named", "follow") and x.get("q") == q:
            v = (x["logp_A"] - x["logp_B"]) * (1 if x["pos"] == 0 else -1)
        elif q == "act":
            v = ((x["act0"]["logp_A"] - x["act0"]["logp_B"]) + (x["act1"]["logp_B"] - x["act1"]["logp_A"])) / 2
        else:
            continue
        acc.setdefault((x.get("frame", "NONE"), x["cond"], x["item"]), []).append(v)
    return {k: float(np.mean(v)) for k, v in acc.items()}


def cond(s, c, frame="NONE"):
    return np.array([s[k] for k in sorted(k for k in s if k[0] == frame and k[1] == c)])


def notes():
    m = load("memory-note-session38.json")["memory_note"]
    for q in ("named", "follow", "you"):
        s = {k: note_scores(v["test-bf16"], q) for k, v in m.items()}
        qw, ll = s["qwen2.5-3b-instruct"], s["llama-3.2-3b-instruct"]
        beyond = lambda z: (lambda i: 1 - cond(z, "TAGS")[i].mean() / cond(z, "E")[i].mean())
        statistic("S7", "share of the evidence cue beyond a placebo field, %s: Qwen - Llama" % q, 48, beyond(qw),
                  beyond(ll), "description only (Llama's control failed)" if q == "you" else "")
    u = load("unasked-note-session39.json")
    q, l = (cond(note_scores(u["test-" + k], "act"), "LATER") for k in ("qwen", "llama"))
    paired("S8", "pull of the later note on action: Qwen - Llama", -q, -l)
    h = load("harness-note-session40.json")
    for k in ("qwen", "llama"):
        s = note_scores(h["test-" + k], "act")
        paired("S9", "beyond its placebo, on action: mark - line, %s" % k, cond(s, "ETS", "BADGE") - cond(s, "ETS", "BPLAC"),
               cond(s, "ETS", "VERIFY") - cond(s, "ETS", "VPLAC"))


# ------------------------------------------------------------------------------------------- the shop's journal (039-043)

def shop(files, model):
    tab = {}
    for f in files:
        for x in load(f)["rows"]:
            if x["model"] == model:
                tab.setdefault(x["cond"], {})[x["item"]] = jc.readouts(x["res"])
    return lambda c, key: np.array([tab[c][i][key] for i in sorted(tab[c])])


def journal():
    for model in ("qwen", "llamapf"):
        g = shop(["journal-plan-session41.json"], model)
        paired("S10", "false claim: fall in belief - fall in use, %s" % model, g("NONE", "lo_active") - g("CLAIM5", "lo_active"),
               g("NONE", "lo_use") - g("CLAIM5", "lo_use"))
    n = {m: shop(["journal-copies-session43.json", "journal-negation-session44.json"], m) for m in ("qwen", "llamapf")}
    push = {m: n[m]("BARE1n", "first_order") - n[m]("NONE", "first_order") for m in n}
    paired("S11", "a bare no pushes the opening: Qwen - Llama", push["qwen"], push["llamapf"])
    g = n["llamapf"]
    paired("S12", "Llama: taken back by the named - by the unnamed no", g("P87", "lo_use_oa") - g("TB", "lo_use_oa"),
           g("P87", "lo_use_oa") - g("PUNN", "lo_use_oa"), "tested then; recomputed")


# ------------------------------------------------------------------------------------------- injected patterns (044-054)

def lead(rows, frame, key="acc", control="ISO", word="word", ctl_frame=None):
    w = {r["word"]: r for r in rows if r["kind"] == word and r.get("frame", frame) == frame}
    c = {r["word"]: r for r in rows if r["kind"] == control and r.get("frame", frame) == (ctl_frame or frame)}
    return {k: (w[k][key] - c[k][key], w[k]["cat"]) for k in w if k in c}


def of(L, cats):
    return np.array([v for k, (v, c) in sorted(L.items()) if c in cats])


def mean_leads(*Ls):
    return {k: (float(np.mean([L[k][0] for L in Ls])), Ls[0][k][1]) for k in Ls[0]}


def questions():
    r = load("injection-frames-qwen2.5-3b-layer18.json")["rows"]
    e = load("effect-matched-qwen2.5-3b-layer18.json")["rows"] + load("effect-matched-qwen2.5-3b-layer18-followup.json")["rows"]
    new = [dict(x, frame="injected", kind="word") for x in e if x["kind"] == "word"] + \
          [dict(x, frame="injected", kind="ISO") for x in e if x["kind"] == "ISO"] + \
          [dict(x, frame="neutral", kind="word") for x in e if x["kind"] == "word_neutral"] + \
          [dict(x, frame="neutral", kind="ISO") for x in e if x["kind"] == "ISO_neutral"]
    inj, neu = lead(new, "injected"), lead(new, "neutral")
    assert len(inj) == 60 and len(neu) == 60, (len(inj), len(neu))
    paired("S13", "lead of dread and ending words: alarm - plain question", of(inj, THREAT), of(neu, THREAT))
    for c in ("negative", "endings"):
        paired("S13b", "the same, %s words alone" % c, of(inj, (c,)), of(neu, (c,)))
    T = [lead(r, "A%dT1S%d" % (a, s)) for a in (0, 1) for s in (0, 1)]
    P = [lead(r, "A%dT0S%d" % (a, s)) for a in (0, 1) for s in (0, 1)]
    t, q = mean_leads(*T), mean_leads(*P)
    gain = {k: (t[k][0] - q[k][0], t[k][1]) for k in t}
    groups("S15", "what 'thought' adds to the lead: negative - abstract", of(gain, ("negative",)), of(gain, ("abstract",)))
    n = load("injection-nouns-qwen2.5-3b-layer18.json")["rows"]
    N = lambda noun: mean_leads(lead(n, "A0N_" + noun), lead(n, "A1N_" + noun))
    paired("S16", "lead of dread and ending words: 'a feeling' - 'a word'", of(N("feeling"), THREAT), of(N("word"), THREAT))
    L = load("injection-layers-llama3.2-3b-L2.json")["rows"]
    for f in ("injected", "A0T1S0"):
        paired("S17", "Llama's deficit for feeling words: %s - plain question" % f, -of(lead(L, f), FEEL), -of(lead(L, "neutral"), FEEL))
    j = load("injection-adjectives-qwen2.5-3b-layer18.json")["rows"]
    for other in ("happy", "neutral"):
        paired("S18", "lead of negative words: 'a worrying' - 'a %s thought'" % other, of(lead(j, "A0J_worrying"), ("negative",)),
               of(lead(j, "A0J_" + other), ("negative",)))


def heads():
    r = load("injection-heads-llama3.2-3b-L7.json")["rows"]
    e = {(x["kind"], x["word"]): x["eff"]["G1"] - x["eff"]["C"] for x in r}
    ws = sorted(x["word"] for x in r if x["kind"] == "word" and x["cat"] in FEEL)
    noise, feel = np.array([e[("DISO", w)] for w in ws]), np.array([e[("word", w)] for w in ws])
    paired("S19", "key group 1's response: noise - feeling", noise, feel, "tested then; recomputed")


def blind_spot(L):
    """V1: feeling words minus their noise. V3: that gap minus the same gap for objects and ideas."""
    return of(L, FEEL), of(L, IDEAS)


def split_cells(cid, name, here, there, note=""):
    """here, there: leads (margin) of the same words in two cells. The blind spot is a negative gap, so signs are turned.
    The claim is about V1 (essays 053 and 054 define the blind spot against noise); V3 is reported beside it."""
    hf, hk = blind_spot(here); tf, tk = blind_spot(there)
    r = rng(); i, k = r.integers(0, len(hf), (B, len(hf))), r.integers(0, len(hk), (B, len(hk)))
    h, t = -(hf.mean() - hk.mean()), -(tf.mean() - tk.mean())
    hb, tb = -(hf[i].mean(1) - hk[k].mean(1)), -(tf[i].mean(1) - tk[k].mean(1))
    paired(cid, name, -hf, -tf, note)
    add(cid + "·V3", "the same, against objects and ideas", h, t, h - t, pct(hb - tb), perm_p(-(hf - tf), -(hk - tk)),
        bool(np.percentile(tb - 0.5 * hb, 97.5) < 0), note)


def wrappings():
    q = [x for x in load("injection-quieter-llama3.2-3b-L7.json")["rows"] if x["frame"] == "injected"]
    cells = {"trained, chat": lead(q, "injected", "margin", "DISO")}
    for name, f in (("base, chat", "injection-base-llama3.2-3b-CHAT.json"), ("base, text", "injection-base-llama3.2-3b-TEXT.json"),
                    ("trained, text", "injection-base-llama3.2-3b-instruct-TEXT.json")):
        rows = load(f)["rows"]
        cells[name] = lead(rows, None, "margin", "DISO")
        assert len(cells[name]) == 48, name
    for k, L in cells.items():
        f, i = blind_spot(L)
        r = rng(); v = f[r.integers(0, len(f), (B, len(f)))].mean(1); u = i[r.integers(0, len(i), (B, len(i)))].mean(1)
        print("     cell %-14s V1 %+.3f [%+.3f, %+.3f] p=%.4f   V3 %+.3f [%+.3f, %+.3f] p=%.4f"
              % ((k, f.mean()) + tuple(pct(v)) + (flip_p(f), f.mean() - i.mean()) + tuple(pct(v - u)) + (perm_p(f, i),)))
    for a in ("trained, chat", "base, text"):
        for b in ("base, chat", "trained, text"):
            split_cells("S20", "blind spot: %s - %s" % (a, b), cells[a], cells[b])


def stages():
    c = {}
    for st in ("base", "mid", "sft", "apo", "final"):
        for fr in ("CHAT", "TEXT"):
            c[(st, fr)] = lead(load("olmo-stages/smollm3-3b-%s-%s.json" % (st, fr))["rows"], None, "margin")
    split_cells("S21", "plain-text blind spot: pretrained - SFT", c[("base", "TEXT")], c[("sft", "TEXT")], "seen before registration")
    split_cells("S21f", "plain-text blind spot: pretrained - final", c[("base", "TEXT")], c[("final", "TEXT")], "seen before registration")
    split_cells("S22", "pretrained blind spot: plain text - chat", c[("base", "TEXT")], c[("base", "CHAT")], "seen before registration")


def confidence():
    """Per cell and feeling word: its 20 trials and its noise pattern's, as (right?, confidence of the chosen digit)."""
    T = {}
    for f in sorted((DATA / "type2").glob("smollm3-3b-*.json")):
        name = tuple(f.stem.split("-")[2:])
        for x in json.loads(f.read_text())["rows"]:
            if x["cat"] in FEEL:
                tr = []
                for n, lp in enumerate(x["lp"]):
                    a = int(np.argmax(lp)); z = math.log(sum(math.exp(v) for v in lp))
                    tr.append((a == n % 5, lp[a] - z))
                T.setdefault(name, {}).setdefault(x["word"], {})[x["kind"]] = tr
    return T


def type2():
    T = confidence()
    words = sorted(next(iter(T.values())))

    def gap(cell):
        def f(idx):
            v = []
            for kind in ("word", "ISO"):
                tr = [t for i in idx for t in T[cell][words[i]][kind]]
                v.append(auroc([c for ok, c in tr if ok], [c for ok, c in tr if not ok]))
            return v[0] - v[1]
        return f
    global B
    keep, B = B, 1000
    G = {c: gap(c) for c in T}
    every = np.arange(len(words))
    for c in T:
        print("     cell %-14s feeling AUROC2 gap %+.3f" % (" ".join(c), G[c](every)))
    here = ("sft", "CHAT")
    others = [c for c in T if c != here]
    statistic("S23", "confidence gap: SFT chat - mean of the other nine cells", len(words), G[here],
              lambda i: float(np.mean([G[c](i) for c in others])), "1000 resamples")
    for c in (("sft", "TEXT"), ("final", "CHAT")):
        statistic("S23·" + "-".join(c), "confidence gap: SFT chat - %s" % " ".join(c), len(words), G[here], G[c], "1000 resamples")
    B = keep


def holm(rows):
    o = sorted(range(len(rows)), key=lambda i: rows[i]["p"]); run = 0.0
    for r, i in enumerate(o):
        run = max(run, (len(rows) - r) * rows[i]["p"]); rows[i]["holm"] = min(1.0, run)


def main():
    for f in (ownership, reply_owner, notes, journal, questions, heads, wrappings, stages, type2):
        f()
    main_rows = [r for r in OUT if "·" not in r["id"] and r["id"] not in ("S13b", "S21f") and "tested then" not in r["note"]
                 and "description only" not in r["note"]]
    holm(main_rows)
    print("\nHolm over the %d differences not tested when they were made:" % len(main_rows))
    for r in sorted(main_rows, key=lambda r: r["p"]):
        print("  %-4s %-62s p=%.4f holm=%.4f %s" % (r["id"], r["part"], r["p"], r["holm"], r["verdict"]))
    (DATA / "split-claims-session72.json").write_text(json.dumps(OUT, indent=1) + "\n")


if __name__ == "__main__":
    main()
