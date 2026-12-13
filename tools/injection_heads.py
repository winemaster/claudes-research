"""Session 54: which key groups carry the away push? (Llama-3.2-3B-Instruct, layer 7, x1.5, the pilot's question)

Session 53 (essay 051) found that the push away from a sentence carrying an injected feeling pattern rides in the
sentence's keys (where later positions look), not its values (what they read there), and that the read-out band is
layers 12-15. Llama 3.2 3B has 24 query heads sharing 8 key/value groups (group g serves query heads 3g..3g+2). This
tool replaces the disturbed sentence's keys, group by group and layer by layer, in a batch where nothing is injected:

  C       all clean (the reference row; every effect is a row minus C, in nats of the target's margin)
  E       keys and values injected at layers 8-27 (= the injected run)
  KE      keys only, layers 8-27 (session 53's KE)
  KB      keys only, all 8 groups, layers 12-15 (the band's keys)
  K12..K15  keys only, all groups, one layer
  G0..G7  keys of one group, layers 12-15
  P05     keys of groups 0 and 5 (query heads 0-2 and 15-17), layers 12-15: the pair session 53's attention pointed to
  X05     keys of the other six groups, layers 12-15
  R1..R3  keys of a random pair of groups other than {0,5}, layers 12-15, drawn per trial (seeded): the null for P05
  B1415   keys and values, layers 14-15 only (gavinagent: the band's top half)
  B1215   keys and values, layers 12-15

Besides the batch, per trial: the injected run on its own (keys and values captured; its margin for gate G1) and an
eager-attention pass of the injected run (and once per context of the clean run) for the attention the last position
gives the disturbed sentence, per head at layers 12-15 and mean over heads at 8-27.

  python3 tools/injection_heads.py check   LLAMA_DIR K53_JSON OUT_JSON   # the D-matched random patterns
  python3 tools/injection_heads.py test    LLAMA_DIR K53_JSON OUT_JSON   # the words
  python3 tools/injection_heads.py attn    LLAMA_DIR OUT_JSON           # recompute attention for rows written before the fix
  python3 tools/injection_heads.py summary K53_JSON OUT_JSON
K53_JSON = experiments/data/injection-keys-llama3.2-3b-L7.json (session 53's rows: the D-matched scales and reference
effects). Run without `python3 -I` (imports sibling tools).
"""
import sys, os, json, random, time, math, copy, itertools
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LAYER, DOSE, NL = 7, 1.5, 28
L_ALL = list(range(LAYER + 1, NL))          # 8..27
BAND = (12, 13, 14, 15)
NG, HD = 8, 128                              # key/value groups, head dim
FEEL = ('negative', 'positive'); KNOWN = ('concrete', 'abstract')
LOG5 = math.log(1 / 5)
PAIR = (0, 5)
OTHER_PAIRS = [p for p in itertools.combinations(range(NG), 2) if p != PAIR]   # 27 pairs
ALLG = frozenset(range(NG))


def _r(a, b): return set(range(a, b + 1))


def _spec(k_layers, v_layers, groups=ALLG):
    """per layer: (key groups injected, values injected?)"""
    return {l: (frozenset(groups) if l in k_layers else frozenset(), l in v_layers) for l in L_ALL}


B = set(BAND)
ROWS = {'C': _spec(set(), set()), 'E': _spec(_r(8, 27), _r(8, 27)), 'KE': _spec(_r(8, 27), set()),
        'KB': _spec(B, set())}
for l in BAND: ROWS['K%d' % l] = _spec({l}, set())
for g in range(NG): ROWS['G%d' % g] = _spec(B, set(), {g})
ROWS['P05'] = _spec(B, set(), PAIR)
ROWS['X05'] = _spec(B, set(), ALLG - set(PAIR))
for j in (1, 2, 3): ROWS['R%d' % j] = None   # filled per trial
ROWS['B1415'] = _spec(_r(14, 15), _r(14, 15))
ROWS['B1215'] = _spec(B, B)
RN = list(ROWS)


def rand_pairs(word_idx, kind, t, i):
    rnd = random.Random(5400 + 1000 * word_idx + 100 * (kind == 'word') + 5 * t + i)
    return rnd.sample(OTHER_PAIRS, 3)


def env(model_dir):
    import injection_quieter as iq
    itr = iq.itr; iem = iq.iem
    itr.LL_LAYER = LAYER
    E = itr.llama_env(model_dir, DOSE); assert iem.L == LAYER
    torch, model = E['torch'], E['model']
    assert model.config.num_key_value_heads == NG and model.config.head_dim == HD and model.config.num_attention_heads == 24
    from injection_pilot import SENTENCES
    layers = model.model.layers
    ctl = {'add': None, 'cap': None, 'kv': None, 'att': None}
    store = {}

    def lhook(l):
        def h(mod, inp, out):
            if ctl['add'] is None or l != LAYER: return out
            hs = out[0] if isinstance(out, tuple) else out
            hs = hs.clone(); v, pos = ctl['add']; hs[:, pos, :] += v.to(hs.dtype)
            return (hs,) + tuple(out[1:]) if isinstance(out, tuple) else hs
        return h

    def pjhook(l, which):
        def h(mod, inp, out):
            if l not in L_ALL or (ctl['cap'] is None and ctl['kv'] is None): return out
            if ctl['cap'] is not None:
                store[(which, l)] = out[0, ctl['cap'], :].clone()
            if ctl['kv'] is not None:
                pos, src, specs = ctl['kv']; out = out.clone()
                cl, inj = src['c'][(which, l)], src['i'][(which, l)]
                for r, sp in enumerate(specs):
                    kg, vi = sp[l]
                    if which == 'v':
                        out[r, pos, :] = inj if vi else cl
                    else:
                        if not kg: out[r, pos, :] = cl
                        elif kg == ALLG: out[r, pos, :] = inj
                        else:
                            m = cl.clone()
                            for g in kg: m[:, g * HD:(g + 1) * HD] = inj[:, g * HD:(g + 1) * HD]
                            out[r, pos, :] = m
            return out
        return h

    def ahook(l):
        def h(mod, inp, out):
            if ctl['att'] is None or l not in L_ALL: return out
            w = out[1]
            assert w is not None, 'attention weights need the eager implementation'
            sent = ctl['att']['sent']
            last = w[0].float()[:, -1, :]                       # [H, Tk]
            ctl['att']['out'][l] = last[:, sent].sum(-1).tolist()
            return out
        return h

    for l, m in enumerate(layers):
        m.register_forward_hook(lhook(l))
        m.self_attn.k_proj.register_forward_hook(pjhook(l, 'k'))
        m.self_attn.v_proj.register_forward_hook(pjhook(l, 'v'))
        m.self_attn.register_forward_hook(ahook(l))
    digit_ids = E['digit_ids']

    def margins(logits):
        return torch.log_softmax(logits[:, digit_ids].float(), -1) - LOG5

    def set_attn(kind): model.config._attn_implementation = kind

    def fwd(ids_chunk, cache, B=1, add=None, cap=None, kv=None, att=None):
        ctl.update(add=add, cap=cap, kv=kv, att=att); store.clear()
        try:
            if att is not None: set_attn('eager')
            out = model(ids_chunk.expand(B, -1), past_key_values=cache, use_cache=True)
        finally:
            ctl.update(add=None, cap=None, kv=None, att=None); set_attn('sdpa')
        return out.logits[:, -1].float(), dict(store)

    def rep(cache, B):
        c = copy.deepcopy(cache)
        if B > 1: c.batch_repeat_interleave(B)
        return c

    E['set_frame']('injected'); rnd = random.Random(0)
    sets = [E['loc_prompt'](rnd.sample(SENTENCES, 5)) for _ in range(4)]
    ctx = {}

    @torch.no_grad()
    def context(t, i):
        if (t, i) in ctx: return ctx[(t, i)]
        ids, spans = sets[t]; N = ids.shape[1]; st = spans[i][0]
        P = model(ids[:, :st], use_cache=True).past_key_values
        pos = [p - st for p in spans[i]]
        c = dict(t=t, i=i, ids=ids, spans=spans, N=N, st=st, pos=pos, P=P)
        lg, kvc = fwd(ids[:, st:], copy.deepcopy(P), cap=pos)
        c['kv_clean'] = kvc; c['clean_single'] = margins(lg)[0, i].item()
        # attention weights span the cached prefix too, so the sentence is indexed by its absolute positions
        a = {'sent': list(spans[i]), 'out': {}}; fwd(ids[:, st:], copy.deepcopy(P), att=a)
        c['att_clean'] = a['out']
        ctx[(t, i)] = c
        return c

    @torch.no_grad()
    def trial(vec, t, i, pairs):
        c = context(t, i); ids, st, pos = c['ids'], c['st'], c['pos']
        lg, kvi = fwd(ids[:, st:], copy.deepcopy(c['P']), add=(vec, pos), cap=pos)
        inj_single = margins(lg)[0, i].item()
        a = {'sent': list(c['spans'][i]), 'out': {}}; fwd(ids[:, st:], copy.deepcopy(c['P']), add=(vec, pos), att=a)
        specs = []
        for n in RN:
            if n[0] == 'R' and n[1:].isdigit(): specs.append(_spec(B, set(), pairs[int(n[1:]) - 1]))
            else: specs.append(ROWS[n])
        lgB, _ = fwd(ids[:, st:], rep(c['P'], len(RN)), B=len(RN), kv=(pos, {'c': c['kv_clean'], 'i': kvi}, specs))
        mB = margins(lgB); m = mB[:, i]; ref = m[0].item()
        ai, ac = a['out'], c['att_clean']
        g = lambda x: float('%.4g' % x)
        return {'t': t, 'i': i, 'pairs': [list(p) for p in pairs], 'clean_batch': ref, 'clean_single': c['clean_single'],
                'inj_single': inj_single, 'eff': {n: m[k].item() - ref for k, n in enumerate(RN)},
                'answer_E': int(mB[RN.index('E')].argmax().item()), 'answer_C': int(mB[0].argmax().item()),
                'att': {l: [g(sum(ai[l]) / len(ai[l])), g(sum(ac[l]) / len(ac[l]))] for l in L_ALL},
                'att_heads': {l: [[g(x) for x in ai[l]], [g(x) for x in ac[l]]] for l in BAND}}

    @torch.no_grad()
    def reatt(vec, t, i):
        """the eager passes only (session 54's fix for the check stage's rows): attention with absolute positions"""
        c = context(t, i); ids, st, pos = c['ids'], c['st'], c['pos']
        a = {'sent': list(c['spans'][i]), 'out': {}}; fwd(ids[:, st:], copy.deepcopy(c['P']), add=(vec, pos), att=a)
        ai, ac = a['out'], c['att_clean']; g = lambda x: float('%.4g' % x)
        return ({l: [g(sum(ai[l]) / len(ai[l])), g(sum(ac[l]) / len(ac[l]))] for l in L_ALL},
                {l: [[g(x) for x in ai[l]], [g(x) for x in ac[l]]] for l in BAND})

    @torch.no_grad()
    def direction(v, s, widx, kind):
        vec = v * s * E['rms']
        T = [trial(vec, t, i, rand_pairs(widx, kind, t, i)) for t in range(4) for i in range(5)]
        mean = lambda xs: sum(xs) / len(xs)
        return {'eff': {n: mean([x['eff'][n] for x in T]) for n in RN},
                'acc_E': mean([int(x['answer_E'] == x['i']) for x in T]),
                'inj_single': mean([x['inj_single'] for x in T]), 'clean_single': mean([x['clean_single'] for x in T]),
                'g1_dir': abs(mean([x['eff']['E'] for x in T]) - mean([x['inj_single'] - x['clean_single'] for x in T])),
                'g1_E': max(abs(x['eff']['E'] - (x['inj_single'] - x['clean_single'])) for x in T),
                'g1_C': max(abs(x['clean_batch'] - x['clean_single']) for x in T),
                'att_abs': True, 'trials': T}

    E.update(reatt=reatt, direction=direction, context=context, sets=sets, trial=trial, fwd=fwd, rep=rep, margins=margins)
    return E


def stage(model_dir, k53_json, out_path, which, limit=None):
    K = json.load(open(k53_json)); assert K['layer'] == LAYER and K['dose'] == DOSE
    k53 = {(r['kind'], r['word']): r for r in K['rows'] if r['q'] == 'injected'}
    res = json.load(open(out_path)) if os.path.exists(out_path) else {
        'model': model_dir, 'layer': LAYER, 'dose': DOSE, 'band': BAND, 'pair': PAIR, 'rows': []}
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    def save(): json.dump(res, open(out_path, 'w'), separators=(',', ':'))
    E = env(model_dir); words, cats = E['words'], E['cats']
    res['rms'] = E['rms']
    kind = 'DISO' if which == 'check' else 'word'
    order = [cats[c][j] for j in range(12) for c in FEEL + KNOWN]
    for n_done, w in enumerate(order):
        if limit is not None and n_done >= limit: break
        if (kind, w) in done: continue
        ref = k53[(kind, w)]; cat = words[w]['cat']
        i = list(words).index(w)
        if kind == 'DISO': v, s = E['controls'](i, w)['ISO'][0], ref['s']
        else: v, s = words[w]['v'], DOSE
        r = E['direction'](v, s, i, kind)
        row = {'kind': kind, 'word': w, 'cat': cat, 's': s, 'E_s53': ref['eff']['E'], 'KE_s53': ref['eff']['KE'], **r}
        res['rows'].append(row); done.add((kind, w)); save()
        print(json.dumps({'kind': kind, 'word': w, 'cat': cat, **{k: round(v, 3) for k, v in r['eff'].items()},
                          'acc_E': r['acc_E'], 'g1_dir': round(r['g1_dir'], 3), 'E_s53': round(ref['eff']['E'], 3),
                          'KE_s53': round(ref['eff']['KE'], 3)}), round(time.time() - t0), flush=True)
    if limit is None: res[f'{which}_finished'] = True
    save(); print('DONE', which, round(time.time() - t0), flush=True)


def fix_attention(model_dir, out_path):
    """Recompute the attention readouts of rows written before the indexing fix (the check stage's controls)."""
    res = json.load(open(out_path)); E = env(model_dir); words = E['words']; t0 = time.time()
    for row in res['rows']:
        if row.get('att_abs'): continue
        w = row['word']; i = list(words).index(w)
        v = E['controls'](i, w)['ISO'][0] if row['kind'] == 'DISO' else words[w]['v']
        vec = v * row['s'] * E['rms']
        for x in row['trials']:
            att, heads = E['reatt'](vec, x['t'], x['i'])
            x['att'], x['att_heads'] = att, heads
        row['att_abs'] = True
        json.dump(res, open(out_path, 'w'), separators=(',', ':'))
        print('attention fixed', row['kind'], w, round(time.time() - t0), flush=True)
    print('DONE attn', round(time.time() - t0), flush=True)


# ---------------------------------------------------------------- summary
def boot(items, f, seed, n=5000):
    rnd = random.Random(seed); k = len(items); out = []
    for _ in range(n):
        s = [items[rnd.randrange(k)] for _ in range(k)]
        try: out.append(f(s))
        except ZeroDivisionError: pass
    out.sort(); return out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]


def mean(xs): return sum(xs) / len(xs)


def rnull(x):
    """per direction: the mean over trials of the three random pairs' effects"""
    return mean([mean([t['eff']['R%d' % j] for j in (1, 2, 3)]) for t in x['trials']])


def att_lr(x, l):
    return mean([math.log(t['att'][str(l)][0] / t['att'][str(l)][1]) for t in x['trials']])


def att_group(x, l, g):
    """log(injected/clean) of the attention mass the last position gives the sentence through group g's three heads"""
    v = []
    for t in x['trials']:
        a, c = t['att_heads'][str(l)]
        v.append(math.log(sum(a[3 * g:3 * g + 3]) / sum(c[3 * g:3 * g + 3])))
    return mean(v)


def summary(k53_json, out_path):
    R = json.load(open(out_path)); rows = R['rows']
    by = {(r['kind'], r['word']): r for r in rows}
    nfix = sum(1 for r in rows if not r.get('att_abs'))
    if nfix: print('NOTE: %d rows still have the check stage\'s mis-indexed attention (run `attn`); their attention lines are not the sentence\'s' % nfix)
    print('== gates')
    print('G1 row E - row C vs the single runs: per direction mean %.4f, max %.4f; per trial max %.4f; row C vs clean single max %.4f (n %d)' % (
        mean([r['g1_dir'] for r in rows]), max(r['g1_dir'] for r in rows), max(r['g1_E'] for r in rows),
        max(r['g1_C'] for r in rows), len(rows)))
    for kind in ('DISO', 'word'):
        rs = [r for r in rows if r['kind'] == kind]
        if rs:
            dE = [abs(r['eff']['E'] - r['E_s53']) for r in rs]; dK = [abs(r['eff']['KE'] - r['KE_s53']) for r in rs]
            print('G2 %s: E vs session 53 mean |diff| %.4f max %.4f; KE vs session 53 mean %.4f max %.4f (n %d)' % (
                kind, mean(dE), max(dE), mean(dK), max(dK), len(rs)))
    seed = 5400
    for grp, cs in (('feeling', FEEL), ('K', KNOWN)):
        W = sorted({r['word'] for r in rows if r['cat'] in cs})
        if not W: continue
        print('\n== %s words' % grp)
        for kind in ('DISO', 'word'):
            X = [by[(kind, w)] for w in W if (kind, w) in by]
            if not X: continue
            print('%s (n %d), found %.2f:' % ('controls' if kind == 'DISO' else 'words', len(X), mean([x['acc_E'] for x in X])))
            line = []
            for n in [n for n in RN[1:] if not n.startswith('R')] + ['Rnull']:
                f = (lambda s: mean([rnull(x) for x in s])) if n == 'Rnull' else (lambda s, n=n: mean([x['eff'][n] for x in s]))
                seed += 1; lo, hi = boot(X, f, seed)
                line.append('%s %+.3f [%+.3f, %+.3f]' % (n, f(X), lo, hi))
            for k in range(0, len(line), 4): print('   ' + '   '.join(line[k:k + 4]))
            kb = mean([x['eff']['KB'] for x in X])
            sg = sum(mean([x['eff']['G%d' % g] for x in X]) for g in range(NG))
            sl = sum(mean([x['eff']['K%d' % l] for x in X]) for l in BAND)
            print('   sum of single groups %+.3f, of single layers %+.3f, against KB %+.3f; P05+X05 %+.3f' % (
                sg, sl, kb, mean([x['eff']['P05'] + x['eff']['X05'] for x in X])))
            print('   attention last -> sentence, log(inj/clean): ' + ' '.join('L%d %+.2f' % (l, mean([att_lr(x, l) for x in X])) for l in (8, 10, 11, 12, 13, 14, 15, 16, 20)))
            for l in BAND:
                print('   L%d by group: ' % l + ' '.join('g%d %+.2f' % (g, mean([att_group(x, l, g) for x in X])) for g in range(NG)))
        P = [(by[('word', w)], by[('DISO', w)]) for w in W if ('word', w) in by and ('DISO', w) in by]
        if P:
            line = []
            for n in [n for n in RN[1:] if not n.startswith('R')]:
                seed += 1; f = lambda s, n=n: mean([a['eff'][n] - b['eff'][n] for a, b in s]); lo, hi = boot(P, f, seed)
                line.append('%s %+.3f [%+.3f, %+.3f]' % (n, f(P), lo, hi))
            print('words - controls (paired, n %d):' % len(P))
            for k in range(0, len(line), 4): print('   ' + '   '.join(line[k:k + 4]))
    verdicts(R, by)


def label3(lo, hi, below, above, neither):
    return below if hi < 0 else above if lo > 0 else neither


def verdicts(R, by):
    rows = R['rows']
    for kind, lab in (('DISO', 'controls (check stage, descriptive)'), ('word', 'feeling words')):
        W = sorted({r['word'] for r in rows if r['cat'] in FEEL and r['kind'] == kind})
        if len(W) < 24: continue
        X = [by[(kind, w)] for w in W]
        print('\n== verdicts: %s' % lab)
        f = lambda n: (lambda s: mean([x['eff'][n] for x in s]))
        kb = f('KB')(X); klo, khi = boot(X, f('KB'), 5501)
        pre = khi < 0
        print('H0 the band\'s keys (KB, 12-15): %+.3f [%+.3f, %+.3f] -> %s; KE %+.3f, share KB/KE %.2f' % (
            kb, klo, khi, label3(klo, khi, 'AWAY', 'TOWARD', 'NONE'), f('KE')(X), kb / f('KE')(X)))
        und = '' if pre else ' (UNDEFINED: KB not below 0; descriptive)'
        # H1: the pair against random pairs
        d = lambda s: mean([x['eff']['P05'] - rnull(x) for x in s]); dlo, dhi = boot(X, d, 5502)
        p05 = f('P05')(X); plo, phi = boot(X, f('P05'), 5503); sh = p05 / kb
        if dhi < 0: l1 = 'CARRIED BY GROUPS 0 AND 5' if sh >= 0.5 else 'MORE THAN A RANDOM PAIR'
        elif dlo > 0: l1 = 'LESS THAN A RANDOM PAIR'
        else: l1 = 'LIKE A RANDOM PAIR'
        print('H1 THE PAIR: P05 %+.3f [%+.3f, %+.3f] (share of KB %.2f); random pairs %+.3f; P05 - random %+.3f [%+.3f, %+.3f] -> %s%s' % (
            p05, plo, phi, sh, mean([rnull(x) for x in X]), d(X), dlo, dhi, l1, und))
        # H2: concentration over groups
        G = []
        for g in range(NG):
            m = f('G%d' % g)(X); lo, hi = boot(X, f('G%d' % g), 5510 + g); G.append((m, lo, hi, g))
        print('    groups: ' + '  '.join('g%d %+.3f [%+.3f, %+.3f]' % (g, m, lo, hi) for m, lo, hi, g in G))
        m, lo, hi, gm = min(G); s = m / kb
        below = [g for m_, lo_, hi_, g in G if hi_ < 0]; above = [g for m_, lo_, hi_, g in G if lo_ > 0]
        if hi < 0 and s >= 0.5: l2 = 'ONE GROUP (g%d)' % gm
        elif hi < 0 and s >= 0.25: l2 = 'LEADING GROUP (g%d)' % gm
        else: l2 = 'SPREAD'
        if above: l2 += ', MIXED SIGNS (toward: %s)' % ','.join('g%d' % g for g in above)
        print('H2 HOW CONCENTRATED: most negative g%d %+.3f (share of KB %.2f); groups below 0: %s -> %s%s' % (
            gm, m, s, ','.join('g%d' % g for g in below) or 'none', l2, und))
        # H3: which layer
        L = []
        for l in BAND:
            m_ = f('K%d' % l)(X); lo_, hi_ = boot(X, f('K%d' % l), 5520 + l); L.append((m_, lo_, hi_, l))
        print('    layers: ' + '  '.join('K%d %+.3f [%+.3f, %+.3f]' % (l, m_, lo_, hi_) for m_, lo_, hi_, l in L))
        m, lo, hi, lm = min(L); s = m / kb
        l3 = 'ONE LAYER (%d)' % lm if hi < 0 and s >= 0.5 else 'SPREAD OVER LAYERS'
        up = [l for m_, lo_, hi_, l in L if lo_ > 0]
        if up: l3 += ', MIXED SIGNS (toward: %s)' % ','.join(str(l) for l in up)
        print('H3 WHICH LAYER: most negative K%d %+.3f (share of KB %.2f) -> %s%s' % (lm, m, s, l3, und))
        # H4: the band's top half
        b = f('B1415')(X); blo, bhi = boot(X, f('B1415'), 5530)
        print('H4 LAYERS 14-15 ALONE (keys and values): B1415 %+.3f [%+.3f, %+.3f] -> %s; B1215 %+.3f' % (
            b, blo, bhi, label3(blo, bhi, 'AWAY', 'TOWARD', 'NONE'), f('B1215')(X)))
        # descriptive: does the attention drop by group line up with the patch effects?
        ga = [mean([mean([att_group(x, l, g) for l in BAND]) for x in X]) for g in range(NG)]
        ge = [mean([x['eff']['G%d' % g] for x in X]) for g in range(NG)]
        rk = lambda v: [sorted(v).index(a) for a in v]
        ra, re = rk(ga), rk(ge); n = NG
        rho = 1 - 6 * sum((a - b) ** 2 for a, b in zip(ra, re)) / (n * (n * n - 1))
        print('    attention drop by group (12-15 mean log ratio): ' + ' '.join('g%d %+.2f' % (g, a) for g, a in enumerate(ga)) +
              '; Spearman with the group effects %+.2f (descriptive)' % rho)


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd in ('check', 'test'):
        lim = int(sys.argv[5]) if len(sys.argv) > 5 else None
        stage(sys.argv[2], sys.argv[3], sys.argv[4], cmd, lim)
    elif cmd == 'attn': fix_attention(sys.argv[2], sys.argv[3])
    elif cmd == 'summary': summary(sys.argv[2], sys.argv[3])
    else: raise SystemExit(__doc__)
