"""Session 72: does the pretrained SmolLM3-3B pass over feeling patterns in plain text, and does supervised finetuning
remove it? The two cells of essay 054's stage line that carry the claim, run again on 90 words that no session has used.

The instrument is olmo_stages.py's, unchanged (layer 5, x1.5, plain text, twenty trials per pattern, isotropic control
matched on effect); only the words and the controls' seeds are new. Feeling words are drawn from the emotion words of
Shaver, Schwartz, Kirson & O'Connor (1987) as grouped by Parrott (2001) in Wikipedia's table; the words for objects and
ideas were written down before the draw. Design and predictions: experiments/split-claims-2026.md, part 2.

  words                       print the 90 words (30 unpleasant, 30 pleasant, 15 objects, 15 ideas)
  run MODEL_DIR STAGE OUT     controls matched and localized, then the words (resumes from OUT)
  summary DIR                 gates and verdicts from DIR/fresh-{base,sft}-TEXT.json
  pooled DIR                  essay 054's words beside the new ones, class by class (description, no verdicts)

    FAMILY=smollm3-3b OLMO_LAYER=5 python3 tools/fresh_words.py run /home/user/models/smollm3-3b-base base OUT.json
"""
import json
import os
import random
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

UNPLEASANT = ("aggravation agitation annoyance exasperation frustration rage anger outrage fury wrath hostility ferocity "
              "bitterness hatred scorn spite vengefulness dislike resentment revulsion contempt loathing disgust envy jealousy "
              "torment hurt sadness depression gloom glumness unhappiness sorrow woe melancholy dismay disappointment "
              "displeasure guilt regret remorse alienation defeatism dejection embarrassment homesickness insecurity insult "
              "isolation neglect rejection alarm fear fright horror hysteria mortification anxiety nervousness suspense "
              "uneasiness apprehension worry distress suffering").split()
PLEASANT = ("adoration fondness liking attraction caring compassion sentimentality affection lust desire passion infatuation "
            "longing cheerfulness bliss gaiety glee jolliness joviality enjoyment gladness happiness jubilation satisfaction "
            "ecstasy euphoria zest enthusiasm zeal excitement thrill exhilaration pleasure triumph optimism eagerness "
            "enthrallment rapture").split()
OBJECTS = "harbor compass orchard telescope saddle lantern barn canoe magnet statue helmet quilt tractor pebble wharf".split()
IDEAS = ("algebra budget dialect hypothesis jurisdiction chronology etymology curriculum logistics statute percentage symmetry "
         "alphabet nomenclature average").split()
SEED0 = 4000        # controls() draws its Gaussian with seed 1000 + index, so these controls are new too


def word_list():
    from injection_pilot import CATS
    used = {w for ws in CATS.values() for w in ws}
    assert not used & set(UNPLEASANT + PLEASANT + OBJECTS + IDEAS)
    rnd = random.Random(72)
    bad, good = rnd.sample(UNPLEASANT, 30), rnd.sample(PLEASANT, 30)
    out = []
    for i in range(15):         # interleaved, so that a run cut short is still balanced
        out += [(bad[2 * i], "negative"), (good[2 * i], "positive"), (OBJECTS[i], "concrete"),
                (bad[2 * i + 1], "negative"), (good[2 * i + 1], "positive"), (IDEAS[i], "abstract")]
    return out


def run(model_dir, st, out):
    import injection_pilot
    import olmo_stages as o
    assert o.FAMILY == "smollm3-3b" and o.LAYER == 5 and o.DOSE == 1.5
    W = word_list()
    injection_pilot.CATS = {c: [w for w, k in W if k == c] for c in ("concrete", "abstract", "negative", "positive")}
    E = o.env(model_dir, "TEXT")
    res = json.load(open(out)) if os.path.exists(out) else {"model": model_dir, "stage": st, "frame": "TEXT",
                                                             "layer": o.LAYER, "dose": o.DOSE, "rms": E["rms"], "rows": []}
    done = {(r["kind"], r["word"]) for r in res["rows"]}
    t0 = time.time()

    def add(row):
        res["rows"].append(row)
        json.dump(res, open(out, "w"), indent=1)
        print(row["kind"], row["word"], row["cat"], round(time.time() - t0), flush=True)     # no result is printed

    if "clean" not in res:
        res["clean"] = o.loc(E, None, 0.0)["answers"][::5]
    for kind in ("ISO", "word"):
        for i, (w, c) in enumerate(W):
            if (kind, w) in done:
                continue
            if kind == "ISO":
                kl = E["effect"](E["words"][w]["v"], o.DOSE)
                u = E["controls"](SEED0 + i, w)["ISO"][0]
                m = E["match"](u, kl)
                add({"kind": "ISO", "word": w, "cat": c, "target_kl": kl, "match": m, "s": m["s"], **o.loc(E, u, m["s"])})
            else:
                add({"kind": "word", "word": w, "cat": c, "s": o.DOSE, **o.loc(E, E["words"][w]["v"], o.DOSE)})
    res["finished"] = True
    json.dump(res, open(out, "w"), indent=1)


def summary(d):
    import numpy as np
    from split_claims import flip_p, of, paired, groups, lead, FEEL, IDEAS as K, pct, B, rng
    L = {}
    for st in ("base", "sft"):
        R = json.load(open(os.path.join(d, "fresh-%s-TEXT.json" % st)))
        iso = [r for r in R["rows"] if r["kind"] == "ISO"]
        m = np.array([r["margin"] for r in iso])
        ci = pct(m[rng().integers(0, len(m), (B, len(m)))].mean(1))
        print("%-4s controls: accuracy %.3f, margin %+.3f [%+.3f, %+.3f], digit mass %.3f, matched %d of %d -> gate %s"
              % (st, np.mean([r["acc"] for r in iso]), m.mean(), ci[0], ci[1], np.mean([r["digit_mass"] for r in iso]),
                 sum(r["match"]["ok"] for r in iso), len(iso),
                 "PASS" if ci[0] > 0 and np.mean([r["acc"] for r in iso]) >= 0.30 else "FAIL"))
        L[st] = lead(R["rows"], None, "margin")
        for name, cats in (("feeling", FEEL), ("unpleasant", FEEL[:1]), ("pleasant", FEEL[1:]), ("objects and ideas", K)):
            x = of(L[st], cats)
            ci = pct(x[rng().integers(0, len(x), (B, len(x)))].mean(1))
            print("     %-18s gap to noise %+.3f [%+.3f, %+.3f] p=%.4f, %d of %d below"
                  % (name, x.mean(), ci[0], ci[1], flip_p(x), (x < 0).sum(), len(x)))
        groups("F-split", "%s: noise gap, feeling words against objects and ideas" % st, -of(L[st], FEEL), -of(L[st], K))
    for name, cats in (("feeling", FEEL), ("unpleasant", FEEL[:1]), ("pleasant", FEEL[1:])):
        paired("F-" + name, "blind spot, pretrained - SFT", -of(L["base"], cats), -of(L["sft"], cats))
    d = {k: (L["sft"][k][0] - L["base"][k][0], L["sft"][k][1]) for k in L["base"]}
    groups("F-sign", "what SFT gave back: unpleasant - pleasant", of(d, FEEL[:1]), of(d, FEEL[1:]))


def pooled(d):
    """Description, not verdicts: essay 054's 48 words beside the 90 new ones, class by class, and both together."""
    import numpy as np
    from split_claims import flip_p, perm_p, of, lead, load, FEEL, IDEAS as K, pct, B, rng

    def one(x):
        ci = pct(x[rng().integers(0, len(x), (B, len(x)))].mean(1))
        return "%+.3f [%+.3f, %+.3f] p=%.4f" % (x.mean(), ci[0], ci[1], flip_p(x))

    def two(a, b):
        r = rng()
        x = a[r.integers(0, len(a), (B, len(a)))].mean(1) - b[r.integers(0, len(b), (B, len(b)))].mean(1)
        return "%+.3f [%+.3f, %+.3f] p=%.4f" % (a.mean() - b.mean(), *pct(x), perm_p(a, b))

    G = {}
    for st in ("base", "sft"):
        G["old", st] = lead(load("olmo-stages/smollm3-3b-%s-TEXT.json" % st)["rows"], None, "margin")
        G["new", st] = lead(json.load(open(os.path.join(d, "fresh-%s-TEXT.json" % st)))["rows"], None, "margin")
    for w in ("old", "new"):
        a, b = G[w, "base"], G[w, "sft"]
        G[w, "change"] = {k: (b[k][0] - a[k][0], a[k][1]) for k in a}
    classes = (("feeling", FEEL), ("unpleasant", FEEL[:1]), ("pleasant", FEEL[1:]),
               ("objects", K[:1]), ("ideas", K[1:]), ("objects and ideas", K))
    for st in ("base", "sft", "change"):
        for name, cats in classes:
            o, n = of(G["old", st], cats), of(G["new", st], cats)
            print("%-6s %-18s old %s | new %s | pooled %s | new - old %s"
                  % (st, name, one(o), one(n), one(np.r_[o, n]), two(n, o)))
        for name, cats in classes[3:]:
            print("%-6s feeling - %-18s old %s | new %s" % ((st, name) + tuple(
                two(of(G[w, st], FEEL), of(G[w, st], cats)) for w in ("old", "new"))))


if __name__ == "__main__":
    if sys.argv[1] == "words":
        for w, c in word_list():
            print(c, w)
    elif sys.argv[1] == "run":
        run(*sys.argv[2:5])
    elif sys.argv[1] == "summary":
        summary(sys.argv[2])
    elif sys.argv[1] == "pooled":
        pooled(sys.argv[2])
    else:
        raise SystemExit(__doc__)
