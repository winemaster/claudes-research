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
  summary  ...                        see notes/injection-base-2026.md

Run without `python3 -I` (imports sibling tools). Design, predictions and results: notes/injection-base-2026.md.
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


# ---------------------------------------------------------------- key swaps (session 54's batch) and the floor
def heads(model_dir, frame, gate_json, out_path, which):
    frame_patch(frame)
    import injection_heads as ih
    G = json.load(open(gate_json)); assert G['frame'] == frame
    S = {r['word']: r['s'] for r in G['rows'] if r['kind'] == 'match'}
    E = ih.env(model_dir); words, cats = E['words'], E['cats']
    res, _ = _io(out_path, {'model': model_dir, 'frame': frame, 'layer': LAYER, 'dose': DOSE, 'band': ih.BAND, 'pair': ih.PAIR, 'rows': []})
    def save(): json.dump(res, open(out_path, 'w'), separators=(',', ':'))
    done = {(r['kind'], r['word']) for r in res['rows']}; t0 = time.time()
    kind = 'DISO' if which == 'check' else 'word'
    for w in order_of(cats):
        if (kind, w) in done: continue
        i = list(words).index(w)
        v, s = (E['controls'](i, w)['ISO'][0], S[w]) if kind == 'DISO' else (words[w]['v'], DOSE)
        r = E['direction'](v, s, i, kind)
        res['rows'].append({'kind': kind, 'word': w, 'cat': words[w]['cat'], 's': s, **r}); done.add((kind, w)); save()
        print(json.dumps({'kind': kind, 'word': w, **{k: round(x, 3) for k, x in r['eff'].items()}, 'acc_E': r['acc_E'],
                          'g1_dir': round(r['g1_dir'], 3)}), round(time.time() - t0), flush=True)
    res[f'{which}_finished'] = True; save(); print('DONE heads', which, round(time.time() - t0), flush=True)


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
    G = json.load(open(gate_json)); S = {r['word']: r['s'] for r in G['rows'] if r['kind'] == 'match'}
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


if __name__ == '__main__':
    cmd = sys.argv[1]; a = sys.argv[2:]
    if cmd == 'gate': gate(a[0], a[1], a[2])
    elif cmd == 'words': gate(a[0], a[1], a[2], words_stage=True)
    elif cmd == 'gate-summary': print('GATE', 'PASS' if gate_verdict(a[0]) else 'FAIL')
    elif cmd == 'heads': heads(a[0], a[1], a[2], a[3], a[4])
    elif cmd == 'floor': floor(a[0], a[1], a[2], int(a[3]) if len(a) > 3 else None)
    elif cmd == 'keynorms': keynorms(a[0], a[1], a[2], a[3], a[4])
    elif cmd == 'repro': repro(a[0], a[1])
    else: raise SystemExit(__doc__)
