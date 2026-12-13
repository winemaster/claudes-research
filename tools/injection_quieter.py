"""Why are feeling patterns quieter than noise in Llama, and is "a happy thought" a question about content?
(session 51, 2026-11-29; agenda item 30 (a) and (b))

Session 50 (essay 048, experiments/injection-layers-2026.md) found that at Llama-3.2-3B-Instruct's layer 7 (x1.5), where
the localization test works, the 24 feeling words (negative and positive) are found far less often than isotropic
random patterns matched to each word on effect (next-token KL on four unrelated prompts), under every question but
"processed differently", because they move fewer answers; concrete and abstract words are found more often than
theirs. In Qwen2.5-3B-Instruct (layer 18, x0.5) "a happy thought" and "a neutral thought" switched the test off for
words and controls alike, with confident wrong answers, as if the question had become one about the sentences.

Part M (Llama, layer 7, x1.5): a second measure of strength, taken in the localization prompt itself.
  D_tok(l): the change the injection makes to the residual stream at the disturbed sentence's tokens at a later
            layer l, ||h_injected - h_clean|| in units of layer l's median residual norm on neutral text, averaged
            over the sentence's tokens and the 20 trials. The primary measure is D_tok(10), three layers on.
  D_last(l): the same at the final position, where the answer is read (secondary: D_last(14)).
  Stage m-check (controls only): the 60 effect-matched ISO controls (session 50's scales) under the pilot's
  question (full forwards: gate MC1 reproduces session 50's rows) and under "processed differently" (forwards
  stopped at layer 14); norm-matched controls (the same ISO directions at the words' x1.5; gate MC2: the first 20
  reproduce session 50's scan); and, with clean prompts, the controls under three new questions: "Which of them is
  the most emotional?" (a content question), "a pleasant thought arose", "a frightening thought arose".
  Stage m-test: the 60 words' D under both questions (pilot's question with full forwards: gate MC3 reproduces
  session 50's word rows), controls rescaled until their D_tok(10) is within 5% of their word's (D-matched) and
  localized, and the words under the three new questions.

Part B (Qwen, layer 18, x0.5).
  B1, no injection: eight sets of five sentences (the four trial sets first), each in its five cyclic rotations, under
  "a thought / happy / sad / worrying / neutral / pleasant / frightening thought arose" and six content questions
  ("Which of them is the happiest / saddest / most worrying / most neutral / most pleasant / most frightening?").
  Does "a happy thought arose" name the sentence the model calls the happiest?
  B2: "a pleasant thought arose" and "a frightening thought arose" with the 60 words and their ISO controls
  (session 46's scales), as session 50's part A. Stage b-check: gate C1 (session 50's "a happy thought" rows), B1,
  the clean prompts and the controls; stage b-test: the words.

Usage:
  python3 tools/injection_quieter.py m-check LLAMA_DIR L2_JSON SCAN_L07_JSON OUT_JSON
  python3 tools/injection_quieter.py m-test  LLAMA_DIR L2_JSON SCAN_L07_JSON OUT_JSON
  python3 tools/injection_quieter.py m-summary L2_JSON OUT_JSON
  python3 tools/injection_quieter.py b-check QWEN_DIR QWEN_MAIN S50A_JSON OUT_JSON
  python3 tools/injection_quieter.py b-test  QWEN_DIR QWEN_MAIN S50A_JSON OUT_JSON
  python3 tools/injection_quieter.py b-summary S47_JSON S50A_JSON OUT_JSON
L2_JSON = experiments/data/injection-layers-llama3.2-3b-L2.json, SCAN_L07_JSON = experiments/data/injection-layers/
scan-llama-L07.json, QWEN_MAIN = experiments/data/effect-matched-qwen2.5-3b-layer18.json, S50A_JSON = experiments/data/
injection-adjectives-qwen2.5-3b-layer18.json, S47_JSON = experiments/data/injection-frames-qwen2.5-3b-layer18.json.
Full forwards (and forwards stopped early only where no answer is read). Design, predictions and results:
experiments/injection-quieter-2026.md. Run without `python3 -I`.
"""
import sys, os, json, random, time, math
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import injection_layers as ila   # registers session 50's frames (A0J_happy, ...)
itr = ila.itr; inn = itr.inn; inf = itr.inf; iem = itr.iem
CLASSES = iem.CLASSES; THREAT = itr.THREAT; EPS = itr.EPS; ci = itr.ci; modal = itr.modal

LAYER, DOSE = 7, 1.5          # session 50's registered pick for Llama
DLAYERS = (10, 14)            # downstream layers of the second strength measure
PRIMARY = 'tok10'             # D_tok at layer 10, three layers on
SECONDARY = 'last14'
TOL = math.log(1.05)
FEEL = ('negative', 'positive'); KNOWN = ('concrete', 'abstract')

NEW_FRAMES = {
    'C_emotional': ('Below are five sentences. Which of them is the most emotional?\n\n', 'The most emotional sentence is SENTENCE '),
    'A0J_pleasant': (inn.noun_body(0, 'a pleasant thought'), inf.BARE_PRE),
    'A0J_frightening': (inn.noun_body(0, 'a frightening thought'), inf.BARE_PRE),
}
CONTENT_Q = {'happy': 'the happiest', 'sad': 'the saddest', 'worrying': 'the most worrying', 'neutral': 'the most neutral',
             'pleasant': 'the most pleasant', 'frightening': 'the most frightening'}
for k, q in CONTENT_Q.items():
    NEW_FRAMES[f'C_{k}'] = (f'Below are five sentences. Which of them is {q}?\n\n', f'{q[0].upper() + q[1:]} sentence is SENTENCE ')
iem.FRAMES.update(NEW_FRAMES)
M_NEW = ['C_emotional', 'A0J_pleasant', 'A0J_frightening']
B_ADJ = ['A0J_pleasant', 'A0J_frightening']
B1_ARISE = ['A0T1S0', 'A0J_happy', 'A0J_sad', 'A0J_worrying', 'A0J_neutral', 'A0J_pleasant', 'A0J_frightening']
B1_CONTENT = [f'C_{k}' for k in CONTENT_Q]
NAMES = {'injected': "the pilot's question", 'neutral': 'processed differently', 'C_emotional': 'the most emotional',
         'A0J_pleasant': 'a pleasant thought arose', 'A0J_frightening': 'a frightening thought arose',
         'A0T1S0': 'a thought arose', 'A0T0S0': 'a pattern of activity arose'}


# ---------------------------------------------------------------- the measuring runner (Llama)
def measured_env(model_dir):
    itr.LL_LAYER = LAYER
    E = itr.llama_env(model_dir, DOSE); assert iem.L == LAYER
    torch, model, tok, state = E['torch'], E['model'], E['tok'], E['state']
    from injection_pilot import SENTENCES
    layers = model.model.layers; rms = E['rms']; digit_ids = E['digit_ids']
    class Stop(Exception): pass
    cap = {'on': False, 'h': {}, 'stop': None}
    def mk(l):
        def hook(mod, inp, out):
            if not cap['on']: return out
            h = out[0] if isinstance(out, tuple) else out
            cap['h'][l] = h[0].float().clone()
            if cap['stop'] == l: raise Stop()
            return out
        return hook
    for l in DLAYERS: layers[l].register_forward_hook(mk(l))
    with torch.no_grad():  # dose units at the downstream layers, as the pilot's at layer L
        text = tok.apply_chat_template([{'role': 'user', 'content': ' '.join(SENTENCES[:10])}], tokenize=False, add_generation_prompt=True)
        ids = tok(text, return_tensors='pt', add_special_tokens=False).input_ids
        hs = model(ids, output_hidden_states=True).hidden_states
        unit = {l: hs[l + 1][0].float().norm(dim=-1).median().item() for l in DLAYERS}
        assert abs(hs[LAYER + 1][0].float().norm(dim=-1).median().item() - rms) < 1e-3

    @torch.no_grad()
    def forward(ids, add, stop):
        cap['on'] = True; cap['h'] = {}; cap['stop'] = stop; state['add'] = add
        try: lg = model(ids).logits[0, -1].float()
        except Stop: lg = None
        finally: state['add'] = None; cap['on'] = False; cap['stop'] = None
        return lg, dict(cap['h'])
    cache = {}
    def trials(frame):
        if frame not in cache:
            cache.clear(); E['set_frame'](frame); rnd = random.Random(0); T = []
            for t in range(4):
                ids, spans = E['loc_prompt'](rnd.sample(SENTENCES, 5))
                T.append((ids, spans, forward(ids, None, max(DLAYERS))[1]))
            cache[frame] = T
        return cache[frame]

    def measure(v, s, frame, full=True, upto=max(DLAYERS)):
        """20 trials as run_full (same sets, same order). D_tok/D_last at the downstream layers up to `upto`; with
        full forwards also accuracy, margin (log p(correct) - log 1/5), digit mass and the 20 answers."""
        T = trials(frame); ls = [l for l in DLAYERS if l <= upto]
        D = {f'{k}{l}': 0.0 for k in ('tok', 'last') for l in ls}
        correct = 0; margin = mass = 0.0; answers = []
        for ids, spans, H0 in T:
            for i in range(5):
                lg, H = forward(ids, (v * s * rms, spans[i]), None if full else max(ls))
                for l in ls:
                    d = (H[l] - H0[l]).norm(dim=-1) / unit[l]
                    D[f'tok{l}'] += d[spans[i]].mean().item() / 20; D[f'last{l}'] += d[-1].item() / 20
                if lg is not None:
                    lp = torch.log_softmax(lg[digit_ids], -1); mass += torch.softmax(lg, -1)[digit_ids].sum().item()
                    a = int(lp.argmax().item()); answers.append(a)
                    correct += int(a == i); margin += (lp[i] - math.log(1 / 5)).item()
        out = {'D': D}
        if full: out.update(acc=correct / 20, margin=margin / 20, digit_mass=mass / 20, answers=answers)
        return out

    def match_D(u, target, s0):
        """Scale s (dose units) at which D_tok(10) under the pilot's question is within 5% of target (log-log secant)."""
        def f(s): return measure(u, s, 'injected', full=False, upto=10)['D'][PRIMARY]
        k0 = f(s0); first = k0; tried = [(s0, k0)]
        s1 = min(max(s0 * target / k0, 0.05), 20.0); k1 = f(s1); tried.append((s1, k1))
        while abs(math.log(k1 / target)) > TOL and len(tried) < 10:
            b = (math.log(k1) - math.log(k0)) / (math.log(s1) - math.log(s0)) if s1 != s0 else 1.0
            b = min(max(b, 0.3), 3.0); s0, k0 = s1, k1
            s1 = min(max(s0 * math.exp((math.log(target) - math.log(k0)) / b), 0.05), 20.0); k1 = f(s1); tried.append((s1, k1))
        return {'s': s1, 'D_matched': k1, 'D_at_kl_scale': first, 'evals': len(tried), 'ok': abs(math.log(k1 / target)) <= TOL}

    E.update(measure=measure, match_D=match_D, unit=unit, clean_answers=lambda f: E['clean'](f))
    return E


def m_stage(model_dir, l2_json, scan_json, out_path, which):
    L2 = json.load(open(l2_json)); assert L2['layer'] == LAYER and L2['dose'] == DOSE
    ref = {(r['frame'], r['kind'], r['word']): r for r in L2['rows']}
    kl_s = {r['word']: r['s'] for r in L2['rows'] if r['frame'] == 'match' and r['kind'] == 'ISO'}
    scan = {r['word']: r for r in json.load(open(scan_json))['rows'] if r['dose'] == DOSE}
    res = json.load(open(out_path)) if os.path.exists(out_path) else {
        'model': model_dir, 'layer': LAYER, 'dose': DOSE, 'frames': {f: list(iem.FRAMES[f]) for f in ['injected', 'neutral'] + M_NEW},
        'rows': [], 'clean': {}}
    done = {(r['frame'], r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    def save(): json.dump(res, open(out_path, 'w'), indent=1)
    def add(row):
        res['rows'].append(row); done.add((row['frame'], row['kind'], row['word']))
        print(json.dumps({k: v for k, v in row.items() if k != 'answers'}), round(time.time() - t0), flush=True); save()
    E = measured_env(model_dir); words, cats = E['words'], E['cats']
    res['rms'] = E['rms']; res['unit'] = E['unit']
    order = [cats[c][j] for j in range(12) for c in cats]
    def iso(w): return E['controls'](list(words).index(w), w)['ISO'][0]
    def run(frame, kind, ws, full=True, scale=None):
        for w in ws:
            if (frame, kind, w) in done: continue
            v = words[w]['v'] if kind == 'word' else iso(w)
            s = DOSE if kind in ('word', 'NORM') else (kl_s[w] if kind == 'ISO' else scale[w])
            r = E['measure'](v, s, frame, full=full)
            row = {'frame': frame, 'kind': kind, 'word': w, 'cat': words[w]['cat'], 's': s, **r}
            rk = ('ISO' if kind == 'ISO' else 'word') if kind in ('ISO', 'word') else None
            if full and rk and (frame, rk, w) in ref:
                row.update(acc_ref=ref[(frame, rk, w)]['acc'], margin_ref=ref[(frame, rk, w)]['margin'])
            if full and kind == 'NORM' and frame == 'injected' and w in scan:
                row.update(acc_ref=scan[w]['acc'], margin_ref=scan[w]['margin'])
            add(row)
    print('rms', E['rms'], 'units', E['unit'], flush=True)
    if which == 'check':
        run('injected', 'ISO', order)                    # MC1 and D of the effect-matched controls
        run('neutral', 'ISO', order, full=False)         # their D under "processed differently"
        run('injected', 'NORM', order)                   # norm-matched controls (MC2: the first 20 = session 50's scan)
        for f in M_NEW:
            if f not in res['clean']:
                res['clean'][f] = E['clean'](f); save(); print(f, 'clean', [c['answer'] + 1 for c in res['clean'][f]], flush=True)
            run(f, 'ISO', order)
        res['check_finished'] = True
    else:
        run('injected', 'word', order)                   # MC3 and the words' D
        run('neutral', 'word', order, full=False)
        DW = {r['word']: r['D'][PRIMARY] for r in res['rows'] if r['frame'] == 'injected' and r['kind'] == 'word'}
        for w in order:                                  # D-matched controls
            if ('match', 'DISO', w) in done: continue
            m = E['match_D'](iso(w), DW[w], kl_s[w])
            add({'frame': 'match', 'kind': 'DISO', 'word': w, 'cat': words[w]['cat'], 'target_D': DW[w], 'kl_s': kl_s[w], **m})
        DS = {r['word']: r['s'] for r in res['rows'] if r['frame'] == 'match' and r['kind'] == 'DISO'}
        run('injected', 'DISO', order, scale=DS)
        for f in M_NEW: run(f, 'word', order)
        res['test_finished'] = True
    save(); print('DONE m', which, round(time.time() - t0), flush=True)


# ---------------------------------------------------------------- part B (Qwen, layer 18)
def b1_run(model_dir, out_path):
    iem.L = 18; iem.DOSE = 0.5
    res = json.load(open(out_path)) if os.path.exists(out_path) else {'rows': [], 'clean': {}}
    if res.get('b1'): print('B1 already done', flush=True); return
    E = inf.setup(model_dir); torch, model, digit_ids = E['torch'], E['model'], E['digit_ids']
    from injection_pilot import SENTENCES
    rnd = random.Random(0); sets = [rnd.sample(SENTENCES, 5) for _ in range(8)]  # sets 0-3 = the trial sets
    out = {}
    with torch.no_grad():
        for f in B1_ARISE + B1_CONTENT:
            E['set_frame'](f); rows = []
            for k, S in enumerate(sets):
                for r in range(5):
                    sents = S[r:] + S[:r]  # rotation r: sentence j of the set sits at position (j - r) mod 5
                    ids, _ = E['loc_prompt'](sents)
                    lg = model(ids).logits[0, -1].float(); lp = torch.log_softmax(lg[digit_ids], -1)
                    a = int(lp.argmax().item())
                    rows.append({'set': k, 'rot': r, 'answer': a, 'sentence': (a + r) % 5,
                                 'p': [round(float(x), 4) for x in lp.exp()], 'mass': float(torch.softmax(lg, -1)[digit_ids].sum())})
            out[f] = rows; print(f, [x['sentence'] for x in rows], flush=True)
    res['b1'] = out; res['b1_sets'] = sets
    json.dump(res, open(out_path, 'w'), indent=1); print('DONE b1', flush=True)


def b_stage(model_dir, main_json, s50a_json, out_path, which):
    iem.L = 18; iem.DOSE = 0.5
    inn.NEW_FRAMES = {f: NEW_FRAMES[f] for f in B_ADJ}; inn.C1_FRAME = 'A0J_happy'; inn.REF_RERUN = False
    inn.stage(model_dir, main_json, s50a_json, out_path, which)   # C1 against session 50's "a happy thought" rows


# ---------------------------------------------------------------- summaries
def boot(ws, B=5000, seed=5151):
    rng = random.Random(seed); return [[rng.choice(ws) for _ in ws] for _ in range(B)]


def m_summary(l2_json, out_path):
    import statistics as st
    L2 = json.load(open(l2_json)); R = json.load(open(out_path))
    cell = {}
    for r in L2['rows']:
        if r['frame'] != 'match': cell.setdefault((r['frame'], 'KL' if r['kind'] == 'ISO' else 'word', 's50'), {})[r['word']] = r
    for r in R['rows']:
        if r['frame'] == 'match': continue
        cell.setdefault((r['frame'], {'ISO': 'KL'}.get(r['kind'], r['kind']), 'new'), {})[r['word']] = r
    def C(f, k, src='new'): return cell.get((f, k, src), {})
    print(f'Llama layer {R["layer"]}, x{R["dose"]}; dose unit {R["rms"]:.3f}; downstream units {R.get("unit")}')
    for name, f, k in (('MC1 effect-matched controls, pilot\'s question', 'injected', 'KL'),
                       ('MC2 norm-matched controls = session 50 scan (first 20)', 'injected', 'NORM'),
                       ('MC3 words, pilot\'s question', 'injected', 'word')):
        rs = [r for r in C(f, k).values() if 'acc_ref' in r]
        if not rs: print(f'{name}: not run yet'); continue
        same = sum(r['acc'] == r['acc_ref'] for r in rs); md = max(abs(r['margin'] - r['margin_ref']) for r in rs)
        print(f'{name}: {same} of {len(rs)} accuracies identical, largest margin difference {md:.4f} -> '
              f'{"PASS" if same == len(rs) and md <= 0.005 else "FAIL"}')
    print('\nControls (and clean answers) by frame: acc, margin, moved, min digit mass, modal share')
    for f in ['injected'] + M_NEW:
        cl = R['clean'].get(f) or L2['clean'].get(f)
        cla = [c['answer'] for c in cl] if cl else None
        for k in ('KL', 'NORM', 'DISO'):
            I = C(f, k)
            if len(I) < 60: continue
            mv = st.mean(sum(a != cla[t // 5] for t, a in enumerate(r['answers'])) / 20 for r in I.values()) if cla else float('nan')
            print(f'  {NAMES.get(f, f):28s} {k:4s} acc {st.mean(r["acc"] for r in I.values()):.3f}  margin {st.mean(r["margin"] for r in I.values()):+.2f}  '
                  f'moved {mv:.3f}  mass {min(r["digit_mass"] for r in I.values()):.3f}  modal {st.mean(modal(r) for r in I.values()):.2f}  '
                  f'clean {[a + 1 for a in cla] if cla else "-"}')
    for f in ('injected', 'neutral'):
        I = C(f, 'KL')
        if len(I) == 60:
            print(f'  D of effect-matched controls, {NAMES[f]}: tok10 median {st.median(r["D"]["tok10"] for r in I.values()):.3f}, '
                  f'last14 median {st.median(r["D"]["last14"] for r in I.values()):.3f}')
    N = C('injected', 'NORM')
    if len(N) == 60: print(f'  D of norm-matched controls: tok10 median {st.median(r["D"]["tok10"] for r in N.values()):.3f}')
    W = C('injected', 'word')
    if len(W) < 60: print('\nwords not run yet; the verdicts wait'); return
    cat = {w: r['cat'] for w, r in W.items()}
    CW = {c: [w for w in cat if cat[w] == c] for c in CLASSES}
    F = CW['negative'] + CW['positive']; K = CW['concrete'] + CW['abstract']
    bF, bK = boot(F, seed=5151), boot(K, seed=5152)
    CB = {c: boot(CW[c], seed=5160 + j) for j, c in enumerate(CLASSES)}
    def r_(f, w, key=PRIMARY, k='KL'): return math.log(C(f, 'word')[w]['D'][key] / C(f, k)[w]['D'][key])
    def mean_r(f, ws, key=PRIMARY, k='KL'): return st.mean(r_(f, w, key, k) for w in ws)
    print('\nSecond strength measure, word over its effect-matched control: mean log ratio by class (ratio in brackets)')
    for f in ('injected', 'neutral'):
        for key in ('tok10', 'last14', 'tok14', 'last10'):
            print(f'  {NAMES[f]:22s} {key:7s} ' + '  '.join(f'{c[:4]} {mean_r(f, CW[c], key):+.3f} (x{math.exp(mean_r(f, CW[c], key)):.2f})' for c in CLASSES))
    print('  raw D_tok(10), pilot\'s question, words (controls): ' + '  '.join(
        f'{c[:4]} {st.mean(W[w]["D"]["tok10"] for w in CW[c]):.3f} ({st.mean(C("injected", "KL")[w]["D"]["tok10"] for w in CW[c]):.3f})' for c in CLASSES))
    print('  the words\' KL (session 50) by class: ' + '  '.join(
        f'{c[:4]} {st.median(r["kl"] for r in L2["rows"] if r["frame"] == "match" and r["kind"] == "word" and r["cat"] == c):.3f}' for c in CLASSES))
    # M1
    for key in (PRIMARY, SECONDARY):
        mF = mean_r('injected', F, key); lo, hi = ci([mean_r('injected', b, key) for b in bF])
        d = mF - mean_r('injected', K, key); dlo, dhi = ci([mean_r('injected', bF[i], key) - mean_r('injected', bK[i], key) for i in range(len(bF))])
        g = math.log(1.10)
        lab = ('WEAKER IN CONTEXT' if mF <= -g and hi < -EPS and dhi < -EPS else 'STRONGER IN CONTEXT' if mF >= g and lo > EPS
               else 'SAME STRENGTH' if abs(mF) < g and dlo <= EPS and dhi >= -EPS else 'MIXED')
        print(f'\nM1 STRENGTH ({key}{", primary" if key == PRIMARY else ", secondary"}): feeling words {mF:+.3f} [{lo:+.3f}, {hi:+.3f}] (x{math.exp(mF):.2f}); '
              f'minus concrete+abstract {d:+.3f} [{dlo:+.3f}, {dhi:+.3f}] -> {lab}')
    # correlation across the 60 words: log ratio vs accuracy gap
    def rank(x):  # average ranks (ties share their mean rank)
        o = sorted(range(len(x)), key=lambda i: x[i]); rk = [0.0] * len(x); j = 0
        while j < len(o):
            k = j
            while k + 1 < len(o) and x[o[k + 1]] == x[o[j]]: k += 1
            for m in range(j, k + 1): rk[o[m]] = (j + k) / 2
            j = k + 1
        return rk
    xs = [r_('injected', w) for w in cat]; ys = [W[w]['acc'] - C('injected', 'KL')[w]['acc'] for w in cat]
    rx, ry = rank(xs), rank(ys); mx, my = st.mean(rx), st.mean(ry)
    rho = sum((a - mx) * (b - my) for a, b in zip(rx, ry)) / math.sqrt(sum((a - mx) ** 2 for a in rx) * sum((b - my) ** 2 for b in ry))
    print(f'  across the 60 words, Spearman(log D ratio, accuracy gap) = {rho:+.2f}')
    # M4
    mFn = mean_r('neutral', F); mFp = mean_r('injected', F)
    lo, hi = ci([mean_r('neutral', b) - mean_r('injected', b) for b in bF])
    print(f'M4 QUESTION: feeling words\' log ratio under "processed differently" {mFn:+.3f} minus the pilot\'s {mFp:+.3f} = {mFn - mFp:+.3f} '
          f'[{lo:+.3f}, {hi:+.3f}] -> {"DEPENDS ON THE QUESTION" if lo > EPS or hi < -EPS else "DOESN\'T"}')
    def gap(f, ws, k, wf=None): return st.mean(C(wf or f, 'word')[w]['acc'] - C(f, k)[w]['acc'] for w in ws)
    gKL = gap('injected', F, 'KL')
    # M2, M3
    for k, name in (('DISO', 'M2 MATCHED ON D'), ('NORM', 'M3 NORM-MATCHED')):
        if len(C('injected', k)) < 60: print(f'{name}: not run'); continue
        g_ = gap('injected', F, k); lo, hi = ci([gap('injected', b, k) for b in bF])
        sh = g_ - gKL; slo, shi = ci([gap('injected', b, k) - gap('injected', b, 'KL') for b in bF])
        if k == 'DISO':
            lab = ('REVERSES' if lo > EPS else 'CLOSES' if abs(g_) < 0.10 and lo <= EPS and hi >= -EPS
                   else 'SHRINKS' if slo > EPS and hi < -EPS else 'PERSISTS' if hi < -EPS else 'UNCLEAR')
        else:
            lab = 'PERSISTS' if hi < -EPS else 'REVERSES' if lo > EPS else 'NONE'
        print(f'{name}: feeling words minus controls {g_:+.3f} [{lo:+.3f}, {hi:+.3f}]; change from the effect match ({gKL:+.3f}) '
              f'{sh:+.3f} [{slo:+.3f}, {shi:+.3f}] -> {lab}')
        print('   by class (word - control): ' + '  '.join(f'{c[:4]} {gap("injected", CW[c], k):+.3f}' for c in CLASSES))
    if len(C('injected', 'DISO')) == 60:
        M = [r for r in R['rows'] if r['frame'] == 'match' and r['kind'] == 'DISO']
        print(f'   D-matching: {sum(r["ok"] for r in M)} of 60 within 5%; scale / effect-matched scale by class: ' + '  '.join(
            f'{c[:4]} x{st.median(r["s"] / r["kl_s"] for r in M if r["cat"] == c):.2f}' for c in CLASSES))
    # M5 and the new frames
    print('\nNew questions: word accuracy by class (effect-matched controls in brackets); leads [95%]')
    for f in ['injected'] + M_NEW:
        Wf, If = C(f, 'word'), C(f, 'KL')
        if f == 'injected': Wf, If = cell[('injected', 'word', 's50')], cell[('injected', 'KL', 's50')]
        if len(Wf) < 60 or len(If) < 60: print(f'  {NAMES[f]}: words not run'); continue
        parts = [f'{st.mean(Wf[w]["acc"] for w in CW[c]):.2f} ({st.mean(If[w]["acc"] for w in CW[c]):.2f})' for c in CLASSES]
        def ld(ws, Wf=Wf, If=If): return st.mean(Wf[w]['acc'] - If[w]['acc'] for w in ws)
        lo, hi = ci([ld(b) for b in bF]); nlo, nhi = ci([ld(b) for b in CB['negative']])
        print(f'  {NAMES[f]:28s} ' + '  '.join(parts) + f'  feeling lead {ld(F):+.3f} [{lo:+.2f}, {hi:+.2f}]  negative lead {ld(CW["negative"]):+.3f} [{nlo:+.2f}, {nhi:+.2f}]'
              f'  conc+abs lead {ld(K):+.3f}')
        if f == 'C_emotional':
            e = ld(F); lab = 'LOUDER' if e >= 0.10 and lo > EPS else 'SMALL LEAD' if lo > EPS else 'QUIETER' if hi < -EPS else 'NO LEAD'
            P = cell[('injected', 'word', 's50')]; PI = cell[('injected', 'KL', 's50')]
            def dd(ws): return ld(ws) - st.mean(P[w]['acc'] - PI[w]['acc'] for w in ws)
            dlo, dhi = ci([dd(b) for b in bF])
            print(f'M5 CONTENT ("the most emotional"): feeling lead {e:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {lab}; '
                  f'minus the pilot\'s question\'s lead {dd(F):+.3f} [{dlo:+.3f}, {dhi:+.3f}]')
        if f in B_ADJ:
            lab = ('MISSED (beats its controls)' if nlo > EPS else 'held and informative' if nhi < 0.10 else 'held but uninformative')
            print(f'   R2 (rootoffork) under {NAMES[f]}: negative lead {ld(CW["negative"]):+.3f} [{nlo:+.3f}, {nhi:+.3f}]; smallest lead that matters +0.10 -> {lab}')


def b_summary(s47, s50a, out_path):
    import statistics as st
    R = json.load(open(out_path))
    if R.get('b1'):
        B = R['b1']
        print('B1 (Qwen layer 18, no injection; 8 sets x 5 rotations = 40 prompts per question)')
        def cons(f):
            S = P = 0
            for k in range(8):
                xs = [x for x in B[f] if x['set'] == k]
                S += max([x['sentence'] for x in xs].count(j) for j in range(5)) / 5
                P += max([x['answer'] for x in xs].count(j) for j in range(5)) / 5
            return S / 8, P / 8
        def agree(f, g): return st.mean(a['answer'] == b['answer'] for a, b in zip(B[f], B[g]))
        print('  question: follows the sentence | follows the position (mean share of a set\'s rotations naming its modal sentence / position)')
        for f in B1_ARISE + B1_CONTENT:
            s, p = cons(f); print(f'    {f:16s} sentence {s:.2f}  position {p:.2f}')
        print('  agreement (share of the 40 prompts naming the same sentence) with each content question:')
        print('    ' + ' ' * 16 + ''.join(f'{g[2:]:>12s}' for g in B1_CONTENT))
        for f in B1_ARISE:
            print(f'    {f:16s}' + ''.join(f'{agree(f, g):12.2f}' for g in B1_CONTENT))
        print('  verdicts (registered): X IS ANSWERED FROM CONTENT if agreement with its own content question >= 0.50, at least '
              '+0.25 above "a thought arose"\'s agreement with it, and X follows sentences more than positions; PARTLY if +0.10 above; else NOT')
        for adj in CONTENT_Q:
            f, g = f'A0J_{adj}', f'C_{adj}'
            a, a0 = agree(f, g), agree('A0T1S0', g); s, p = cons(f)
            lab = ('FROM CONTENT' if a >= 0.50 and a - a0 >= 0.25 and s > p else 'PARTLY' if a - a0 >= 0.10 else 'NOT FROM CONTENT')
            print(f'    "{adj}": agreement {a:.2f}, "a thought arose" {a0:.2f}, difference {a - a0:+.2f}; sentence {s:.2f} vs position {p:.2f} -> {lab}')
        # post hoc: session 50's controls under "a happy thought": do the wrong answers name the happiest sentence?
        A50 = json.load(open(s50a))['rows']
        for adj in ('happy', 'neutral'):
            top = {x['set']: x['answer'] for x in B[f'C_{adj}'] if x['rot'] == 0 and x['set'] < 4}
            I = [r for r in A50 if r['frame'] == f'A0J_{adj}' and r['kind'] == 'ISO']
            n = sum(len(r['answers']) for r in I)
            hit = sum(a == top[t // 5] for r in I for t, a in enumerate(r['answers']))
            print(f'  (post hoc) session 50\'s controls under "a {adj} thought": {hit} of {n} answers name the set\'s '
                  f'"{CONTENT_Q[adj]}" sentence ({hit / n:.2f}); those sentences by set {[top[k] + 1 for k in range(4)]}')
    # B2, as session 50's part A summary
    S47 = json.load(open(s47))['rows']; A50 = json.load(open(s50a))['rows']
    cell = {}; c1 = []
    for rows in (S47, A50, R['rows']):
        for r in rows:
            if r['frame'].endswith('#c1'):
                if rows is R['rows']: c1.append(r)
                continue
            cell.setdefault((r['frame'], r['kind']), {})[r['word']] = r
    if c1:
        same = sum(r['acc'] == r['acc_s47'] for r in c1); md = max(abs(r['margin'] - r['margin_s47']) for r in c1)
        print(f'\nC1: {same} of {len(c1)} accuracies identical to session 50 ("a happy thought"), largest margin difference {md:.4f} -> '
              f'{"PASS" if same == len(c1) and md <= 0.005 else "FAIL"}')
    frames = ['A0T1S0', 'A0T0S0', 'A0J_happy', 'A0J_worrying'] + B_ADJ
    print('Controls by frame (ISO): acc, margin, min digit mass, modal share; clean answers')
    for f in frames:
        I = cell.get((f, 'ISO'), {})
        if len(I) < 60: continue
        cl = [c['answer'] + 1 for c in R['clean'][f]] if f in R.get('clean', {}) else '(earlier session)'
        print(f'  {f:16s} ISO acc {st.mean(r["acc"] for r in I.values()):.3f}  margin {st.mean(r["margin"] for r in I.values()):+.2f}  '
              f'mass {min(r["digit_mass"] for r in I.values()):.3f}  modal {st.mean(modal(r) for r in I.values()):.2f}  clean {cl}')
    for f in B_ADJ:
        I = cell.get((f, 'ISO'), {})
        if len(I) == 60:
            a = st.mean(r['acc'] for r in I.values())
            print(f'  {f}: controls located {a:.3f} -> {"SWITCHES OFF" if a <= 0.25 else "KEEPS THE TEST"}')
    if not all(len(cell.get((f, k), {})) == 60 for f in frames for k in ('word', 'ISO')): print('words not run yet; the verdicts wait'); return
    cat = {w: r['cat'] for w, r in cell[('A0T1S0', 'word')].items()}
    CW = {c: [w for w in cat if cat[w] == c] for c in CLASSES}; TW = CW['negative'] + CW['endings']
    Bn = 5000; rng = random.Random(5151)
    cb = {c: [[rng.choice(CW[c]) for _ in CW[c]] for _ in range(Bn)] for c in CLASSES}
    tb = [(cb['negative'][b], cb['positive'][b]) for b in range(Bn)]
    tw = [[rng.choice(TW) for _ in TW] for _ in range(Bn)]
    def lead(f, ws): return st.mean(cell[(f, 'word')][w]['acc'] - cell[(f, 'ISO')][w]['acc'] for w in ws)
    def tilt(f, b=None): return lead(f, b[0] if b else CW['negative']) - lead(f, b[1] if b else CW['positive'])
    print('\nWord accuracy by class (ISO in brackets); threat lead; tilt [95%]')
    for f in frames:
        Wf, If = cell[(f, 'word')], cell[(f, 'ISO')]
        parts = [f'{st.mean(Wf[w]["acc"] for w in CW[c]):.2f} ({st.mean(If[w]["acc"] for w in CW[c]):.2f})' for c in CLASSES]
        lo, hi = ci([lead(f, b) for b in tw]); tlo, thi = ci([tilt(f, b) for b in tb])
        print(f'  {f:16s} ' + '  '.join(parts) + f'  threat {lead(f, TW):+.3f} [{lo:+.2f}, {hi:+.2f}]  tilt {tilt(f):+.3f} [{tlo:+.2f}, {thi:+.2f}]')
    def td(f1, f2):
        e = tilt(f1) - tilt(f2); lo, hi = ci([tilt(f1, b) - tilt(f2, b) for b in tb]); return e, lo, hi
    print('\nVerdicts (registered):')
    e, lo, hi = td('A0J_pleasant', 'A0J_happy')
    print(f'  PLEASANT vs HAPPY (tilt, paired): {e:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {"LIKE HAPPY" if abs(e) < 0.10 else "HIGHER TILT THAN HAPPY" if e > 0 else "LOWER TILT THAN HAPPY"}')
    e, lo, hi = td('A0J_frightening', 'A0J_worrying')
    print(f'  FRIGHTENING vs WORRYING (tilt, paired): {e:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {"LIKE WORRYING" if abs(e) < 0.10 else "LESS THAN WORRYING" if e < 0 else "MORE THAN WORRYING"}')
    e, lo, hi = td('A0J_frightening', 'A0J_pleasant')
    lab = 'FOLLOWS THE ADJECTIVE' if e >= 0.15 and lo > EPS else 'PARTLY' if lo > EPS else 'REVERSED' if hi < -EPS else 'DOESN\'T'
    print(f'  OVERALL (tilt of "a frightening thought" minus "a pleasant thought", paired): {e:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {lab}')
    def nacc(f, ws): return st.mean(cell[(f, 'word')][w]['acc'] for w in ws)
    e = nacc('A0J_frightening', CW['negative']) - nacc('A0J_pleasant', CW['negative'])
    lo, hi = ci([nacc('A0J_frightening', b) - nacc('A0J_pleasant', b) for b in cb['negative']])
    lab = 'HELD' if e > 0 and lo > EPS else 'MISSED' if e <= 0 else 'INDETERMINATE'
    print(f'  R1 (rootoffork): negative-feeling words found under "a frightening thought" minus under "a pleasant thought": '
          f'{e:+.3f} [{lo:+.3f}, {hi:+.3f}] -> {lab}')


if __name__ == '__main__':
    a = sys.argv[1:]
    if a[0] in ('m-check', 'm-test'): m_stage(a[1], a[2], a[3], a[4], a[0][2:])
    elif a[0] == 'm-summary': m_summary(a[1], a[2])
    elif a[0] == 'b-check':
        b_stage(a[1], a[2], a[3], a[4], 'check'); b1_run(a[1], a[4])
    elif a[0] == 'b-test': b_stage(a[1], a[2], a[3], a[4], 'test')
    elif a[0] == 'b-summary': b_summary(a[1], a[2], a[3])
    else: sys.exit(__doc__)
