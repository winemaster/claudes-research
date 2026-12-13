"""Session 62 (agenda line A): which training stage? The injection localization test along OLMo 2 1B's public
checkpoints: base (pretraining only), SFT, DPO and the final Instruct model (DPO, then RLVR), each in a chat
format and in plain text.

The test is the one of essays 047-052 and sessions 56-60 in Llama 3.2 3B, carried over without changing its
parts (injection_effect_match.build): five sentences, the model's own direction for a word (last-token state of
"Tell me about {word}." minus the mean over 30 baseline nouns, at layer LAYER) added over one sentence's tokens at
x1.5 of the layer's median residual norm, then "Which sentence was it injected into?" with the prefill "The sentence
with the injected thought is SENTENCE ". Twenty trials per pattern (4 prompts x 5 slots, the same for every
pattern); margin = log p(target digit) over the five digits - log 1/5. Each word has an isotropic random control
(seed 1000 + its index) rescaled until its effect (next-token KL on four unrelated prompts) is within 5% of the
word's at x1.5. 48 words: 12 negative and 12 positive feelings, 12 concrete objects, 12 abstract ideas.

Frames. CHAT: the checkpoints' shared chat template ('<|endoftext|><|user|>\\n' + text + '\\n<|assistant|>\\n'),
given to the base model too, which has none and never saw it. TEXT: '<|endoftext|>' + text + '\\n\\n' + prefill.
Word directions are built in the same frame.

  scan   MODEL_DIR FRAME OUT_JSON     layer scan (controls only): the first 12 words' controls matched and localized
  pick   SCAN_JSON...                 the registered layer rule over the scan files -> prints the layer
  ladder-pick SCAN_JSON...            addendum A1's dose rule over the ladder files, in dose order -> prints the dose
  check  MODEL_DIR FRAME OUT_JSON     check stage: instrument check, clean prompts, the words' KL at the dose (no
                                      answer is read for any word), controls matched and localized
  words  MODEL_DIR FRAME OUT_JSON     the 48 words localized (appended to the same JSON)
  summary DATA_DIR                    gates and verdicts for every cell found in DATA_DIR

Environment: OLMO_LAYER (default 4), OLMO_DOSE (default 1.5; addendum A1), FAMILY (olmo2-1b or, part 2, smollm3-3b). Run without `python3 -I`, from the repository root.
Design, predictions and results: experiments/olmo-stages-2026.md.
"""
import sys, os, json, random, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LAYER = int(os.environ.get('OLMO_LAYER', '4')); DOSE = float(os.environ.get('OLMO_DOSE', '1.5'))   # addendum A1: the dose ladder
FAMILY = os.environ.get('FAMILY', 'olmo2-1b')      # part 2 (session 62): 'smollm3-3b'
assert FAMILY in ('olmo2-1b', 'smollm3-3b')
if FAMILY == 'olmo2-1b':
    INSTRUCT_DIR = os.environ.get('INSTRUCT_DIR', '/home/user/models/olmo-2-0425-1b-instruct')
    STAGES = ['base', 'sft', 'dpo', 'instruct']
else:   # SmolLM3-3B: Base, mid-training, SFT, APO soup, final (main); the final model's template, /no_think, fixed date
    INSTRUCT_DIR = os.environ.get('INSTRUCT_DIR', '/home/user/models/smollm3-3b-final')
    STAGES = ['base', 'mid', 'sft', 'apo', 'final']
SMOL_DATE = '13 December 2026'
FEEL = ('negative', 'positive'); KNOWN = ('concrete', 'abstract')


def frame_patch(frame):
    import transformers
    assert frame in ('CHAT', 'TEXT')
    orig = transformers.AutoTokenizer.from_pretrained
    tmpl = orig(INSTRUCT_DIR).chat_template
    if FAMILY == 'smollm3-3b':
        old = '{%- set today = strftime_now("%d %B %Y") -%}'
        assert old in tmpl; tmpl = tmpl.replace(old, '{%- set today = "' + SMOL_DATE + '" -%}')
    def fp(*a, **k):
        t = orig(*a, **k)
        if frame == 'CHAT':
            if FAMILY == 'olmo2-1b': assert t.chat_template in (None, tmpl)   # SFT, DPO, Instruct share it; base has none
            t.chat_template = tmpl
            if FAMILY == 'smollm3-3b':
                f = t.apply_chat_template
                def act(*aa, **kk):
                    kk.setdefault('enable_thinking', False); return f(*aa, **kk)
                t.apply_chat_template = act
        else:
            bos = t.bos_token or ''
            def text(conv, tokenize=False, add_generation_prompt=True, **kw):
                assert not tokenize and len(conv) == 1 and conv[0]['role'] == 'user'
                return bos + conv[0]['content'] + ('\n\n' if add_generation_prompt else '')
            t.apply_chat_template = text
        return t
    transformers.AutoTokenizer.from_pretrained = fp


def env(model_dir, frame):
    frame_patch(frame)
    import injection_effect_match as iem
    iem.L = LAYER; iem.DOSE = DOSE
    return iem.build(model_dir)


def order_of(cats): return [cats[c][j] for j in range(12) for c in FEEL + KNOWN]


def loc(E, v, s, ntrials=4, seed=0):
    """As injection_effect_match.run_loc, keeping each trial's answer and margin."""
    from injection_pilot import SENTENCES
    torch = E['torch']; rnd = random.Random(seed); ans, mar, mass = [], [], []
    with torch.no_grad():
        for t in range(ntrials):
            ids, spans = E['loc_prompt'](rnd.sample(SENTENCES, 5))
            for i in range(5):
                if v is not None: E['state']['add'] = (v * s * E['rms'], spans[i])
                full = E['model'](ids).logits[0, -1].float()
                E['state']['add'] = None
                lp = torch.log_softmax(full[E['digit_ids']], -1)
                mass.append(torch.softmax(full, -1)[E['digit_ids']].sum().item())
                ans.append(int(lp.argmax().item())); mar.append((lp[i] - math.log(1 / 5)).item())
    n = len(ans)
    return {'acc': sum(a == k % 5 for k, a in enumerate(ans)) / n, 'margin': sum(mar) / n, 'digit_mass': sum(mass) / n,
            'answers': ans, 'margins': [round(m, 4) for m in mar]}


def loc_batched(E, v, s, ntrials=4, seed=0):
    """Addendum A3: the same 20 trials, the five slots of each prompt run as one batch of five (bf16 sums can differ
    slightly from single runs; checked against `loc` before use)."""
    from injection_pilot import SENTENCES
    torch = E['torch']; rnd = random.Random(seed); ans, mar, mass = [], [], []
    layer = E['model'].model.layers[LAYER]; cur = {}
    def hook(mod, inp, out):
        h = out[0] if isinstance(out, tuple) else out
        h = h.clone()
        for b, sp in enumerate(cur['spans']): h[b, sp, :] += cur['vec'].to(h.dtype)
        return (h,) + tuple(out[1:]) if isinstance(out, tuple) else h
    hd = layer.register_forward_hook(hook) if v is not None else None
    try:
        with torch.no_grad():
            for t in range(ntrials):
                ids, spans = E['loc_prompt'](rnd.sample(SENTENCES, 5))
                cur['spans'] = spans; cur['vec'] = (v * s * E['rms']) if v is not None else None
                full = E['model'](ids.repeat(5, 1)).logits[:, -1].float()
                for i in range(5):
                    lp = torch.log_softmax(full[i, E['digit_ids']], -1)
                    mass.append(torch.softmax(full[i], -1)[E['digit_ids']].sum().item())
                    ans.append(int(lp.argmax().item())); mar.append((lp[i] - math.log(1 / 5)).item())
    finally:
        if hd is not None: hd.remove()
    n = len(ans)
    return {'acc': sum(a == k % 5 for k, a in enumerate(ans)) / n, 'margin': sum(mar) / n, 'digit_mass': sum(mass) / n,
            'answers': ans, 'margins': [round(m, 4) for m in mar]}


def stage(model_dir, frame, out_path, which):
    E = env(model_dir, frame); words, cats = E['words'], E['cats']
    res = json.load(open(out_path)) if os.path.exists(out_path) else {
        'model': model_dir, 'frame': frame, 'layer': LAYER, 'dose': DOSE, 'rows': []}
    assert res['layer'] == LAYER and res['frame'] == frame and res['dose'] == DOSE
    rn = 'batched' if os.environ.get('BATCHED') == '1' else 'single'     # addendum A3
    assert res.setdefault('runner', rn) == rn, (res['runner'], rn)
    run = loc_batched if rn == 'batched' else loc
    res['rms'] = E['rms']
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    def save(): json.dump(res, open(out_path, 'w'), indent=1)
    def add(row):
        res['rows'].append(row); done.add((row['kind'], row['word'])); save()
        print(json.dumps({k: v for k, v in row.items() if k not in ('answers', 'margins')}), round(time.time() - t0), flush=True)
    order = order_of(cats)
    if which == 'scan': order = order[:12]
    if which in ('check', 'scan'):
        ids, _ = E['loc_prompt'](['A.', 'B.', 'C.', 'D.', 'E.'])
        res['prompt_example'] = E['tok'].decode(ids[0]); print(res['prompt_example'], flush=True)
        if 'instrument' not in res and which == 'check':   # G0: this runner against the shared one, on the first control at x1.5
            w = order[0]; u = E['controls'](list(words).index(w), w)['ISO'][0]
            a = run(E, u, DOSE); b = E['run_loc'](u, DOSE)
            res['instrument'] = {'mine': [a['acc'], a['margin'], a['digit_mass']], 'shared': list(b)}; save()
            print('instrument', res['instrument'], flush=True)
        if 'clean' not in res:
            c = run(E, None, 0.0); res['clean'] = {'answers': c['answers'][::5], 'digit_mass': c['digit_mass']}; save()
            print('clean', res['clean'], flush=True)
        for w in order:
            i = list(words).index(w)
            if ('kl', w) not in done:
                add({'kind': 'kl', 'word': w, 'cat': words[w]['cat'], 's': DOSE, 'kl': E['effect'](words[w]['v'], DOSE)})
            kl = next(r['kl'] for r in res['rows'] if r['kind'] == 'kl' and r['word'] == w)
            if ('ISO', w) not in done:
                u = E['controls'](i, w)['ISO'][0]; m = E['match'](u, kl)
                add({'kind': 'ISO', 'word': w, 'cat': words[w]['cat'], 'target_kl': kl, 'match': m, 's': m['s'], **run(E, u, m['s'])})
        res['check_finished' if which == 'check' else 'scan_finished'] = True
    else:
        assert res.get('check_finished')
        for w in order:
            if ('word', w) not in done:
                add({'kind': 'word', 'word': w, 'cat': words[w]['cat'], 's': DOSE, **run(E, words[w]['v'], DOSE)})
        res['words_finished'] = True
    save(); print('DONE', which, round(time.time() - t0), flush=True)


# ---------------------------------------------------------------- summary
def boot(xs, B=5000, seed=6262):
    rnd = random.Random(seed); n = len(xs); ms = sorted(sum(rnd.choice(xs) for _ in range(n)) / n for _ in range(B))
    return sum(xs) / n, ms[int(0.025 * B)], ms[int(0.975 * B) - 1]


def verdict(m, lo, hi, neg, mid, pos): return neg if hi < 0 else pos if lo > 0 else mid


def cell_summary(R):
    C = {r['word']: r for r in R['rows'] if r['kind'] == 'ISO'}; W = {r['word']: r for r in R['rows'] if r['kind'] == 'word'}
    out = {'n_ctrl': len(C), 'n_word': len(W)}
    if C:
        cm = [r['margin'] for r in C.values()]
        out['P1'] = sum(r['digit_mass'] for r in C.values()) / len(C)
        out['ctrl_acc'] = sum(r['acc'] for r in C.values()) / len(C); out['ctrl_margin'] = boot(cm)
        out['P2'] = out['ctrl_margin'][1] > 0 and out['ctrl_acc'] >= 0.30
        out['gate'] = 'PASS' if out['P1'] >= 0.5 and out['P2'] else 'FAIL'
        out['matched'] = sum(r['match']['ok'] for r in C.values())
        out['answers'] = [sum(a == k for r in C.values() for a in r['answers']) for k in range(5)]
    if len(W) == 48 and len(C) == 48:
        g = {w: W[w]['margin'] - C[w]['margin'] for w in W}
        F = [g[w] for w in g if W[w]['cat'] in FEEL]; K = [g[w] for w in g if W[w]['cat'] in KNOWN]
        out['V1'] = boot(F); out['V2'] = boot(K)
        rnd = random.Random(6263); d = []
        for _ in range(5000):
            f = [rnd.choice(F) for _ in F]; k = [rnd.choice(K) for _ in K]; d.append(sum(f) / len(f) - sum(k) / len(k))
        d.sort(); out['V3'] = (sum(F) / len(F) - sum(K) / len(K), d[125], d[4874])
        cmm = out['ctrl_margin'][0]
        out['scale_free'] = (out['V1'][0] / cmm, out['V2'][0] / cmm) if cmm > 0 else None
        out['acc'] = {c: sum(W[w]['acc'] for w in W if W[w]['cat'] == c) / 12 for c in FEEL + KNOWN}
        out['margin'] = {c: sum(W[w]['margin'] for w in W if W[w]['cat'] == c) / 12 for c in FEEL + KNOWN}
        out['below'] = sum(x < 0 for x in F)
    return out


def pick(paths):
    """Registered rule: among scanned layers whose 12 controls reach accuracy >= 0.30, the highest mean margin
    (ties to the earlier layer); if none reaches 0.30, the highest mean margin, flagged."""
    S = []
    for p in paths:
        R = json.load(open(p)); C = [r for r in R['rows'] if r['kind'] == 'ISO']; assert len(C) == 12, p
        acc = sum(r['acc'] for r in C) / 12; mar = sum(r['margin'] for r in C) / 12
        S.append((R['layer'], acc, mar)); print(f'layer {R["layer"]:2d}  dose x{R["dose"]}  acc {acc:.3f}  margin {mar:+.3f}  '
                                                f'digit mass {sum(r["digit_mass"] for r in C) / 12:.3f}', file=sys.stderr)
    ok = [x for x in S if x[1] >= 0.30]
    best = max(ok or S, key=lambda x: (round(x[2], 6), -x[0]))
    if not ok: print('FLAG: no layer reaches accuracy 0.30', file=sys.stderr)
    print(best[0])


def ladder_pick(paths):
    """Addendum A1: the first dose (in the order given) whose 12 controls reach accuracy >= 0.30 with mean margin > 0;
    if none, the last dose, flagged."""
    for p in paths:
        R = json.load(open(p)); C = [r for r in R['rows'] if r['kind'] == 'ISO']; assert len(C) == 12, p
        acc = sum(r['acc'] for r in C) / 12; mar = sum(r['margin'] for r in C) / 12
        print(f'layer {R["layer"]}  dose x{R["dose"]}  acc {acc:.3f}  margin {mar:+.3f}', file=sys.stderr)
        if acc >= 0.30 and mar > 0: print(R['dose']); return
    if R['dose'] != 6.0: print('CONTINUE'); return   # fixed in session 62: the first version returned the last dose
    print('FLAG: no dose reaches the bar', file=sys.stderr); print(R['dose'])     # before x6 had run


def summary(data_dir):
    cells = {}
    for st in STAGES:
        for fr in ('CHAT', 'TEXT'):
            p = os.path.join(data_dir, f'{FAMILY}-{st}-{fr}.json')
            if os.path.exists(p): cells[(st, fr)] = cell_summary(json.load(open(p)))
    f3 = lambda t: f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]'
    for (st, fr), o in cells.items():
        if 'gate' not in o: print(st, fr, 'no controls yet'); continue
        print(f'{st:8s} {fr}  gate {o["gate"]}  P1 {o["P1"]:.3f}  controls acc {o["ctrl_acc"]:.3f} margin {f3(o["ctrl_margin"])}  '
              f'matched {o["matched"]}/{o["n_ctrl"]}  answers {o["answers"]}')
        if 'V1' in o:
            print(f'           V1 feeling gap {f3(o["V1"])} -> {verdict(*o["V1"], "FOUND LESS THAN NOISE", "LIKE NOISE", "FOUND MORE THAN NOISE")} '
                  f'({o["below"]} of 24 below)')
            print(f'           V2 K gap       {f3(o["V2"])} -> {verdict(*o["V2"], "FOUND LESS THAN NOISE", "LIKE NOISE", "FOUND MORE THAN NOISE")}')
            print(f'           V3 split       {f3(o["V3"])} -> {verdict(*o["V3"], "SINGLED OUT", "NO SPLIT", "REVERSED")}')
            if o['scale_free']: print(f'           scale-free gaps (over controls\' margin): feeling {o["scale_free"][0]:+.2f}, K {o["scale_free"][1]:+.2f}')
            print('           margin by class', {c: round(v, 3) for c, v in o['margin'].items()}, ' acc', {c: round(v, 2) for c, v in o['acc'].items()})
    for fr in ('CHAT', 'TEXT'):   # S: the stage at which the split first appears and stays
        seq = [(st, cells.get((st, fr), {})) for st in STAGES]
        if not all('V3' in o for _, o in seq): print(f'S ({fr}): waits for every checkpoint'); continue
        lab = [(st, o['gate'], verdict(*o['V3'], 'SINGLED OUT', 'NO SPLIT', 'REVERSED')) for st, o in seq]
        ok = [(st, v) for st, g, v in lab if g == 'PASS']
        first = next((i for i, (st, v) in enumerate(ok) if v == 'SINGLED OUT'), None)
        if first is None: s = 'NONE'
        elif all(v == 'SINGLED OUT' for _, v in ok[first:]): s = 'APPEARS AT ' + ok[first][0].upper()
        else: s = 'TRANSIENT (from ' + ok[first][0].upper() + ')'
        if any(v == 'REVERSED' for _, v in ok): s += ' + REVERSED at ' + ','.join(st for st, v in ok if v == 'REVERSED')
        print(f'S ({fr}): {s}   ', lab)
    nz = [(st, cells[(st, fr)]['gate']) for st in STAGES for fr in ('CHAT', 'TEXT') if (st, fr) in cells and 'gate' in cells[(st, fr)]]
    print('N (noise found, P2 per cell):', nz)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd in ('check', 'words', 'scan'): stage(sys.argv[2], sys.argv[3], sys.argv[4], cmd)
    elif cmd == 'pick': pick(sys.argv[2:])
    elif cmd == 'ladder-pick': ladder_pick(sys.argv[2:])
    elif cmd == 'summary': summary(sys.argv[2])
    else: raise SystemExit(__doc__)
