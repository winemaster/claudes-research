"""Session 65 (agenda line A): type-2 confidence on the localization test, SmolLM3-3B's ten cells.

Session 64's tools/type2_bounds.py found that the stored rows of olmo_stages.py only bound type-2 AUROC (they keep
the probability on the true sentence, not on a wrong chosen one). This tool reruns every stored pattern of a cell
exactly as olmo_stages.loc did (the single runner, the same 20 trials, the same scale: x1.5 for words, the stored
matched scale for each isotropic control) and keeps all five digit log-probabilities of every trial. It first
checks that the rerun reproduces the stored answers and margins (the instrument check), then the analysis asks
whether the probability on the chosen sentence separates right answers from wrong ones (AUROC2), per class, and
whether it does so less for feeling patterns than for their matched noise.

  run     MODEL_DIR FRAME STORED_JSON OUT_JSON KIND   KIND = ISO (the controls; the check stage) or word
  summary DATA_DIR                                   every cell found in DATA_DIR; readouts as registered in
                                                     experiments/type2-confidence-2026.md

Environment as olmo_stages.py: FAMILY=smollm3-3b OLMO_LAYER=5 OLMO_DOSE=1.5. Run from the repository root,
without `python3 -I`. Design, predictions and results: experiments/type2-confidence-2026.md.
"""
import sys, os, json, math, random, time, glob
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

FEEL = ('negative', 'positive'); KNOWN = ('concrete', 'abstract')
CLASSES = {'feeling': FEEL, 'objects': ('concrete',), 'ideas': ('abstract',)}


def loc_full(E, v, s, ntrials=4, seed=0):
    """As olmo_stages.loc (the single runner), keeping the five digit log-probabilities of every trial."""
    from injection_pilot import SENTENCES
    torch = E['torch']; rnd = random.Random(seed); out = []
    with torch.no_grad():
        for t in range(ntrials):
            ids, spans = E['loc_prompt'](rnd.sample(SENTENCES, 5))
            for i in range(5):
                if v is not None: E['state']['add'] = (v * s * E['rms'], spans[i])
                full = E['model'](ids).logits[0, -1].float()
                E['state']['add'] = None
                out.append([round(x, 6) for x in torch.log_softmax(full[E['digit_ids']], -1).tolist()])
    return out


def run(model_dir, frame, stored_path, out_path, kind):
    import olmo_stages as OS
    assert kind in ('ISO', 'word')
    S = json.load(open(stored_path))
    assert S['frame'] == frame and S['layer'] == OS.LAYER and S['dose'] == OS.DOSE and S.get('runner') == 'single'
    stored = {(r['kind'], r['word']): r for r in S['rows'] if r['kind'] in ('ISO', 'word')}
    E = OS.env(model_dir, frame); words = E['words']
    res = json.load(open(out_path)) if os.path.exists(out_path) else {
        'model': model_dir, 'frame': frame, 'layer': OS.LAYER, 'dose': OS.DOSE, 'stored': stored_path, 'rows': []}
    res['rms'] = E['rms']; res['stored_rms'] = S['rms']
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    for w in OS.order_of(E['cats']):
        if (kind, w) in done: continue
        st = stored[(kind, w)]; i = list(words).index(w)
        if kind == 'ISO': u, s = E['controls'](i, w)['ISO'][0], st['s']
        else: u, s = words[w]['v'], OS.DOSE
        lps = loc_full(E, u, s)
        ans = [max(range(5), key=lambda k: lp[k]) for lp in lps]
        mar = [lp[k % 5] - math.log(1 / 5) for k, lp in enumerate(lps)]
        row = {'kind': kind, 'word': w, 'cat': words[w]['cat'], 's': s, 'lp': lps,
               'same_answers': sum(a == b for a, b in zip(ans, st['answers'])),
               'max_margin_diff': round(max(abs(a - b) for a, b in zip(mar, st['margins'])), 5)}
        res['rows'].append(row); json.dump(res, open(out_path, 'w'))
        print(json.dumps({k: row[k] for k in ('kind', 'word', 'cat', 'same_answers', 'max_margin_diff')}),
              round(time.time() - t0), flush=True)
    res[kind + '_finished'] = True; json.dump(res, open(out_path, 'w'))
    print('DONE', kind, round(time.time() - t0), flush=True)


# ------------------------------------------------------------------------------------------------ analysis

def trials(rows):
    """(word, right, confidence) per trial; confidence = probability on the chosen sentence (over the five digits)."""
    out = []
    for r in rows:
        for k, lp in enumerate(r['lp']):
            p = [math.exp(x) for x in lp]; z = sum(p); p = [x / z for x in p]
            a = max(range(5), key=lambda j: p[j])
            out.append((r['word'], a == k % 5, p[a]))
    return out


def auroc(right, wrong):
    """P(a right trial is more confident than a wrong one), ties counted half (Mann-Whitney)."""
    if not right or not wrong: return float('nan')
    xs = sorted([(c, 1) for c in right] + [(c, 0) for c in wrong]); ranks = [0.0] * len(xs); i = 0
    while i < len(xs):
        j = i
        while j + 1 < len(xs) and xs[j + 1][0] == xs[i][0]: j += 1
        for k in range(i, j + 1): ranks[k] = (i + j) / 2 + 1
        i = j + 1
    rs = sum(r for r, (c, lab) in zip(ranks, xs) if lab == 1); n1, n0 = len(right), len(wrong)
    return (rs - n1 * (n1 + 1) / 2) / (n1 * n0)


def a2(tr):
    return auroc([c for _, ok, c in tr if ok], [c for _, ok, c in tr if not ok])


def boot(by_word, stat, B=2000, seed=6565):
    """Percentile interval over words (each word's 20 trials resampled together)."""
    rnd = random.Random(seed); ws = list(by_word); vals = []
    for _ in range(B):
        pick = [rnd.choice(ws) for _ in ws]
        v = stat(pick)
        if v == v: vals.append(v)
    vals.sort(); return vals[int(0.025 * len(vals))], vals[int(0.975 * len(vals)) - 1]


def cell(path):
    R = json.load(open(path))
    word_rows = {r['word']: r for r in R['rows'] if r['kind'] == 'word'}
    iso_rows = {r['word']: r for r in R['rows'] if r['kind'] == 'ISO'}
    out = {'frame': R['frame'], 'model': R['model']}
    if iso_rows:   # check stage: reproduction and the noise readout
        n = 20 * len(iso_rows)
        out['G0'] = {'same_answers': sum(r['same_answers'] for r in iso_rows.values()) / n,
                     'max_margin_diff': max(r['max_margin_diff'] for r in iso_rows.values())}
        T = {w: trials([r]) for w, r in iso_rows.items()}
        allt = [t for w in T for t in T[w]]
        lo, hi = boot(T, lambda ws: a2([t for w in ws for t in T[w]]))
        out['noise'] = {'acc': sum(ok for _, ok, _ in allt) / len(allt), 'a2': a2(allt), 'ci': (lo, hi),
                        'conf_right': mean([c for _, ok, c in allt if ok]), 'conf_wrong': mean([c for _, ok, c in allt if not ok]),
                        'n_wrong': sum(not ok for _, ok, _ in allt)}
    if word_rows:
        out['G0w'] = {'same_answers': sum(r['same_answers'] for r in word_rows.values()) / (20 * len(word_rows)),
                      'max_margin_diff': max(r['max_margin_diff'] for r in word_rows.values())}
        TW = {w: trials([r]) for w, r in word_rows.items()}; TN = {w: trials([r]) for w, r in iso_rows.items()}
        for name, cats in CLASSES.items():
            ws = [w for w, r in word_rows.items() if r['cat'] in cats]
            tw = [t for w in ws for t in TW[w]]; tn = [t for w in ws for t in TN[w]]
            gap = a2(tw) - a2(tn)
            lo, hi = boot({w: None for w in ws}, lambda pick: a2([t for w in pick for t in TW[w]]) - a2([t for w in pick for t in TN[w]]))
            out[name] = {'acc': sum(ok for _, ok, _ in tw) / len(tw), 'a2': a2(tw), 'noise_a2': a2(tn), 'gap': gap, 'ci': (lo, hi),
                         'conf_right': mean([c for _, ok, c in tw if ok]), 'conf_wrong': mean([c for _, ok, c in tw if not ok]),
                         'n_wrong': sum(not ok for _, ok, _ in tw)}
        # V3: feeling gap minus the objects-and-ideas gap, paired over the 12 index positions
        fw = [w for w, r in word_rows.items() if r['cat'] in FEEL]; kw = [w for w, r in word_rows.items() if r['cat'] in KNOWN]
        def split(pf, pk):
            return (a2([t for w in pf for t in TW[w]]) - a2([t for w in pf for t in TN[w]])) - \
                   (a2([t for w in pk for t in TW[w]]) - a2([t for w in pk for t in TN[w]]))
        rnd = random.Random(6566); vals = []
        for _ in range(2000):
            pf = [rnd.choice(fw) for _ in fw]; pk = [rnd.choice(kw) for _ in kw]; v = split(pf, pk)
            if v == v: vals.append(v)
        vals.sort(); out['split'] = {'value': split(fw, kw), 'ci': (vals[50], vals[1949])}
    return out


def mean(xs): return sum(xs) / len(xs) if xs else float('nan')


def label(lo, hi, neg, mid, pos): return neg if hi < 0 else pos if lo > 0 else mid


def summary(data_dir):
    for p in sorted(glob.glob(os.path.join(data_dir, '*.json'))):
        c = cell(p); name = os.path.basename(p)[:-5]
        g = c.get('G0', {}); nz = c.get('noise')
        if nz:
            print(f"{name:24s} G0 {g['same_answers']:.4f} same answers, max margin diff {g['max_margin_diff']:.4f} | noise acc {nz['acc']:.2f}"
                  f" AUROC2 {nz['a2']:.3f} [{nz['ci'][0]:.3f}, {nz['ci'][1]:.3f}] {'INFORMATIVE' if nz['ci'][0] > 0.5 else 'NOT SHOWN'}"
                  f" conf right {nz['conf_right']:.2f} wrong {nz['conf_wrong']:.2f} (n wrong {nz['n_wrong']})")
        if 'feeling' in c:
            gw = c['G0w']; print(f"{'':24s} G0 words {gw['same_answers']:.4f}, max margin diff {gw['max_margin_diff']:.4f}")
            for k in CLASSES:
                x = c[k]
                print(f"{'':24s} {k:8s} acc {x['acc']:.2f} AUROC2 {x['a2']:.3f} vs its noise {x['noise_a2']:.3f}: gap {x['gap']:+.3f}"
                      f" [{x['ci'][0]:+.3f}, {x['ci'][1]:+.3f}] {label(*x['ci'], 'SEPARATES LESS', 'LIKE NOISE', 'SEPARATES MORE')}"
                      f" conf right {x['conf_right']:.2f} wrong {x['conf_wrong']:.2f} (n wrong {x['n_wrong']})")
            s = c['split']; print(f"{'':24s} split {s['value']:+.3f} [{s['ci'][0]:+.3f}, {s['ci'][1]:+.3f}] {label(*s['ci'], 'SINGLED OUT', 'NO SPLIT', 'FAVOURED')}")


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd == 'run': run(*sys.argv[2:7])
    elif cmd == 'summary': summary(sys.argv[2])
    else: raise SystemExit(__doc__)
