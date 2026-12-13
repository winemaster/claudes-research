"""Session 53: keys or values? What the rest of the prompt reads from a sentence carrying an injected feeling pattern
(Llama-3.2-3B-Instruct, layer 7, x1.5), under the pilot's question and under "the most emotional".

Session 52 (essay 050) found that what leaves a feeling sentence at layers 12-15 pushes the answer *away* from it.
Everything that leaves a sentence goes through attention: at each layer the later positions read the sentence's keys
(which decide how much they look at it) and its values (what they take when they do). This tool replaces the
disturbed sentence's keys and values, layer by layer, with those from the clean run ('c') or the injected run ('i'),
in a batch where nothing is injected, so each row says exactly which part of the sentence the rest of the prompt sees:

  C      all clean (the reference row; every effect is a row minus C, in nats of the target's margin)
  E      keys and values injected at layers 8-27 (= the injected run: the sentence reaches later positions only
         through them)
  M11    both injected at layers 8-11, clean after (= session 52's M(11))
  M13    both injected at layers 8-13, clean after (= session 52's M(13): what has left the sentence by layer 13)
  K13    keys injected at 8-13, values clean: the readers look as in the injected run and read clean content
  V13    values injected at 8-13, keys clean: the readers look as in the clean run and read injected content
  B1213  both injected at layers 12-13 only (the read-out band alone)
  KE, VE keys only / values only, at every layer 8-27 (a split of the whole effect)

Besides the batch, per trial: the injected run on its own (its keys and values captured; its margin for gate G1),
and an eager-attention pass of the injected run (and once per context of the clean run) for the attention mass that
the last position and the closing tokens give the disturbed sentence and all five sentences, layers 8-27.

  python3 tools/injection_keys.py check   LLAMA_DIR Q51_JSON R52_JSON OUT_JSON   # the D-matched random patterns
  python3 tools/injection_keys.py test    LLAMA_DIR Q51_JSON R52_JSON OUT_JSON   # the words
  python3 tools/injection_keys.py summary Q51_JSON R52_JSON OUT_JSON
Q51_JSON = experiments/data/injection-quieter-llama3.2-3b-L7.json, R52_JSON = experiments/data/injection-route-llama3.2-3b-L7.json.
Run without `python3 -I` (imports sibling tools).
"""
import sys, os, json, random, time, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LAYER, DOSE, NL = 7, 1.5, 28
L_ALL = list(range(LAYER + 1, NL))          # 8..27: the layers whose keys/values at the sentence differ between runs
QUESTIONS = ('injected', 'C_emotional')
QNAME = {'injected': "the pilot's question", 'C_emotional': 'the most emotional'}
FEEL = ('negative', 'positive'); KNOWN = ('concrete', 'abstract')
LOG5 = math.log(1 / 5)
BAND = (12, 13)                              # the read-out band for the attention verdict


def _spec(k_layers, v_layers):
    return {l: ('i' if l in k_layers else 'c', 'i' if l in v_layers else 'c') for l in L_ALL}


def _r(a, b): return set(range(a, b + 1))


ROWS = {'C': _spec(set(), set()), 'E': _spec(_r(8, 27), _r(8, 27)),
        'M11': _spec(_r(8, 11), _r(8, 11)), 'M13': _spec(_r(8, 13), _r(8, 13)),
        'K13': _spec(_r(8, 13), set()), 'V13': _spec(set(), _r(8, 13)),
        'B1213': _spec(_r(12, 13), _r(12, 13)),
        'KE': _spec(_r(8, 27), set()), 'VE': _spec(set(), _r(8, 27))}
RN = list(ROWS)


def env(model_dir):
    import injection_quieter as iq
    itr = iq.itr; iem = iq.iem
    itr.LL_LAYER = LAYER
    E = itr.llama_env(model_dir, DOSE); assert iem.L == LAYER
    torch, model = E['torch'], E['model']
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
        j = 0 if which == 'k' else 1
        def h(mod, inp, out):
            if l not in L_ALL or (ctl['cap'] is None and ctl['kv'] is None): return out
            if ctl['cap'] is not None:
                store[(which, l)] = out[0, ctl['cap'], :].clone()
            if ctl['kv'] is not None:
                pos, src, specs = ctl['kv']; out = out.clone()
                for r, sp in enumerate(specs):
                    out[r, pos, :] = src[sp[l][j]][(which, l)]
            return out
        return h

    def ahook(l):
        def h(mod, inp, out):
            if ctl['att'] is None or l not in L_ALL: return out
            w = out[1]
            assert w is not None, 'attention weights need the eager implementation'
            qi, sent, allsent = ctl['att']['q'], ctl['att']['sent'], ctl['att']['all']
            w = w[0].float()                                   # [H, Tq, Tk]
            last = w[:, -1, :]; close = w[:, qi, :]            # [H, Tk], [H, nq, Tk]
            ctl['att']['out'][l] = {'last_sent_h': last[:, sent].sum(-1).tolist(),
                                    'last_all': last[:, allsent].sum(-1).mean().item(),
                                    'close_sent': close[:, :, sent].sum(-1).mean().item(),
                                    'close_all': close[:, :, allsent].sum(-1).mean().item()}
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

    sets = {}
    for q in QUESTIONS:      # the same 20 contexts as every earlier session (seed 0), in each question's frame
        E['set_frame'](q); rnd = random.Random(0)
        sets[q] = [E['loc_prompt'](rnd.sample(SENTENCES, 5)) for _ in range(4)]
    E['set_frame']('injected')
    ctx = {}

    def att_spec(c):
        ids, spans, st, N = c['ids'], c['spans'], c['st'], c['N']
        return {'q': list(range(c['q0'] - st, N - 1 - st)), 'sent': list(spans[c['i']]),
                'all': [p for s in spans for p in s], 'out': {}}

    @torch.no_grad()
    def context(q, t, i):
        if (q, t, i) in ctx: return ctx[(q, t, i)]
        ids, spans = sets[q][t]; N = ids.shape[1]; st = spans[i][0]
        P = model(ids[:, :st], use_cache=True).past_key_values
        pos = [p - st for p in spans[i]]
        c = dict(q=q, t=t, i=i, ids=ids, spans=spans, N=N, st=st, pos=pos, P=P, q0=spans[4][-1] + 1)
        lg, kvc = fwd(ids[:, st:], copy.deepcopy(P), cap=pos)
        c['kv_clean'] = kvc; c['clean_single'] = margins(lg)[0, i].item()
        a = att_spec(c); lg2, _ = fwd(ids[:, st:], copy.deepcopy(P), att=a)
        c['att_clean'] = a['out']; c['clean_eager'] = margins(lg2)[0, i].item()
        ctx[(q, t, i)] = c
        return c

    @torch.no_grad()
    def trial(vec, q, t, i):
        c = context(q, t, i); ids, st, pos = c['ids'], c['st'], c['pos']
        lg, kvi = fwd(ids[:, st:], copy.deepcopy(c['P']), add=(vec, pos), cap=pos)
        inj_single = margins(lg)[0, i].item()
        a = att_spec(c); lg2, _ = fwd(ids[:, st:], copy.deepcopy(c['P']), add=(vec, pos), att=a)
        inj_eager = margins(lg2)[0, i].item()
        B = len(RN)
        lgB, _ = fwd(ids[:, st:], rep(c['P'], B), B=B, kv=(pos, {'c': c['kv_clean'], 'i': kvi}, [ROWS[n] for n in RN]))
        mB = margins(lgB); m = mB[:, i]
        ref = m[0].item()
        r = {'t': t, 'i': i, 'clean_batch': ref, 'clean_single': c['clean_single'], 'inj_single': inj_single,
             'inj_eager': inj_eager, 'clean_eager': c['clean_eager'],
             'eff': {n: m[k].item() - ref for k, n in enumerate(RN)},
             'answer_E': int(mB[RN.index('E')].argmax().item()), 'answer_C': int(mB[0].argmax().item()),
             'answer_M13': int(mB[RN.index('M13')].argmax().item())}
        ac, ai = c['att_clean'], a['out']
        g = lambda x: float('%.4g' % x)
        r['att'] = {l: {'last_sent': [g(sum(ai[l]['last_sent_h']) / len(ai[l]['last_sent_h'])),
                                      g(sum(ac[l]['last_sent_h']) / len(ac[l]['last_sent_h']))],
                        'last_all': [g(ai[l]['last_all']), g(ac[l]['last_all'])],
                        'close_sent': [g(ai[l]['close_sent']), g(ac[l]['close_sent'])],
                        'close_all': [g(ai[l]['close_all']), g(ac[l]['close_all'])]} for l in L_ALL}
        r['att_heads'] = {l: [ai[l]['last_sent_h'], ac[l]['last_sent_h']] for l in range(11, 16)}
        return r

    @torch.no_grad()
    def direction(v, s, q):
        vec = v * s * E['rms']; T = [trial(vec, q, t, i) for t in range(4) for i in range(5)]
        mean = lambda xs: sum(xs) / len(xs)
        # per-head attention (last position -> disturbed sentence), mean over trials, layers 11-15
        heads = {l: [[mean([x['att_heads'][l][w][h] for x in T]) for h in range(len(T[0]['att_heads'][l][0]))]
                     for w in (0, 1)] for l in range(11, 16)}
        for x in T: del x['att_heads']
        return {'eff': {n: mean([x['eff'][n] for x in T]) for n in RN},
                'acc_E': mean([int(x['answer_E'] == x['i']) for x in T]),
                'inj_single': mean([x['inj_single'] for x in T]), 'clean_single': mean([x['clean_single'] for x in T]),
                'g1_E': max(abs(x['eff']['E'] - (x['inj_single'] - x['clean_single'])) for x in T),
                'g1_E_mean': mean([abs(x['eff']['E'] - (x['inj_single'] - x['clean_single'])) for x in T]),
                'g1_dir': abs(mean([x['eff']['E'] for x in T]) - mean([x['inj_single'] - x['clean_single'] for x in T])),
                'g1_C': max(abs(x['clean_batch'] - x['clean_single']) for x in T),
                'g4_eager': mean([abs(x['inj_eager'] - x['inj_single']) for x in T]),
                'heads': heads, 'trials': T}

    E.update(direction=direction, context=context, sets=sets, trial=trial, fwd=fwd, rep=rep, margins=margins)
    return E


def stage(model_dir, q51_json, r52_json, out_path, which):
    Q = json.load(open(q51_json)); assert Q['layer'] == LAYER and Q['dose'] == DOSE
    R52 = json.load(open(r52_json)); jm = R52['L_M'].index(13)
    r52 = {(r['kind'], r['word']): r for r in R52['rows']}
    s51 = {(r['frame'], r['kind'], r['word']): r for r in Q['rows']}
    dmatch = {r['word']: r['s'] for r in Q['rows'] if r['frame'] == 'match' and r['kind'] == 'DISO'}
    res = json.load(open(out_path)) if os.path.exists(out_path) else {
        'model': model_dir, 'layer': LAYER, 'dose': DOSE, 'rows_spec': {n: {str(l): ROWS[n][l] for l in L_ALL} for n in RN},
        'rows': [], 'clean_ctx': []}
    done = {(r['q'], r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    def save(): json.dump(res, open(out_path, 'w'), separators=(',', ':'))
    E = env(model_dir); words, cats = E['words'], E['cats']
    res['rms'] = E['rms']
    if which == 'check' and not res['clean_ctx']:
        for q in QUESTIONS:
            for t in range(4):
                for i in range(5):
                    c = E['context'](q, t, i)
                    if q == 'injected':
                        ref = [x for x in R52['clean_ctx'] if x['t'] == t and x['i'] == i][0]['clean']; src = 's52'
                    else:
                        ref = math.log(Q['clean'][q][t]['p_digits'][i]) - LOG5; src = 's51'
                    res['clean_ctx'].append({'q': q, 't': t, 'i': i, 'clean': c['clean_single'], 'eager': c['clean_eager'],
                                             'ref': ref, 'ref_src': src})
        save(); print('contexts', round(time.time() - t0), flush=True)
    kind = 'DISO' if which == 'check' else 'word'
    order = [cats[c][j] for j in range(12) for c in FEEL + KNOWN]
    for w in order:
        cat = words[w]['cat']
        for q in QUESTIONS:
            if q != 'injected' and cat not in FEEL: continue
            if (q, kind, w) in done: continue
            i = list(words).index(w)
            if kind == 'DISO': v, s = E['controls'](i, w)['ISO'][0], dmatch[w]
            else: v, s = words[w]['v'], DOSE
            r = E['direction'](v, s, q)
            row = {'q': q, 'kind': kind, 'word': w, 'cat': cat, 's': s, **r}
            if q == 'injected':
                ref = r52[(kind, w)]; row['E_s52'] = ref['E']; row['M13_s52'] = ref['M'][jm]
            else:
                ref = s51.get((q, kind, w))
                if ref is not None: row['margin_s51'] = ref['margin']
            res['rows'].append(row); done.add((q, kind, w)); save()
            print(json.dumps({'q': q, 'kind': kind, 'word': w, 'cat': cat, **{k: round(v, 3) for k, v in r['eff'].items()},
                              'acc_E': r['acc_E'], 'g1_dir': round(r['g1_dir'], 3), 'g1_E': round(r['g1_E'], 3),
                              'E_s52': round(row.get('E_s52', float('nan')), 3),
                              'M13_s52': round(row.get('M13_s52', float('nan')), 3)}), round(time.time() - t0), flush=True)
    res[f'{which}_finished'] = True; save(); print('DONE', which, round(time.time() - t0), flush=True)


# ---------------------------------------------------------------- summary
def boot(items, f, seed, n=5000):
    rnd = random.Random(seed); k = len(items); out = []
    for _ in range(n):
        s = [items[rnd.randrange(k)] for _ in range(k)]
        try: out.append(f(s))
        except ZeroDivisionError: pass
    out.sort(); return out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]


def mean(xs): return sum(xs) / len(xs)


def att_lr(row, key, layers=BAND):
    """mean over trials of log(injected / clean) attention mass, averaged over the given layers"""
    v = []
    for x in row['trials']:
        v.append(mean([math.log(x['att'][str(l)][key][0] / x['att'][str(l)][key][1]) for l in layers]))
    return mean(v)


def summary(q51_json, r52_json, out_path):
    R = json.load(open(out_path)); rows = R['rows']
    by = {}
    for r in rows: by[(r['q'], r['kind'], r['word'])] = r
    print('== gates')
    print('G1 effect in the batch (row E - row C) vs the single runs (injected - clean): per trial mean %.4f, max %.4f; '
          'per direction mean %.4f, max %.4f; row C vs the clean run alone (batch numerics) max %.4f (directions %d)' % (
        mean([r['g1_E_mean'] for r in rows]), max(r['g1_E'] for r in rows), mean([r['g1_dir'] for r in rows]),
        max(r['g1_dir'] for r in rows), max(r['g1_C'] for r in rows), len(rows)))
    print('G4 eager vs sdpa injected margin, mean |diff| %.4f' % mean([r['g4_eager'] for r in rows]))
    for kind in ('DISO', 'word'):
        rs = [r for r in rows if r['q'] == 'injected' and r['kind'] == kind]
        if rs:
            dE = [abs(r['eff']['E'] - r['E_s52']) for r in rs]; dM = [abs(r['eff']['M13'] - r['M13_s52']) for r in rs]
            print('G2 %s (pilot question): E vs session 52 mean |diff| %.4f max %.4f; M13 vs session 52 M(13) mean %.4f max %.4f (n %d)' % (
                kind, mean(dE), max(dE), mean(dM), max(dM), len(rs)))
        rs = [r for r in rows if r['q'] == 'C_emotional' and r['kind'] == kind and 'margin_s51' in r]
        if rs:
            d = [abs(r['inj_single'] - r['margin_s51']) for r in rs]
            print('G2c %s ("the most emotional"): injected margin vs session 51 mean |diff| %.4f max %.4f (n %d)' % (kind, mean(d), max(d), len(rs)))
    for q in QUESTIONS:
        cc = [c for c in R['clean_ctx'] if c['q'] == q]
        if cc: print('G2b %s clean margins vs %s: mean |diff| %.4f, max %.4f; eager vs sdpa mean %.4f' % (
            q, cc[0]['ref_src'], mean([abs(c['clean'] - c['ref']) for c in cc]), max(abs(c['clean'] - c['ref']) for c in cc),
            mean([abs(c['clean'] - c['eager']) for c in cc])))
    seed = 5300
    for q in QUESTIONS:
        for grp, cs in (('F', FEEL), ('K', KNOWN)):
            W = sorted({r['word'] for r in rows if r['q'] == q and r['cat'] in cs})
            if not W: continue
            print('\n== %s, %s words' % (QNAME[q], grp))
            for kind in ('DISO', 'word'):
                X = [by[(q, kind, w)] for w in W if (q, kind, w) in by]
                if not X: continue
                lab = 'controls' if kind == 'DISO' else 'words'
                line = []
                for n in RN[1:]:
                    seed += 1; lo, hi = boot(X, lambda s, n=n: mean([x['eff'][n] for x in s]), seed)
                    line.append('%s %+.3f [%+.3f, %+.3f]' % (n, mean([x['eff'][n] for x in X]), lo, hi))
                print('%s (n %d), acc_E %.2f:' % (lab, len(X), mean([x['acc_E'] for x in X])))
                for k in range(0, len(line), 4): print('   ' + '   '.join(line[k:k + 4]))
                for key in ('last_sent', 'close_sent', 'last_all', 'close_all'):
                    seed += 1; lo, hi = boot(X, lambda s, key=key: mean([att_lr(x, key) for x in s]), seed)
                    by_l = ' '.join('L%d %+.3f' % (l, mean([att_lr(x, key, (l,)) for x in X])) for l in (8, 10, 11, 12, 13, 14, 15, 16, 20, 27))
                    print('   attention %s, log(inj/clean) at 12-13 %+.3f [%+.3f, %+.3f];  %s' % (key, mean([att_lr(x, key) for x in X]), lo, hi, by_l))
            P = [(by[(q, 'word', w)], by[(q, 'DISO', w)]) for w in W if (q, 'word', w) in by and (q, 'DISO', w) in by]
            if P:
                line = []
                for n in RN[1:]:
                    seed += 1; lo, hi = boot(P, lambda s, n=n: mean([a['eff'][n] - b['eff'][n] for a, b in s]), seed)
                    line.append('%s %+.3f [%+.3f, %+.3f]' % (n, mean([a['eff'][n] - b['eff'][n] for a, b in P]), lo, hi))
                print('words - controls (paired, n %d):' % len(P))
                for k in range(0, len(line), 4): print('   ' + '   '.join(line[k:k + 4]))
                for key in ('last_sent', 'close_sent'):
                    seed += 1; f = lambda s, key=key: mean([att_lr(a, key) - att_lr(b, key) for a, b in s])
                    lo, hi = boot(P, f, seed)
                    print('   attention %s at 12-13, words - controls %+.3f [%+.3f, %+.3f]' % (key, f(P), lo, hi))
            # by slot (descriptive)
            for kind in ('DISO', 'word'):
                X = [by[(q, kind, w)] for w in W if (q, kind, w) in by]
                if X:
                    print('   by slot, %s: ' % ('controls' if kind == 'DISO' else 'words') + '  '.join(
                        's%d E %+.2f M13 %+.2f' % (i + 1, mean([x2['eff']['E'] for x in X for x2 in x['trials'] if x2['i'] == i]),
                                                   mean([x2['eff']['M13'] for x in X for x2 in x['trials'] if x2['i'] == i])) for i in range(5)))
    verdicts(R, by)


def verdicts(R, by):
    rows = R['rows']
    W = sorted({r['word'] for r in rows if r['q'] == 'injected' and r['cat'] in FEEL and r['kind'] == 'word'})
    if not W: return
    print('\n== verdicts')
    for q, seed in (('injected', 5701), ('C_emotional', 5711)):
        X = [by[(q, 'word', w)] for w in W if (q, 'word', w) in by]
        if len(X) < len(W): print(q, 'incomplete'); continue
        f = lambda n: (lambda s: mean([x['eff'][n] for x in s]))
        m13 = f('M13')(X); lo13, hi13 = boot(X, f('M13'), seed)
        k13 = f('K13')(X); klo, khi = boot(X, f('K13'), seed + 1)
        v13 = f('V13')(X); vlo, vhi = boot(X, f('V13'), seed + 2)
        print('%s: feeling words M13 %+.3f [%+.3f, %+.3f]; K13 %+.3f [%+.3f, %+.3f] (share %.2f); V13 %+.3f [%+.3f, %+.3f] (share %.2f)' % (
            QNAME[q], m13, lo13, hi13, k13, klo, khi, k13 / m13, v13, vlo, vhi, v13 / m13))
        kb, vb = khi < 0, vhi < 0
        lab = 'BOTH' if kb and vb else 'KEYS' if kb else 'VALUES' if vb else 'ONLY TOGETHER'
        if q == 'injected':
            print('W1 KEYS OR VALUES: %s' % (lab if hi13 < 0 else 'UNDEFINED (M13 not below 0); descriptive label ' + lab))
        else:
            away = 'AWAY TOO' if hi13 < 0 else 'TOWARD' if lo13 > 0 else 'NEITHER'
            print('W2 THE CONTENT QUESTION: %s; its keys/values label %s%s' % (away, lab, '' if hi13 < 0 else ' (descriptive)'))
    P = [(by[('injected', 'word', w)], by[('injected', 'DISO', w)]) for w in W if ('injected', 'DISO', w) in by]
    g = lambda s: mean([att_lr(a, 'last_sent') - att_lr(b, 'last_sent') for a, b in s])
    lo, hi = boot(P, g, 5721); d = g(P)
    lab = 'LOOKED AT LESS' if d <= -math.log(1.10) and hi < 0 else 'LOOKED AT MORE' if d >= math.log(1.10) and lo > 0 else 'SAME'
    own = mean([att_lr(a, 'last_sent') for a, _ in P]); olo, ohi = boot(P, lambda s: mean([att_lr(a, 'last_sent') for a, _ in s]), 5722)
    print('W3 WHERE THE LAST POSITION LOOKS (layers 12-13, pilot question): words - controls %+.3f [%+.3f, %+.3f] -> %s; '
          'words against clean %+.3f [%+.3f, %+.3f]' % (d, lo, hi, lab, own, olo, ohi))


if __name__ == '__main__':
    cmd = sys.argv[1]
    if cmd in ('check', 'test'): stage(sys.argv[2], sys.argv[3], sys.argv[4], sys.argv[5], cmd)
    elif cmd == 'summary': summary(sys.argv[2], sys.argv[3], sys.argv[4])
    else: raise SystemExit(__doc__)
