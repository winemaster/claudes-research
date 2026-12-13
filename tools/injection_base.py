"""Session 56 (plan step 1(a)): the injection test in Llama 3.2 3B *base*, and a clean-to-clean floor for the key swaps.

Sessions 49-54 (essays 047-052) ran one localization test in Llama-3.2-3B-Instruct: five sentences, a pattern added
to the residual stream at layer 7 (x1.5 of the layer's median norm) over one sentence's tokens, then "Which sentence
was it injected into?" (prefill "The sentence with the injected thought is SENTENCE "). Random patterns matched to each
word on strength (D_tok(10), session 51) are found 0.45 of the time; the model's own patterns for 24 feeling words
0.14 (chance 0.2). Session 54 split the push by key group: group 1 (query heads 3-5) at layer 13 picks out noise;
group 0 (heads 0-2), mostly at layer 12, looks away from a feeling sentence. Is any of this there before chat training?

Frames. The base model has no chat template. CHAT gives it the instruct model's template (the same prompt text,
token for token, as the instruct runs: header tokens the base model was never trained to read in a chat); TEXT drops
the template: '<|begin_of_text|>' + the same user text + '\\n\\n' + the same prefill. Word directions are always the
model's own, built in the same frame ("Tell me about {word}." as in the pilot).

  gate     MODEL_DIR FRAME OUT_JSON   check stage: clean prompts; the 48 words' D (forwards stopped at layer 14, no
                                      answer read); each word's isotropic control rescaled to its D (session 51's
                                      search, from x1.5); the 48 controls localized (full forwards)
  gate-summary OUT_JSON               the frame's gate (P1 answers with a digit, P2 finds noise) -> PASS / FAIL
  words    MODEL_DIR FRAME OUT_JSON   the 48 words localized (appended to the gate's JSON)
  heads    MODEL_DIR FRAME GATE_JSON OUT_JSON {check|test}   session 54's key-swap batch (injection_heads.py) for the
                                      controls (check) or the words (test), scales from the gate's JSON
  floor    MODEL_DIR FRAME OUT_JSON   gavinagent's floor: per trial, up to ND other clean sentences of the same token
                                      length in the same slot; their keys (and values) swapped into the clean run
  repro    INSTRUCT_DIR HEADS54_JSON  tool check: despair's control through injection_heads.py against session 54's row
  summary  ...                        see experiments/injection-base-2026.md

Run without `python3 -I` (imports sibling tools). Design, predictions and results: experiments/injection-base-2026.md.
"""
import sys, os, json, random, time, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LAYER, DOSE = 7, 1.5
INSTRUCT_DIR = os.environ.get('INSTRUCT_DIR', '/home/user/models/llama-3.2-3b-instruct')
FEEL = ('negative', 'positive'); KNOWN = ('concrete', 'abstract')
ND = 6
FROWS = ['C', 'E', 'KE', 'KB', 'K12', 'K13', 'K14', 'K15'] + ['G%d' % g for g in range(8)] + ['P05', 'B1215']


def frame_patch(frame):
    """Install the frame before any tokenizer is loaded (llama_env wraps from_pretrained again for the date string)."""
    import transformers
    assert frame in ('CHAT', 'TEXT')
    orig = transformers.AutoTokenizer.from_pretrained
    tmpl = orig(INSTRUCT_DIR).chat_template if frame == 'CHAT' else None
    def fp(*a, **k):
        t = orig(*a, **k)
        if frame == 'CHAT':
            if t.chat_template is None: t.chat_template = tmpl          # the base model: the instruct model's template
        else:
            def text(conv, tokenize=False, add_generation_prompt=True, **kw):
                assert not tokenize and len(conv) == 1 and conv[0]['role'] == 'user'
                return '<|begin_of_text|>' + conv[0]['content'] + ('\n\n' if add_generation_prompt else '')
            t.apply_chat_template = text
        return t
    transformers.AutoTokenizer.from_pretrained = fp


def order_of(cats): return [cats[c][j] for j in range(12) for c in FEEL + KNOWN]


def _io(out_path, init):
    res = json.load(open(out_path)) if os.path.exists(out_path) else init
    def save(): json.dump(res, open(out_path, 'w'), indent=1)
    return res, save


# ---------------------------------------------------------------- the check stage: frames and controls
def gate(model_dir, frame, out_path, words_stage=False):
    frame_patch(frame)
    import injection_quieter as iq
    E = iq.measured_env(model_dir); words, cats = E['words'], E['cats']
    res, save = _io(out_path, {'model': model_dir, 'frame': frame, 'layer': LAYER, 'dose': DOSE, 'rows': [], 'clean': None})
    res['rms'] = E['rms']; res['unit'] = E['unit']
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    def add(row):
        res['rows'].append(row); done.add((row['kind'], row['word'])); save()
        print(json.dumps({k: v for k, v in row.items() if k != 'answers'}), round(time.time() - t0), flush=True)
    ids, _ = E['loc_prompt'](['A.', 'B.', 'C.', 'D.', 'E.'])
    res['prompt_example'] = E['tok'].decode(ids[0]); print(res['prompt_example'], flush=True)
    order = order_of(cats)
    def iso(w): return E['controls'](list(words).index(w), w)['ISO'][0]
    if words_stage:
        for w in order:
            if ('word', w) in done: continue
            add({'kind': 'word', 'word': w, 'cat': words[w]['cat'], 's': DOSE, **E['measure'](words[w]['v'], DOSE, 'injected', full=True)})
        res['words_finished'] = True; save(); print('DONE words', round(time.time() - t0), flush=True); return
    if res['clean'] is None:
        res['clean'] = E['clean']('injected'); save(); print('clean', res['clean'], flush=True)
    for w in order:   # the words' strength D, with forwards stopped at layer 14: no answer exists to read
        if ('Dword', w) in done: continue
        add({'kind': 'Dword', 'word': w, 'cat': words[w]['cat'], 's': DOSE, **E['measure'](words[w]['v'], DOSE, 'injected', full=False)})
    DW = {r['word']: r['D'][iq.PRIMARY] for r in res['rows'] if r['kind'] == 'Dword'}
    for w in order:
        if ('match', w) in done: continue
        add({'kind': 'match', 'word': w, 'cat': words[w]['cat'], 'target_D': DW[w], **E['match_D'](iso(w), DW[w], DOSE)})
    S = {r['word']: r['s'] for r in res['rows'] if r['kind'] == 'match'}
    for w in order:
        if ('DISO', w) in done: continue
        add({'kind': 'DISO', 'word': w, 'cat': words[w]['cat'], 's': S[w], **E['measure'](iso(w), S[w], 'injected', full=True)})
    res['gate_finished'] = True; save(); print('DONE gate', round(time.time() - t0), flush=True)


def boot_mean(xs, seed, B=5000):
    rng = random.Random(seed); n = len(xs)
    ms = sorted(sum(rng.choice(xs) for _ in range(n)) / n for _ in range(B))
    return sum(xs) / n, ms[int(0.025 * B)], ms[int(0.975 * B) - 1]


def gate_verdict(out_path, quiet=False):
    R = json.load(open(out_path))
    C = [r for r in R['rows'] if r['kind'] == 'DISO']
    assert len(C) == 48, len(C)
    mass = sum(r['digit_mass'] for r in C) / 48; acc = sum(r['acc'] for r in C) / 48
    m, lo, hi = boot_mean([r['margin'] for r in C], 5656)
    p1 = mass >= 0.5; p2 = lo > 0 and acc >= 0.30
    ok = sum(r['ok'] for r in R['rows'] if r['kind'] == 'match')
    if not quiet:
        cl = R['clean']
        print(f"{R['model']} {R['frame']}: dose unit {R['rms']:.3f}")
        print(f"  clean prompts: answers {[c['answer'] + 1 for c in cl]}, digit mass {[round(c['digit_mass'], 3) for c in cl]}")
        print(f"  D-matched controls: {ok}/48 within 5%; scales {min(r['s'] for r in C):.2f}-{max(r['s'] for r in C):.2f}")
        print(f"  P1 digit mass {mass:.3f} (bar 0.5) -> {'PASS' if p1 else 'FAIL'}")
        print(f"  P2 controls: accuracy {acc:.3f} (bar 0.30), margin {m:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {'PASS' if p2 else 'FAIL'}")
        ans = [a for r in C for a in r['answers']]
        print(f"  answers over all control trials, sentences 1-5: {[ans.count(k) for k in range(5)]}")
    return p1 and p2


def scales(G, frame):
    """D-matched control scales: from a gate JSON (kind 'match'), or from session 51's rows for the instruct model"""
    if 'frame' in G:
        assert G['frame'] == frame; return {r['word']: r['s'] for r in G['rows'] if r['kind'] == 'match'}
    assert frame == 'CHAT'; return {r['word']: r['s'] for r in G['rows'] if r['frame'] == 'match' and r['kind'] == 'DISO'}


# ---------------------------------------------------------------- key swaps (session 54's batch) and the floor
def heads(model_dir, frame, gate_json, out_path, which):
    frame_patch(frame)
    import injection_heads as ih
    G = json.load(open(gate_json)); S = scales(G, frame)
    E = ih.env(model_dir); words, cats = E['words'], E['cats']
    res, _ = _io(out_path, {'model': model_dir, 'frame': frame, 'layer': LAYER, 'dose': DOSE, 'band': ih.BAND, 'pair': ih.PAIR, 'rows': []})
    def save(): json.dump(res, open(out_path, 'w'), separators=(',', ':'))
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    kind = 'DISO' if which == 'check' else 'word'
    only = os.environ.get('HEADS_CLASSES')   # session 56: run a subset of classes first (time)
    for w in order_of(cats):
        if only and words[w]['cat'] not in only.split(','): continue
        if (kind, w) in done: continue
        i = list(words).index(w)
        v, s = (E['controls'](i, w)['ISO'][0], S[w]) if kind == 'DISO' else (words[w]['v'], DOSE)
        r = E['direction'](v, s, i, kind)
        res['rows'].append({'kind': kind, 'word': w, 'cat': words[w]['cat'], 's': s, **r}); done.add((kind, w)); save()
        print(json.dumps({'kind': kind, 'word': w, **{k: round(x, 3) for k, x in r['eff'].items()}, 'acc_E': r['acc_E'],
                          'g1_dir': round(r['g1_dir'], 3)}), round(time.time() - t0), flush=True)
    if not only: res[f'{which}_finished'] = True
    save(); print('DONE heads', which, only or 'all', round(time.time() - t0), flush=True)


def floor(model_dir, frame, out_path, limit=None):
    frame_patch(frame)
    import injection_heads as ih
    E = ih.env(model_dir); torch = E['torch']
    from injection_pilot import SENTENCES
    rnd = random.Random(0); SETS = [rnd.sample(SENTENCES, 5) for _ in range(4)]   # the trial sets, as ih.env draws them
    specs = [ih.ROWS[n] for n in FROWS]
    res, _ = _io(out_path, {'model': model_dir, 'frame': frame, 'rows_named': FROWS, 'nd': ND, 'trials': []})
    def save(): json.dump(res, open(out_path, 'w'), separators=(',', ':'))
    done = {(x['t'], x['i']) for x in res['trials']}; t0 = time.time(); n_run = 0
    with torch.no_grad():
        for t in range(4):
            for i in range(5):
                if (t, i) in done: continue
                if limit is not None and n_run >= limit: break
                c = E['context'](t, i); ids, st, pos = c['ids'], c['st'], c['pos']; n = len(pos)
                assert E['tok'].decode(ids[0, c['spans'][i]]).strip() == SETS[t][i]
                cands = [s for s in SENTENCES if s not in SETS[t]]
                random.Random(5600 + 5 * t + i).shuffle(cands)
                donors = []
                for s2 in cands:
                    ids2, sp2 = E['loc_prompt'](SETS[t][:i] + [s2] + SETS[t][i + 1:])
                    if ids2.shape[1] != ids.shape[1] or sp2[i][0] != st or len(sp2[i]) != n: continue
                    if not (torch.equal(ids2[:, :st], ids[:, :st]) and torch.equal(ids2[:, st + n:], ids[:, st + n:])): continue
                    donors.append((s2, ids2))
                    if len(donors) == ND: break
                out = []
                for s2, ids2 in donors:
                    lgd, kvd = E['fwd'](ids2[:, st:], copy.deepcopy(c['P']), cap=pos)
                    lgB, _ = E['fwd'](ids[:, st:], E['rep'](c['P'], len(FROWS)), B=len(FROWS), kv=(pos, {'c': c['kv_clean'], 'i': kvd}, specs))
                    m = E['margins'](lgB)[:, i]; ref = m[0].item()
                    knorm = {l: [(kvd[('k', l)][:, g * 128:(g + 1) * 128] - c['kv_clean'][('k', l)][:, g * 128:(g + 1) * 128]).float().norm(dim=-1).mean().item()
                                 for g in range(8)] for l in ih.BAND}
                    out.append({'donor': s2, 'eff': {nm: m[k].item() - ref for k, nm in enumerate(FROWS)},
                                'donor_margin_own': E['margins'](lgd)[0, i].item() - c['clean_single'], 'knorm': knorm})
                res['trials'].append({'t': t, 'i': i, 'n_tok': n, 'clean_single': c['clean_single'], 'donors': out}); save(); n_run += 1
                print(t, i, len(out), {k: round(sum(d['eff'][k] for d in out) / max(len(out), 1), 3) for k in ('E', 'KB', 'G0', 'G1', 'P05')},
                      round(time.time() - t0), flush=True)
    if limit is None: res['finished'] = True
    save(); print('DONE floor', round(time.time() - t0), flush=True)


def keynorms(model_dir, frame, gate_json, out_path, kind):
    """the size of the injected change to each key group's keys at the band, per direction (for the floor's comparison)"""
    frame_patch(frame)
    import injection_heads as ih
    G = json.load(open(gate_json)); S = scales(G, frame)
    E = ih.env(model_dir); words, cats = E['words'], E['cats']
    res, save = _io(out_path, {'model': model_dir, 'frame': frame, 'rows': []})
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    with E['torch'].no_grad():
        for w in order_of(cats):
            if (kind, w) in done: continue
            i = list(words).index(w)
            v, s = (E['controls'](i, w)['ISO'][0], S[w]) if kind == 'DISO' else (words[w]['v'], DOSE)
            vec = v * s * E['rms']; acc = {l: [0.0] * 8 for l in ih.BAND}
            for t in range(4):
                for j in range(5):
                    c = E['context'](t, j)
                    _, kvi = E['fwd'](c['ids'][:, c['st']:], copy.deepcopy(c['P']), add=(vec, c['pos']), cap=c['pos'])
                    for l in ih.BAND:
                        for g in range(8):
                            d = kvi[('k', l)][:, g * 128:(g + 1) * 128] - c['kv_clean'][('k', l)][:, g * 128:(g + 1) * 128]
                            acc[l][g] += d.float().norm(dim=-1).mean().item() / 20
            res['rows'].append({'kind': kind, 'word': w, 'cat': words[w]['cat'], 'knorm': acc}); done.add((kind, w)); save()
            print(kind, w, round(time.time() - t0), flush=True)
    print('DONE keynorms', kind, round(time.time() - t0), flush=True)


def repro(instruct_dir, heads54_json):
    import injection_heads as ih
    R = json.load(open(heads54_json)); row = next(r for r in R['rows'] if r['kind'] == 'DISO' and r['word'] == 'despair')
    E = ih.env(instruct_dir); words = E['words']; i = list(words).index('despair')
    r = E['direction'](E['controls'](i, 'despair')['ISO'][0], row['s'], i, 'DISO')
    d = {k: r['eff'][k] - row['eff'][k] for k in r['eff']}
    print('max |diff| from session 54 over all rows:', round(max(abs(x) for x in d.values()), 4))
    print({k: round(v, 4) for k, v in d.items()})


# ---------------------------------------------------------------- summary
DATA = 'experiments/data'
EPS = 1e-9


def mean(xs): return sum(xs) / len(xs)


def boot_paired(keys, f, seed=5656, B=5000):
    """mean of f(k) over keys, with a 95% bootstrap over keys"""
    xs = [f(k) for k in keys]; return boot_mean(xs, seed, B)


def boot_diff(xa, xb, seed=5656, B=5000):
    rng = random.Random(seed); d = []
    for _ in range(B):
        d.append(mean([rng.choice(xa) for _ in xa]) - mean([rng.choice(xb) for _ in xb]))
    d.sort(); return mean(xa) - mean(xb), d[int(0.025 * B)], d[int(0.975 * B) - 1]


def lab(lo, hi, below, above, neither):
    return below if hi < -EPS else (above if lo > EPS else neither)


def fmt(t): return f'{t[0]:+.3f} [{t[1]:+.3f}, {t[2]:+.3f}]'


def summary(frame):
    P = json.load(open(f'{DATA}/injection-base-llama3.2-3b-{frame}.json'))
    rows = {(r['kind'], r['word']): r for r in P['rows']}
    W = sorted({w for k, w in rows if k == 'DISO'}, key=lambda w: [r['word'] for r in P['rows']].index(w))
    cat = {w: rows[('DISO', w)]['cat'] for w in W}
    F = [w for w in W if cat[w] in FEEL]; K = [w for w in W if cat[w] in KNOWN]
    print(f'=== base model, frame {frame}'); gate_verdict(f'{DATA}/injection-base-llama3.2-3b-{frame}.json')
    if frame == 'CHAT':
        Q = json.load(open(f'{DATA}/injection-quieter-llama3.2-3b-L7.json'))
        ref = {(r['kind'], r['word']): r for r in Q['rows'] if r['frame'] == 'injected' and r['kind'] in ('word', 'DISO')}
    else:   # the instruct model was not run in the text frame in session 56: V4 is then skipped
        f_ref = f'{DATA}/injection-base-llama3.2-3b-instruct-TEXT.json'
        ref = {(r['kind'], r['word']): r for r in json.load(open(f_ref))['rows']} if os.path.exists(f_ref) else {}
    have_words = all(('word', w) in rows for w in W)
    print('\n-- localization (margin in nats; accuracy)')
    for name, src in (('base', rows), ('instruct', ref)):
        for cls, ws in (('feeling', F), ('objects/ideas', K)):
            for kind in ('word', 'DISO'):
                if not all((kind, w) in src for w in ws): continue
                print(f'  {name:8s} {cls:13s} {kind:5s} margin {mean([src[(kind, w)]["margin"] for w in ws]):+.3f}  acc {mean([src[(kind, w)]["acc"] for w in ws]):.3f}'
                      f'  digit mass {mean([src[(kind, w)]["digit_mass"] for w in ws]):.3f}')
    if have_words:
        gap = lambda src: (lambda w: src[('word', w)]['margin'] - src[('DISO', w)]['margin'])
        v1 = boot_paired(F, gap(rows)); v2 = boot_paired(K, gap(rows))
        print(f'V1 FEELINGS gap {fmt(v1)} -> {lab(v1[1], v1[2], "FOUND LESS THAN NOISE", "FOUND MORE THAN NOISE", "LIKE NOISE")}')
        print(f'V2 OBJECTS AND IDEAS gap {fmt(v2)} -> {lab(v2[1], v2[2], "FOUND LESS THAN NOISE", "FOUND MORE THAN NOISE", "LIKE NOISE")}')
        v3 = boot_diff([gap(rows)(w) for w in F], [gap(rows)(w) for w in K])
        print(f'V3 SINGLED OUT (feeling gap - K gap) {fmt(v3)} -> {lab(v3[1], v3[2], "FEELINGS SINGLED OUT", "FEELINGS FAVOURED", "NOT SINGLED OUT")}')
        if not ref: print('V4 skipped: no instruct rows for this frame')
        v4 = boot_paired(F, lambda w: gap(rows)(w) - gap(ref)(w)) if ref else None
        if ref: print(f'V4 BEFORE/AFTER CHAT TRAINING (feeling gap, base - instruct) {fmt(v4)} -> {lab(v4[1], v4[2], "LARGER IN BASE", "SMALLER IN BASE", "NO DIFFERENCE")}')
        if ref: print(f'   instruct feeling gap {fmt(boot_paired(F, gap(ref)))}; K gap base - instruct {fmt(boot_paired(K, lambda w: gap(rows)(w) - gap(ref)(w)))}')
        for name, src in (('base', rows), ('instruct', ref))[:2 if ref else 1]:   # scale-free description (added after the check stage)
            print(f'   {name}: gap / controls\' margin, feeling {mean([gap(src)(w) for w in F]) / mean([src[("DISO", w)]["margin"] for w in F]):+.2f}, '
                  f'objects/ideas {mean([gap(src)(w) for w in K]) / mean([src[("DISO", w)]["margin"] for w in K]):+.2f}')
        for c in FEEL + KNOWN:
            ws = [w for w in W if cat[w] == c]
            print(f'   {c:9s} base gap {mean([gap(rows)(w) for w in ws]):+.3f}' + (f'  instruct gap {mean([gap(ref)(w) for w in ws]):+.3f}' if ref else ''))
    hp = f'{DATA}/injection-base-heads-llama3.2-3b-{frame}.json'
    if os.path.exists(hp): heads_summary(hp, F, K)
    floor_summary(frame, F, K, hp)


def heads_summary(hp, F, K):
    H = json.load(open(hp)); hr = {(r['kind'], r['word']): r for r in H['rows']}
    print('\n-- key swaps, base model (nats, row minus C)')
    g1 = [r['g1_dir'] for r in H['rows']]
    print(f'G1 instrument: per-direction mean |batch E - single| {mean(g1):.4f} (max {max(g1):.4f}) -> {"PASS" if mean(g1) <= 0.05 else "FAIL"}')
    names = ['E', 'KE', 'KB', 'K12', 'K13', 'K14', 'K15'] + ['G%d' % g for g in range(8)] + ['P05', 'X05', 'R', 'B1415', 'B1215']
    def val(r, n): return mean([r['eff']['R1'], r['eff']['R2'], r['eff']['R3']]) if n == 'R' else r['eff'][n]
    for kind, cls, ws in (('DISO', 'controls (all)', F + K), ('word', 'feeling words', F), ('word', 'objects/ideas', K), ('DISO', 'feeling controls', F)):
        if not all((kind, w) in hr for w in ws): continue
        print(f'  {cls:16s} ' + ' '.join(f'{n} {mean([val(hr[(kind, w)], n) for w in ws]):+.3f}' for n in names))
    C = F + K
    if all(('DISO', w) in hr for w in C):
        kb = boot_paired(C, lambda w: hr[('DISO', w)]['eff']['KB'])
        gs = {g: boot_paired(C, lambda w, g=g: hr[('DISO', w)]['eff']['G%d' % g]) for g in range(8)}
        if kb[1] <= EPS: v = 'NO KEY PUSH'
        elif gs[1][1] > EPS and gs[1][0] >= 0.5 * kb[0]: v = 'GROUP 1 FINDS NOISE'
        else:
            o = [g for g in range(8) if g != 1 and gs[g][1] > EPS and gs[g][0] >= 0.5 * kb[0]]
            v = f'ANOTHER GROUP ({o[0]})' if o else 'SPREAD'
        print(f'HN THE NOISE GROUP: KB {fmt(kb)}; ' + ', '.join(f'G{g} {gs[g][0]:+.3f}' for g in range(8)) + f'; G1 {fmt(gs[1])} -> {v}')
    if all(('word', w) in hr for w in F):
        kb = boot_paired(F, lambda w: hr[('word', w)]['eff']['KB'])
        h0 = lab(kb[1], kb[2], 'AWAY', 'TOWARD', 'NONE')
        print(f'H0 THE BAND\'S KEYS (feeling words) KB {fmt(kb)} -> {h0}')
        ha = boot_paired(F, lambda w: hr[('word', w)]['eff']['G0'] - hr[('DISO', w)]['eff']['G0'])
        print(f'HA GROUP 0 (feeling word - its control) {fmt(ha)} -> {lab(ha[1], ha[2], "LOOKS AWAY FROM FEELINGS", "LOOKS TOWARD FEELINGS", "NO DIFFERENCE")}')
        h1 = boot_paired(F, lambda w: hr[('word', w)]['eff']['P05'] - val(hr[('word', w)], 'R'))
        p05 = mean([hr[('word', w)]['eff']['P05'] for w in F])
        l1 = ('CARRIED BY GROUPS 0 AND 5' if p05 <= 0.5 * kb[0] else 'MORE THAN A RANDOM PAIR') if h1[2] < -EPS else \
             ('LESS THAN A RANDOM PAIR' if h1[1] > EPS else 'LIKE A RANDOM PAIR')
        print(f'H1 THE PAIR P05 - random pairs {fmt(h1)} (P05 {p05:+.3f}) -> {l1}{"" if h0 == "AWAY" else " (descriptive: H0 is not AWAY)"}')
        gm = min(range(8), key=lambda g: mean([hr[('word', w)]['eff']['G%d' % g] for w in F]))
        lm = min((12, 13, 14, 15), key=lambda l: mean([hr[('word', w)]['eff']['K%d' % l] for w in F]))
        print(f'   descriptive: most negative group G{gm} {fmt(boot_paired(F, lambda w: hr[("word", w)]["eff"]["G%d" % gm]))}; '
              f'most negative layer K{lm} {fmt(boot_paired(F, lambda w: hr[("word", w)]["eff"]["K%d" % lm]))}')
        print(f'   accuracy of row E: feeling {mean([hr[("word", w)]["acc_E"] for w in F]):.3f}, their controls {mean([hr[("DISO", w)]["acc_E"] for w in F]):.3f}')


def floor_summary(frame, F, K, hp):
    print('\n-- the floor: clean-to-clean key swaps (per trial, mean over donors; interval over trials)')
    H54 = json.load(open(f'{DATA}/injection-heads-llama3.2-3b-L7.json')); h54 = {(r['kind'], r['word']): r for r in H54['rows']}
    sets = [('instruct', f'{DATA}/injection-base-floor-llama3.2-3b-instruct-CHAT.json', h54)]
    if os.path.exists(hp):
        sets.append(('base', f'{DATA}/injection-base-floor-llama3.2-3b-{frame}.json', {(r['kind'], r['word']): r for r in json.load(open(hp))['rows']}))
    for name, fp, hr in sets:
        if not os.path.exists(fp): print(f'  {name}: no floor file'); continue
        Fl = json.load(open(fp)); T = [t for t in Fl['trials'] if t['donors']]
        nd = [len(t['donors']) for t in Fl['trials']]
        print(f'  {name}: {len(Fl["trials"])} trials, donors per trial {nd}; G-floor {"PASS" if sum(n >= 3 for n in nd) >= 15 else "FAIL (descriptive)"}')
        def mu(n): return boot_mean([mean([d['eff'][n] for d in t['donors']]) for t in T], 5656)
        def mabs(n): return mean([mean([abs(d['eff'][n]) for d in t['donors']]) for t in T])
        for n in FROWS[1:]:
            print(f'    {n:6s} swap {fmt(mu(n))}  mean |per-trial| {mabs(n):.3f}', end='')
            for kind, cls, ws in (('word', 'feeling', F), ('DISO', 'controls', F + K)):
                if all((kind, w) in hr for w in ws):
                    print(f'   {cls} {mean([hr[(kind, w)]["eff"][n] for w in ws]):+.3f} (|trial| {mean([mean([abs(x["eff"][n]) for x in hr[(kind, w)]["trials"]]) for w in ws]):.3f})', end='')
            print()
        def verdict(label, kind, ws, n, sign):
            if not all((kind, w) in hr for w in ws): return
            m = mean([hr[(kind, w)]['eff'][n] for w in ws]); f = mu(n)
            beyond = m < f[1] - EPS if sign < 0 else m > f[2] + EPS
            smaller = m > f[2] + EPS if sign < 0 else m < f[1] - EPS
            print(f'  {label}: {m:+.3f} against the swap {fmt(f)} -> {"BEYOND THE FLOOR" if beyond else ("SMALLER THAN A CLEAN SWAP" if smaller else "INSIDE THE FLOOR")}')
        tag = 'F1-F3' if name == 'instruct' else 'F4-F5'
        verdict(f'{tag} group 0, feeling words', 'word', F, 'G0', -1)
        verdict(f'{tag} group 1, controls', 'DISO', F + K, 'G1', +1)
        verdict(f'{tag} the pair P05, feeling words', 'word', F, 'P05', -1)
        kn = [d['knorm'] for t in T for d in t['donors']]
        print('    swap key change per group at 12-15 (mean over band): ' + ' '.join(f'G{g} {mean([mean([k[str(l)][g] if str(l) in k else k[l][g] for l in (12, 13, 14, 15)]) for k in kn]):.2f}' for g in range(8)))


if __name__ == '__main__':
    cmd = sys.argv[1]; a = sys.argv[2:]
    if cmd == 'gate': gate(a[0], a[1], a[2])
    elif cmd == 'words': gate(a[0], a[1], a[2], words_stage=True)
    elif cmd == 'gate-summary': print('GATE', 'PASS' if gate_verdict(a[0]) else 'FAIL')
    elif cmd == 'heads': heads(a[0], a[1], a[2], a[3], a[4])
    elif cmd == 'floor': floor(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else None)
    elif cmd == 'keynorms': keynorms(a[0], a[1], a[2], a[3], a[4])
    elif cmd == 'repro': repro(a[0], a[1])
    elif cmd == 'summary': summary(a[0])
    else: raise SystemExit(__doc__)
