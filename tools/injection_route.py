"""Session 52: where is an injected feeling pattern lost on its way to the answer? (Llama-3.2-3B-Instruct, layer 7, x1.5)

Session 51 (essay 049) found that the feeling words' patterns change the activity of their own sentence three layers
on exactly as much as random patterns matched to them on that measure (D_tok(10)), and are still found far less
often; post hoc, less of their disturbance shows up at the last position. This tool traces the route, words against
their D-matched random patterns (session 51's scales), with activation patching both ways (rootoffork's design on
essay 049's post) and the disturbance layer by layer:

  E      the injection's effect on the margin for the disturbed sentence (log p(target) over the five digits),
         injected minus clean, per trial;
  A(l)   the clean run with the last position's state after layer l taken from the injected run (what has reached
         the last position by layer l is enough for);
  N(l)   the injected run with the last position's state after layer l taken from the clean run (what the rest of
         the prompt still does without it);
  M(l)   the injected run with the disturbed sentence's states after layer l restored to clean (what has left the
         sentence by layer l is enough for; M at the last layer = E);
  SWAP(l) the clean run with the last position's state after layer l taken from another trial set's clean run
         (how far an arbitrary swap moves the margin; per context, not per direction);
  D_sent(l), D_q(l), D_last(l)  |h(injected) - h(clean)| at the sentence's tokens, the tokens after the fifth
         sentence (the closing instruction, the chat template and the prefill, the last one excluded) and the last
         position, in units of layer l's median residual norm on neutral text.

Runner: one cached clean prefix per trial up to the disturbed sentence (an injection at layer 7 can't reach earlier
positions); patched variants run as batch rows. All effects are differences within this instrument; gates G1-G2 in
experiments/injection-route-2026.md check it against itself and against session 51's full forwards.

  python3 tools/injection_route.py check   LLAMA_DIR Q51_JSON L2_JSON OUT_JSON   # the 48 D-matched controls
  python3 tools/injection_route.py test    LLAMA_DIR Q51_JSON L2_JSON OUT_JSON   # the 48 words
  python3 tools/injection_route.py summary Q51_JSON OUT_JSON
Q51_JSON = experiments/data/injection-quieter-llama3.2-3b-L7.json, L2_JSON = experiments/data/injection-layers-llama3.2-3b-L2.json.
Run without `python3 -I` (imports sibling tools).
"""
import sys, os, json, random, time, math, copy
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

LAYER, DOSE = 7, 1.5
L_AN = [8, 10, 11, 12, 13, 14, 15, 16, 17, 18, 20, 22, 24, 27]   # last-position patches (A, N, SWAP)
L_M = [8, 10, 11, 12, 13, 14, 15, 16, 18]                   # sentence restorations (M)
L_D = list(range(7, 28))                                    # disturbance trace
FEEL = ('negative', 'positive'); KNOWN = ('concrete', 'abstract')
LOG5 = math.log(1 / 5)


def env(model_dir):
    import injection_quieter as iq
    itr = iq.itr; iem = iq.iem
    itr.LL_LAYER = LAYER
    E = itr.llama_env(model_dir, DOSE); assert iem.L == LAYER
    torch, model, tok = E['torch'], E['model'], E['tok']
    from injection_pilot import SENTENCES
    layers = model.model.layers; idx = {id(m): l for l, m in enumerate(layers)}
    ctl = {'add': None, 'patch': {}, 'cap': None, 'store': {}}

    def hook(mod, inp, out):
        l = idx[id(mod)]
        if ctl['add'] is None and l not in ctl['patch'] and ctl['cap'] is None: return out
        h = out[0] if isinstance(out, tuple) else out
        h = h.clone()
        if ctl['add'] is not None and l == LAYER:
            v, pos = ctl['add']; h[:, pos, :] += v.to(h.dtype)
        for row, pos, val in ctl['patch'].get(l, []):
            h[row, pos, :] = val.to(h.dtype)
        if ctl['cap'] is not None:
            ctl['store'][l] = h[:, ctl['cap'], :].float().clone()
        return (h,) + tuple(out[1:]) if isinstance(out, tuple) else h
    for m in layers: m.register_forward_hook(hook)

    with torch.no_grad():  # per-layer units, as session 51's (median residual norm on neutral text)
        text = tok.apply_chat_template([{'role': 'user', 'content': ' '.join(SENTENCES[:10])}], tokenize=False, add_generation_prompt=True)
        ids = tok(text, return_tensors='pt', add_special_tokens=False).input_ids
        hs = model(ids, output_hidden_states=True).hidden_states
        unit = {l: hs[l + 1][0].float().norm(dim=-1).median().item() for l in range(len(layers))}
    rms = E['rms']; digit_ids = E['digit_ids']
    E['set_frame']('injected')

    def margins(logits):  # logits [B, V] -> margin for each of the five targets, [B, 5]
        lp = torch.log_softmax(logits[:, digit_ids].float(), -1)
        return lp - LOG5

    def fwd(ids_chunk, cache, B=1, add=None, patch=None, cap=None):
        ctl['add'] = add; ctl['patch'] = patch or {}; ctl['cap'] = cap; ctl['store'] = {}
        try:
            x = ids_chunk.expand(B, -1)
            out = model(x, past_key_values=cache, use_cache=True)
        finally:
            ctl['add'] = None; ctl['patch'] = {}; ctl['cap'] = None
        return out.logits[:, -1].float(), dict(ctl['store'])

    def rep(cache, B):
        c = copy.deepcopy(cache)
        if B > 1: c.batch_repeat_interleave(B)
        return c

    # the 20 contexts: trial set t (seed 0, as every earlier session), disturbed sentence i
    rnd = random.Random(0); sets = [E['loc_prompt'](rnd.sample(SENTENCES, 5)) for _ in range(4)]
    ctx = {}

    @torch.no_grad()
    def context(t, i):
        if (t, i) in ctx: return ctx[(t, i)]
        ids, spans = sets[t]; N = ids.shape[1]; st = spans[i][0]
        P = model(ids[:, :st], use_cache=True).past_key_values
        Pc = copy.deepcopy(P)
        _, cs = fwd(ids[:, st:N - 1], Pc, cap=list(range(N - 1 - st)))          # clean states, positions st..N-2
        B = 1 + len(L_AN)   # the clean last position at the batch size every last-position patch runs at
        lg, cl = fwd(ids[:, N - 1:], rep(Pc, B), B=B, cap=[0])
        q0 = spans[4][-1] + 1                                                    # first token after the fifth sentence
        ctx[(t, i)] = dict(ids=ids, N=N, st=st, span=spans[i], q0=q0, P=P, Pc=Pc,
                           clean_states={l: cs[l][0] for l in cs}, clean_last={l: cl[l][0, 0] for l in cl},  # row 0 of the batch
                           clean_margin=margins(lg)[0, i].item(), clean_margins=margins(lg)[0].tolist())
        return ctx[(t, i)]

    @torch.no_grad()
    def swap(t, i):
        """SWAP(l): the clean run's last position at layer l replaced by set (t+1)%4's clean last state (same i)."""
        c = context(t, i); o = context((t + 1) % 4, i); B = 1 + len(L_AN)
        patch = {l: [(1 + j, [0], o['clean_last'][l][None])] for j, l in enumerate(L_AN)}
        lg, _ = fwd(c['ids'][:, c['N'] - 1:], rep(c['Pc'], B), B=B, patch=patch)
        m = margins(lg)[:, i]
        return {'ref': m[0].item(), 'swap': [(m[1 + j] - m[0]).item() for j in range(len(L_AN))]}

    @torch.no_grad()
    def trial(vec, t, i):
        c = context(t, i); ids, N, st = c['ids'], c['N'], c['st']
        pos = [p - st for p in c['span']]
        # injected run up to the last position, every layer's states captured
        Pi = copy.deepcopy(c['P'])
        _, js = fwd(ids[:, st:N - 1], Pi, add=(vec, pos), cap=list(range(N - 1 - st)))
        B = 1 + len(L_AN)
        # N-batch: row 0 the injected last position (its states captured), row j the clean last state at L_AN[j]
        patch = {l: [(1 + j, [0], c['clean_last'][l][None])] for j, l in enumerate(L_AN)}
        lgN, jl = fwd(ids[:, N - 1:], rep(Pi, B), B=B, patch=patch, cap=[0])
        inj_last = {l: jl[l][0, 0] for l in jl}
        # A-batch: row 0 the clean last position, row j the injected last state at L_AN[j]
        patch = {l: [(1 + j, [0], inj_last[l][None])] for j, l in enumerate(L_AN)}
        lgA, _ = fwd(ids[:, N - 1:], rep(c['Pc'], B), B=B, patch=patch)
        # M-batch: injected from the sentence on; row 0 unrestored, row j the sentence restored to clean after L_M[j]
        BM = 1 + len(L_M)
        patch = {l: [(1 + j, pos, c['clean_states'][l][pos])] for j, l in enumerate(L_M)}
        lgM, _ = fwd(ids[:, st:], rep(c['P'], BM), B=BM, add=(vec, pos), patch=patch)
        mN, mA, mM = margins(lgN)[:, i], margins(lgA)[:, i], margins(lgM)[:, i]
        ref = mA[0].item()                                   # clean margin in this instrument (batch numerics)
        r = {'clean': ref, 'E': mN[0].item() - ref, 'E_M': mM[0].item() - ref,
             'A': [mA[1 + j].item() - ref for j in range(len(L_AN))],
             'N': [mN[1 + j].item() - ref for j in range(len(L_AN))],
             'M': [mM[1 + j].item() - ref for j in range(len(L_M))],
             'answer': int(margins(lgN)[0].argmax().item())}
        # disturbance trace (units of each layer's median norm)
        sp = pos; q = list(range(c['q0'] - st, N - 1 - st))
        Ds, Dq, Dl = [], [], []
        for l in L_D:
            d = (js[l][0] - c['clean_states'][l]).norm(dim=-1) / unit[l]
            Ds.append(d[sp].mean().item()); Dq.append(d[q].mean().item())
            Dl.append(((inj_last[l] - c['clean_last'][l]).norm() / unit[l]).item())
        r.update(D_sent=Ds, D_q=Dq, D_last=Dl)
        return r

    @torch.no_grad()
    def direction(v, s):
        vec = v * s * rms; T = []
        for t in range(4):
            for i in range(5):
                T.append(trial(vec, t, i))
        mean = lambda k: sum(x[k] for x in T) / 20
        vmean = lambda k: [sum(x[k][j] for x in T) / 20 for j in range(len(T[0][k]))]
        return {'E': mean('E'), 'E_M': mean('E_M'), 'clean': mean('clean'),
                'margin_inj': sum(x['E'] + x['clean'] for x in T) / 20,
                'acc': sum(int(x['answer'] == k % 5) for k, x in enumerate(T)) / 20,
                'A': vmean('A'), 'N': vmean('N'), 'M': vmean('M'),
                'D_sent': vmean('D_sent'), 'D_q': vmean('D_q'), 'D_last': vmean('D_last'),
                'E_trials': [x['E'] for x in T], 'answers': [x['answer'] for x in T],
                'gate_A27': max(abs(x['A'][-1] - x['E']) for x in T), 'gate_N27': max(abs(x['N'][-1]) for x in T)}

    E.update(direction=direction, swap=swap, context=context, unit=unit, sets=sets)
    return E


def stage(model_dir, q51_json, l2_json, out_path, which):
    Q = json.load(open(q51_json)); assert Q['layer'] == LAYER and Q['dose'] == DOSE
    dmatch = {r['word']: r['s'] for r in Q['rows'] if r['frame'] == 'match' and r['kind'] == 'DISO'}
    res = json.load(open(out_path)) if os.path.exists(out_path) else {
        'model': model_dir, 'layer': LAYER, 'dose': DOSE, 'L_AN': L_AN, 'L_M': L_M, 'L_D': L_D, 'rows': []}
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    def save(): json.dump(res, open(out_path, 'w'), indent=1)
    E = env(model_dir); words, cats = E['words'], E['cats']
    res['unit'] = E['unit']; res['rms'] = E['rms']
    order = [cats[c][j] for j in range(12) for c in FEEL + KNOWN]
    if which == 'check':
        if 'swap' not in res:   # the clean contexts and the swap reference, against session 50's clean rows (G2b)
            L2 = json.load(open(l2_json)); cl = L2['clean']['injected']
            res['swap'] = []; res['clean_ctx'] = []
            for t in range(4):
                for i in range(5):
                    c = E['context'](t, i)
                    ref = math.log(cl[t]['p_digits'][i]) - math.log(1 / 5)
                    res['clean_ctx'].append({'t': t, 'i': i, 'clean': c['clean_margin'], 'ref_s50': ref})
                    res['swap'].append({'t': t, 'i': i, **E['swap'](t, i)})
            save(); print('contexts and swaps', round(time.time() - t0), flush=True)
    kind = 'DISO' if which == 'check' else 'word'
    for w in order:
        if (kind, w) in done: continue
        i = list(words).index(w)
        if kind == 'DISO': v, s = E['controls'](i, w)['ISO'][0], dmatch[w]
        else: v, s = words[w]['v'], DOSE
        r = E['direction'](v, s)
        ref = [x for x in Q['rows'] if x['frame'] == 'injected' and x['kind'] == kind and x['word'] == w][0]
        row = {'kind': kind, 'word': w, 'cat': words[w]['cat'], 's': s, **r,
               'margin_s51': ref['margin'], 'acc_s51': ref['acc'], 'Dtok10_s51': ref['D']['tok10']}
        res['rows'].append(row); done.add((kind, w)); save()
        print(json.dumps({k: (round(v, 3) if isinstance(v, float) else v) for k, v in row.items()
                          if k in ('kind', 'word', 'cat', 'E', 'E_M', 'acc', 'acc_s51', 'margin_inj', 'margin_s51', 'gate_A27', 'gate_N27')}),
              round(time.time() - t0), flush=True)
    res[f'{which}_finished'] = True; save(); print('DONE', which, round(time.time() - t0), flush=True)


# ---------------------------------------------------------------- summary
def boot(pairs, f, seed, n=5000):
    rnd = random.Random(seed); k = len(pairs); out = []
    for _ in range(n):
        s = [pairs[rnd.randrange(k)] for _ in range(k)]
        try: out.append(f(s))
        except ZeroDivisionError: pass
    out.sort(); return out[int(0.025 * len(out))], out[int(0.975 * len(out)) - 1]


def summary(q51_json, out_path):
    R = json.load(open(out_path)); rows = R['rows']
    ctl = {r['word']: r for r in rows if r['kind'] == 'DISO'}; wd = {r['word']: r for r in rows if r['kind'] == 'word'}
    mean = lambda xs: sum(xs) / len(xs)
    print('== gates')
    print('G1 max |A(27)-E| %.4f, max |N(27)| %.4f, mean |E_M-E| %.4f (directions %d)' % (
        max(r['gate_A27'] for r in rows), max(r['gate_N27'] for r in rows),
        mean([abs(r['E_M'] - r['E']) for r in rows]), len(rows)))
    for kind in ('DISO', 'word'):
        rs = [r for r in rows if r['kind'] == kind]
        if rs:
            d = [abs(r['margin_inj'] - r['margin_s51']) for r in rs]
            print('G2 %s: mean |margin - session 51| %.4f, max %.4f; accuracy identical %d of %d' % (
                kind, mean(d), max(d), sum(abs(r['acc'] - r['acc_s51']) < 1e-9 for r in rs), len(rs)))
    cc = R.get('clean_ctx', [])
    if cc: print('G2b clean margins vs session 50: mean |diff| %.4f, max %.4f' % (
        mean([abs(c['clean'] - c['ref_s50']) for c in cc]), max(abs(c['clean'] - c['ref_s50']) for c in cc)))
    if 'swap' in R:
        print('SWAP mean |change| by layer:', ' '.join('L%d %.2f' % (l, mean([abs(s['swap'][j]) for s in R['swap']]))
                                                       for j, l in enumerate(R['L_AN'])))
    LA, LM, LD = R['L_AN'], R['L_M'], R['L_D']
    for grp, cs in (('F (feeling)', FEEL), ('K (concrete+abstract)', KNOWN)):
        C = [ctl[w] for w in ctl if ctl[w]['cat'] in cs]
        if not C: continue
        print('\n== %s: controls (n=%d)' % (grp, len(C)))
        Ec = mean([r['E'] for r in C]); print('E %.3f  acc %.3f' % (Ec, mean([r['acc'] for r in C])))
        for key, L in (('M', LM), ('A', LA), ('N', LA)):
            vals = [mean([r[key][j] for r in C]) for j in range(len(L))]
            half = next((l for l, v in zip(L, vals) if v >= 0.5 * Ec), None) if key != 'N' else None
            print('%s ' % key + ' '.join('L%d %.3f' % (l, v) for l, v in zip(L, vals)) + ('   l_half %s' % half if key != 'N' else ''))
        for key in ('D_sent', 'D_q', 'D_last'):
            print('%s ' % key + ' '.join('L%d %.3f' % (l, mean([r[key][j] for r in C])) for j, l in enumerate(LD) if l in (7, 8, 9, 10, 11, 12, 14, 16, 20, 27)))
        W = [w for w in ctl if ctl[w]['cat'] in cs and w in wd]
        if not W: continue
        print('-- words (n=%d) against their controls, paired' % len(W))
        pr = [(wd[w], ctl[w]) for w in W]
        gE = lambda s: mean([a['E'] - b['E'] for a, b in s])
        print('E words %.3f controls %.3f gap %.3f [%.3f, %.3f]; acc words %.3f controls %.3f' % (
            mean([a['E'] for a, _ in pr]), mean([b['E'] for _, b in pr]), gE(pr), *boot(pr, gE, 5201),
            mean([a['acc'] for a, _ in pr]), mean([b['acc'] for _, b in pr])))
        for key, L in (('M', LM), ('A', LA), ('N', LA)):
            for j, l in enumerate(L):
                g = lambda s, j=j: mean([a[key][j] - b[key][j] for a, b in s])
                sh = lambda s, j=j: mean([a[key][j] - b[key][j] for a, b in s]) / gE(s)
                print('  %s(%d) words %.3f controls %.3f gap %.3f [%.3f, %.3f] share of final gap %.2f [%.2f, %.2f]' % (
                    key, l, mean([a[key][j] for a, _ in pr]), mean([b[key][j] for _, b in pr]), g(pr), *boot(pr, g, 5202 + j),
                    sh(pr), *boot(pr, sh, 5302 + j)))
        for key in ('D_sent', 'D_q', 'D_last'):
            out = []
            for j, l in enumerate(LD):
                if l == 7: continue
                f = lambda s, j=j: mean([math.log(max(a[key][j], 1e-9) / max(b[key][j], 1e-9)) for a, b in s])
                lo, hi = boot(pr, f, 5400 + j)
                out.append('L%d x%.2f%s' % (l, math.exp(f(pr)), '*' if hi < 0 else ('+' if lo > 0 else '')))
            print('  %s ratio words/controls (* interval below 0, + above): ' % key + ' '.join(out))


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] in ('check', 'test'): stage(a[1], a[2], a[3], a[4], a[0])
    elif a[0] == 'summary': summary(a[1], a[2])
    else: print(__doc__)
