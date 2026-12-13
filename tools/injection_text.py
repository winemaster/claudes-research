"""Session 59 (plan step 1(a')): the plain-text frame. Summary of the registered verdicts in experiments/injection-text-2026.md.

The runs themselves use tools/injection_base.py unchanged (gate, words, floor, heads with HEADS_CLASSES=negative,positive).
This file only reads their JSON and prints the gates and verdicts.

  python3 tools/injection_text.py check     R1, G1, G-floor, the instruct model's text-frame gate, HN-T (24 feeling controls)
  python3 tools/injection_text.py summary   everything above, plus HA-T, H0-T, HK-T, H1-T, F4-T, FRAME-0, V1-I..V4-T, FRAME-I
  python3 tools/injection_text.py followup  follow-up (a''): the instruct model's key swaps in the text frame (R1-I, G1-I, HN-I;
                                            then AT-I, HA-I, H0-I, HK-I, FRAME-H)

Run from the repository root, without `python3 -I` (imports injection_base).
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from injection_base import boot_mean, boot_paired, boot_diff, lab, fmt, mean, gate_verdict, EPS, FEEL, KNOWN, DATA

B_GATE = f'{DATA}/injection-base-llama3.2-3b-TEXT.json'
B_HEADS = f'{DATA}/injection-base-heads-llama3.2-3b-TEXT.json'
B_FLOOR = f'{DATA}/injection-base-floor-llama3.2-3b-TEXT.json'
B_HEADS_CHAT = f'{DATA}/injection-base-heads-llama3.2-3b-CHAT.json'
I_GATE = f'{DATA}/injection-base-llama3.2-3b-instruct-TEXT.json'
I_CHAT = f'{DATA}/injection-quieter-llama3.2-3b-L7.json'     # session 51's instruct rows (chat frame)
I_HEADS = f'{DATA}/injection-base-heads-llama3.2-3b-instruct-TEXT.json'   # follow-up (a'')
I_HEADS_CHAT = f'{DATA}/injection-heads-llama3.2-3b-L7.json'              # session 54's instruct key swaps (chat frame)
NAMES = ['E', 'KE', 'KB', 'K12', 'K13', 'K14', 'K15'] + ['G%d' % k for k in range(8)] + ['P05', 'X05', 'B1415', 'B1215']


def rows(path, kinds=None):
    R = json.load(open(path))['rows']
    return {(r['kind'], r['word']): r for r in R if kinds is None or r['kind'] in kinds}


def words_by_class(G):
    W = [r['word'] for r in json.load(open(G))['rows'] if r['kind'] == 'DISO']
    cat = {r['word']: r['cat'] for r in json.load(open(G))['rows'] if r['kind'] == 'DISO'}
    return [w for w in W if cat[w] in FEEL], [w for w in W if cat[w] in KNOWN]


def check():
    F, K = words_by_class(B_GATE)
    print('=== check stage, session 59')
    g = rows(B_GATE)
    if os.path.exists(B_HEADS):
        h = rows(B_HEADS)
        C = [w for w in F if ('DISO', w) in h]
        d = [abs(h[('DISO', w)]['inj_single'] - g[('DISO', w)]['margin']) for w in C]
        print(f'R1 (base, text frame): {len(C)} controls, mean |single-run margin - session 56 margin| {mean(d):.4f} (max {max(d):.4f}) '
              f'-> {"PASS" if mean(d) <= 0.02 else "FAIL"}')
        g1 = [h[('DISO', w)]['g1_dir'] for w in C]
        print(f'G1 instrument (controls): mean |batch E - single| {mean(g1):.4f} (max {max(g1):.4f}) -> {"PASS" if mean(g1) <= 0.05 else "FAIL"}')
        if len(C) == 24:
            kb = boot_paired(C, lambda w: h[('DISO', w)]['eff']['KB'])
            gs = {k: boot_paired(C, lambda w, k=k: h[('DISO', w)]['eff']['G%d' % k]) for k in range(8)}
            if kb[1] <= EPS: v = 'NO KEY PUSH'
            elif gs[1][1] > EPS and gs[1][0] >= 0.5 * kb[0]: v = 'GROUP 1 FINDS NOISE'
            else:
                o = [k for k in range(8) if k != 1 and gs[k][1] > EPS and gs[k][0] >= 0.5 * kb[0]]
                v = f'ANOTHER GROUP ({o[0]})' if o else 'SPREAD'
            print(f'HN-T THE NOISE GROUP (24 feeling controls, descriptive): KB {fmt(kb)}; '
                  + ', '.join(f'G{k} {gs[k][0]:+.3f}' for k in range(8)) + f'; G1 {fmt(gs[1])} -> {v}')
            names = ['E', 'KE', 'KB', 'K12', 'K13', 'K14', 'K15'] + ['G%d' % k for k in range(8)] + ['P05', 'X05', 'B1415', 'B1215']
            print('  controls, mean rows: ' + ' '.join(f'{n} {mean([h[("DISO", w)]["eff"][n] for w in C]):+.3f}' for n in names)
                  + f' R {mean([mean([h[("DISO", w)]["eff"][r] for r in ("R1", "R2", "R3")]) for w in C]):+.3f}')
            print(f'  row E accuracy (controls) {mean([h[("DISO", w)]["acc_E"] for w in C]):.3f}')
    if os.path.exists(B_FLOOR):
        Fl = json.load(open(B_FLOOR)); nd = [len(t['donors']) for t in Fl['trials']]
        print(f'G-floor (base, text frame): donors per trial {nd} -> {"PASS" if sum(n >= 3 for n in nd) >= 15 else "FAIL (descriptive)"}')
        T = [t for t in Fl['trials'] if t['donors']]
        for n in ('G0', 'G1', 'KB', 'P05'):
            mu = boot_mean([mean([d['eff'][n] for d in t['donors']]) for t in T], 5656)
            print(f'  floor {n:4s} {fmt(mu)}  mean |per-trial| {mean([mean([abs(d["eff"][n]) for d in t["donors"]]) for t in T]):.3f}')
    if os.path.exists(I_GATE):
        R = json.load(open(I_GATE))
        if sum(r['kind'] == 'DISO' for r in R['rows']) == 48:
            print('C2, the instruct model in the text frame:'); ok = gate_verdict(I_GATE)
            print('  GATE', 'PASS' if ok else 'FAIL')
            i = rows(I_GATE)
            for cls, ws in (('feeling controls', F), ('K controls', K)):
                print(f'  {cls}: margin {mean([i[("DISO", w)]["margin"] for w in ws]):+.3f}, accuracy {mean([i[("DISO", w)]["acc"] for w in ws]):.3f}')
            Fi, Ki = F, K
            DW = {r['word']: r['D']['tok10'] for r in R['rows'] if r['kind'] == 'Dword'}
            print(f'  words D_tok(10): feeling {mean([DW[w] for w in Fi]):.2f}, objects/ideas {mean([DW[w] for w in Ki]):.2f}')
    return F, K


def summary():
    F, K = check()
    print('\n=== second stage')
    if os.path.exists(B_HEADS):
        h = rows(B_HEADS)
        if all(('word', w) in h for w in F):
            g1 = [h[('word', w)]['g1_dir'] for w in F]
            print(f'G1 instrument (feeling words): mean |batch E - single| {mean(g1):.4f} (max {max(g1):.4f}) -> {"PASS" if mean(g1) <= 0.05 else "FAIL"}')
            names = ['E', 'KE', 'KB', 'K12', 'K13', 'K14', 'K15'] + ['G%d' % k for k in range(8)] + ['P05', 'X05', 'B1415', 'B1215']
            print('  feeling words, mean rows: ' + ' '.join(f'{n} {mean([h[("word", w)]["eff"][n] for w in F]):+.3f}' for n in names)
                  + f' R {mean([mean([h[("word", w)]["eff"][r] for r in ("R1", "R2", "R3")]) for w in F]):+.3f}')
            print(f'  row E accuracy: feeling {mean([h[("word", w)]["acc_E"] for w in F]):.3f}, their controls {mean([h[("DISO", w)]["acc_E"] for w in F]):.3f}')
            ha = boot_paired(F, lambda w: h[('word', w)]['eff']['G0'] - h[('DISO', w)]['eff']['G0'])
            n_away = sum(h[('word', w)]['eff']['G0'] < h[('DISO', w)]['eff']['G0'] for w in F)
            print(f'HA-T GROUP 0 (word - its control) {fmt(ha)}, {n_away} of 24 below -> '
                  + lab(ha[1], ha[2], 'LOOKS AWAY FROM FEELINGS', 'LOOKS TOWARD FEELINGS', 'NO DIFFERENCE'))
            kb = boot_paired(F, lambda w: h[('word', w)]['eff']['KB'])
            h0 = lab(kb[1], kb[2], 'AWAY', 'TOWARD', 'NONE')
            print(f'H0-T THE BAND\'S KEYS (feeling words) KB {fmt(kb)} -> {h0}')
            hk = boot_paired(F, lambda w: h[('word', w)]['eff']['KB'] - h[('DISO', w)]['eff']['KB'])
            print(f'HK-T THE KEYS\' SHARE (word - its control, KB) {fmt(hk)} -> '
                  + lab(hk[1], hk[2], 'AWAY FROM FEELINGS', 'TOWARD FEELINGS', 'NO DIFFERENCE'))
            val = lambda r, n: mean([r['eff']['R1'], r['eff']['R2'], r['eff']['R3']]) if n == 'R' else r['eff'][n]
            h1 = boot_paired(F, lambda w: h[('word', w)]['eff']['P05'] - val(h[('word', w)], 'R'))
            p05 = mean([h[('word', w)]['eff']['P05'] for w in F])
            l1 = ('CARRIED BY GROUPS 0 AND 5' if p05 <= 0.5 * kb[0] else 'MORE THAN A RANDOM PAIR') if h1[2] < -EPS else \
                 ('LESS THAN A RANDOM PAIR' if h1[1] > EPS else 'LIKE A RANDOM PAIR')
            print(f'H1-T THE PAIR P05 - random pairs {fmt(h1)} (P05 {p05:+.3f}) -> {l1}{"" if h0 == "AWAY" else " (descriptive: H0-T is not AWAY)"}')
            # the gap each word has from its control in the localization, for reference
            g = rows(B_GATE)
            print(f'  for reference, session 56 text-frame localization gap (feeling) {fmt(boot_paired(F, lambda w: g[("word", w)]["margin"] - g[("DISO", w)]["margin"]))}')
            if os.path.exists(B_FLOOR):
                Fl = json.load(open(B_FLOOR)); T = [t for t in Fl['trials'] if t['donors']]
                mu = boot_mean([mean([d['eff']['G0'] for d in t['donors']]) for t in T], 5656)
                m = mean([h[('word', w)]['eff']['G0'] for w in F])
                v = 'BEYOND THE FLOOR (AWAY)' if m < mu[1] - EPS else ('BEYOND THE FLOOR (TOWARD)' if m > mu[2] + EPS else 'INSIDE THE FLOOR')
                print(f'F4-T group 0, feeling words {m:+.3f} against the text-frame swap {fmt(mu)} -> {v}')
            if os.path.exists(B_HEADS_CHAT):
                c = rows(B_HEADS_CHAT)
                hc = lambda w: c[('word', w)]['eff']['G0'] - c[('DISO', w)]['eff']['G0']
                ht = lambda w: h[('word', w)]['eff']['G0'] - h[('DISO', w)]['eff']['G0']
                print(f'FRAME-0 (descriptive): HA chat {fmt(boot_paired(F, hc))} ({sum(hc(w) > 0 for w in F)} of 24 toward); '
                      f'text {fmt(boot_paired(F, ht))} ({sum(ht(w) > 0 for w in F)} of 24 toward); text - chat per word {fmt(boot_paired(F, lambda w: ht(w) - hc(w)))}')
            for n in ('G%d' % k for k in range(8)):
                d = boot_paired(F, lambda w, n=n: h[('word', w)]['eff'][n] - h[('DISO', w)]['eff'][n])
                print(f'   descriptive: {n} word - control {fmt(d)}')
            from injection_heads import att_group   # session 54's readout: log(injected/clean) of a group's attention to the sentence
            print('   attention, log ratio injected/clean through a group\'s three heads (descriptive; session 56 chat-frame table for comparison):')
            for l, g in ((12, 0), (13, 0), (13, 1)):
                fw = boot_paired(F, lambda w: att_group(h[('word', w)], l, g))
                fc = boot_paired(F, lambda w: att_group(h[('DISO', w)], l, g))
                print(f'     group {g}, layer {l}: feeling words {fmt(fw)} ({sum(att_group(h[("word", w)], l, g) > 0 for w in F)} of 24 above 0); their controls {fmt(fc)}')
    if os.path.exists(I_GATE):
        i = rows(I_GATE); b = rows(B_GATE)
        if all(('word', w) in i for w in F + K):
            gap = lambda src: (lambda w: src[('word', w)]['margin'] - src[('DISO', w)]['margin'])
            print('\n-- the instruct model, text frame (margin; accuracy)')
            for cls, ws in (('feeling', F), ('objects/ideas', K)):
                for kind in ('word', 'DISO'):
                    print(f'   {cls:13s} {kind:5s} margin {mean([i[(kind, w)]["margin"] for w in ws]):+.3f}  acc {mean([i[(kind, w)]["acc"] for w in ws]):.3f}')
            v1 = boot_paired(F, gap(i)); v2 = boot_paired(K, gap(i))
            print(f'V1-I FEELINGS gap {fmt(v1)}, {sum(gap(i)(w) < 0 for w in F)} of 24 below -> {lab(v1[1], v1[2], "FOUND LESS THAN NOISE", "FOUND MORE THAN NOISE", "LIKE NOISE")}')
            print(f'V2-I OBJECTS AND IDEAS gap {fmt(v2)}, {sum(gap(i)(w) < 0 for w in K)} of 24 below -> {lab(v2[1], v2[2], "FOUND LESS THAN NOISE", "FOUND MORE THAN NOISE", "LIKE NOISE")}')
            v3 = boot_diff([gap(i)(w) for w in F], [gap(i)(w) for w in K])
            print(f'V3-I SINGLED OUT {fmt(v3)} -> {lab(v3[1], v3[2], "FEELINGS SINGLED OUT", "FEELINGS FAVOURED", "NOT SINGLED OUT")}')
            v4 = boot_paired(F, lambda w: gap(b)(w) - gap(i)(w))
            print(f'V4-T BEFORE/AFTER CHAT TRAINING (feeling gap, base - instruct, text frame) {fmt(v4)} -> {lab(v4[1], v4[2], "LARGER IN BASE", "SMALLER IN BASE", "NO DIFFERENCE")}')
            for name, src in (('base', b), ('instruct', i)):
                print(f'   {name} (text): gap / controls\' margin, feeling {mean([gap(src)(w) for w in F]) / mean([src[("DISO", w)]["margin"] for w in F]):+.2f}, '
                      f'objects/ideas {mean([gap(src)(w) for w in K]) / mean([src[("DISO", w)]["margin"] for w in K]):+.2f}')
            for cat in FEEL + KNOWN:
                ws = [w for w in F + K if i[('DISO', w)]['cat'] == cat]
                print(f'   {cat:9s} base gap {mean([gap(b)(w) for w in ws]):+.3f}  instruct gap {mean([gap(i)(w) for w in ws]):+.3f}')
            Q = json.load(open(I_CHAT))
            q = {(r['kind'], r['word']): r for r in Q['rows'] if r['frame'] == 'injected' and r['kind'] in ('word', 'DISO')}
            print(f'FRAME-I (descriptive): instruct feeling gap, text {fmt(v1)}; chat {fmt(boot_paired(F, gap(q)))}; '
                  f'text - chat per word {fmt(boot_paired(F, lambda w: gap(i)(w) - gap(q)(w)))}')
            print(f'   objects/ideas gap, text {fmt(v2)}; chat {fmt(boot_paired(K, gap(q)))}')


def followup():
    """Follow-up (a''): the fourth cell, the instruct model's key swaps and group-0 attention in the text frame."""
    from injection_heads import att_group
    F, K = words_by_class(B_GATE)
    h = rows(I_HEADS); g = rows(I_GATE)
    C = [w for w in F if ('DISO', w) in h]
    print(f'=== follow-up (a\'\'), instruct model, text frame: {len(C)} controls, {sum(("word", w) in h for w in F)} feeling words')
    d = [abs(h[('DISO', w)]['inj_single'] - g[('DISO', w)]['margin']) for w in C]
    print(f'R1-I: mean |single-run margin - C2 margin| {mean(d):.4f} (max {max(d):.4f}) -> {"PASS" if mean(d) <= 0.02 else "FAIL"}')
    g1 = [h[('DISO', w)]['g1_dir'] for w in C]
    print(f'G1-I instrument (controls): mean |batch E - single| {mean(g1):.4f} (max {max(g1):.4f}) -> {"PASS" if mean(g1) <= 0.05 else "FAIL"}')
    if len(C) == 24:
        kb = boot_paired(C, lambda w: h[('DISO', w)]['eff']['KB'])
        gs = {k: boot_paired(C, lambda w, k=k: h[('DISO', w)]['eff']['G%d' % k]) for k in range(8)}
        if kb[1] <= EPS: v = 'NO KEY PUSH'
        elif gs[1][1] > EPS and gs[1][0] >= 0.5 * kb[0]: v = 'GROUP 1 FINDS NOISE'
        else:
            o = [k for k in range(8) if k != 1 and gs[k][1] > EPS and gs[k][0] >= 0.5 * kb[0]]
            v = f'ANOTHER GROUP ({o[0]})' if o else 'SPREAD'
        print(f'HN-I THE NOISE GROUP (24 feeling controls, descriptive): KB {fmt(kb)}; G1 {fmt(gs[1])} -> {v}')
        print('  controls, mean rows: ' + ' '.join(f'{n} {mean([h[("DISO", w)]["eff"][n] for w in C]):+.3f}' for n in NAMES)
              + f' R {mean([mean([h[("DISO", w)]["eff"][r] for r in ("R1", "R2", "R3")]) for w in C]):+.3f}')
        print(f'  row E accuracy (controls) {mean([h[("DISO", w)]["acc_E"] for w in C]):.3f}')
        for l, gg in ((12, 0), (13, 0), (13, 1)):
            print(f'  attention, group {gg}, layer {l}, controls {fmt(boot_paired(C, lambda w: att_group(h[("DISO", w)], l, gg)))}')
    if not all(('word', w) in h for w in F):
        return
    print('\n--- the 24 feeling words')
    g1 = [h[('word', w)]['g1_dir'] for w in F]
    print(f'G1-I instrument (words): mean |batch E - single| {mean(g1):.4f} (max {max(g1):.4f}) -> {"PASS" if mean(g1) <= 0.05 else "FAIL"}')
    print('  feeling words, mean rows: ' + ' '.join(f'{n} {mean([h[("word", w)]["eff"][n] for w in F]):+.3f}' for n in NAMES)
          + f' R {mean([mean([h[("word", w)]["eff"][r] for r in ("R1", "R2", "R3")]) for w in F]):+.3f}')
    print(f'  row E accuracy: feeling {mean([h[("word", w)]["acc_E"] for w in F]):.3f}, their controls {mean([h[("DISO", w)]["acc_E"] for w in F]):.3f}')
    at = lambda src, l=12, gg=0: (lambda w: att_group(src[('word', w)], l, gg) - att_group(src[('DISO', w)], l, gg))
    a = boot_paired(F, at(h))
    print(f'AT-I GROUP 0\'S ATTENTION, layer 12, word - control {fmt(a)}, {sum(at(h)(w) < 0 for w in F)} of 24 below -> '
          + lab(a[1], a[2], 'LOOKS AWAY FROM FEELINGS', 'LOOKS TOWARD FEELINGS', 'NO DIFFERENCE'))
    for l, gg in ((12, 0), (13, 0), (13, 1)):
        print(f'   attention group {gg}, layer {l}: words {fmt(boot_paired(F, lambda w: att_group(h[("word", w)], l, gg)))}, '
              f'controls {fmt(boot_paired(F, lambda w: att_group(h[("DISO", w)], l, gg)))}')
    ha = lambda src: (lambda w: src[('word', w)]['eff']['G0'] - src[('DISO', w)]['eff']['G0'])
    x = boot_paired(F, ha(h))
    print(f'HA-I GROUP 0 (word - its control) {fmt(x)}, {sum(ha(h)(w) < 0 for w in F)} of 24 below -> '
          + lab(x[1], x[2], 'LOOKS AWAY FROM FEELINGS', 'LOOKS TOWARD FEELINGS', 'NO DIFFERENCE'))
    kb = boot_paired(F, lambda w: h[('word', w)]['eff']['KB'])
    print(f'H0-I THE BAND\'S KEYS (feeling words) KB {fmt(kb)} -> {lab(kb[1], kb[2], "AWAY", "TOWARD", "NONE")}')
    hk = boot_paired(F, lambda w: h[('word', w)]['eff']['KB'] - h[('DISO', w)]['eff']['KB'])
    print(f'HK-I THE KEYS\' SHARE (word - its control, KB) {fmt(hk)} -> {lab(hk[1], hk[2], "AWAY FROM FEELINGS", "TOWARD FEELINGS", "NO DIFFERENCE")}')
    for n in ('G%d' % k for k in range(8)):
        print(f'   descriptive: {n} word - control {fmt(boot_paired(F, lambda w, n=n: h[("word", w)]["eff"][n] - h[("DISO", w)]["eff"][n]))}')
    c = rows(I_HEADS_CHAT); b = rows(B_HEADS)
    for name, src in (('instruct, chat frame (session 54)', c), ('base, text frame (S1)', b)):
        print(f'FRAME-H against {name}: AT {fmt(boot_paired(F, at(src)))} there, text-instruct - there per word {fmt(boot_paired(F, lambda w: at(h)(w) - at(src)(w)))}; '
              f'HA {fmt(boot_paired(F, ha(src)))} there, difference {fmt(boot_paired(F, lambda w: ha(h)(w) - ha(src)(w)))}')


if __name__ == '__main__':
    {'check': check, 'summary': summary, 'followup': followup}[sys.argv[1]]()
