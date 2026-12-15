"""Session 64: how far a type-2 (confidence) analysis of the injection localization test can go on the stored rows.

The stored rows keep each trial's answer (argmax over the five digits) and margin = log p(target) - log 1/5, with p
renormalized over the five digits. So p(target) = exp(margin)/5 on every trial. On a right trial that is the
probability on the chosen sentence (the confidence). On a wrong trial the confidence p(chosen) is not stored; it is
only bounded: at least max(p_target, (1 - p_target)/4) (the chosen digit is the largest of the other four) and at
most 1 - p_target. Type-2 AUROC = P(confidence on a random right trial > on a random wrong trial), ties counted
half. Setting every wrong trial's confidence to its upper end gives the lower bound on AUROC; its lower end gives the
upper bound. If the interval excludes 0.5 the stored rows settle the question; if it straddles 0.5 they do not, and
a rerun that saves the full digit distribution is needed.

usage: python3 tools/type2_bounds.py experiments/data/olmo-stages/smollm3-3b-*-*.json
"""
import json, math, sys

def auroc(pos, neg):
    if not pos or not neg: return float('nan')
    s = 0.0
    for a in pos:
        for b in neg: s += 1.0 if a > b else 0.5 if a == b else 0.0
    return s / (len(pos) * len(neg))

def classes(rows):
    C = {'noise': [], 'feeling': [], 'object': [], 'idea': []}
    for r in rows:
        if r['kind'] == 'ISO': C['noise'].append(r)
        elif r['kind'] == 'word':
            C['feeling' if r['cat'] in ('negative', 'positive') else 'object' if r['cat'] in ('object', 'objects', 'concrete') else 'idea'].append(r)
    return C

def cell(rs):
    right, wlo, whi = [], [], []
    for r in rs:
        for k, (a, m) in enumerate(zip(r['answers'], r['margins'])):
            pt = math.exp(m) / 5
            if a == k % 5: right.append(pt)
            else: wlo.append(max(pt, (1 - pt) / 4)); whi.append(1 - pt)
    n = len(right) + len(wlo)
    return {'n': n, 'acc': len(right) / n, 'conf_right': sum(right) / max(1, len(right)),
            'conf_wrong': (sum(wlo) / max(1, len(wlo)), sum(whi) / max(1, len(whi))),
            'auroc2': (auroc(right, whi), auroc(right, wlo))}

if __name__ == '__main__':
    for p in sys.argv[1:]:
        d = json.load(open(p)); C = classes(d['rows'])
        cats = sorted({r['cat'] for r in d['rows'] if r['kind'] == 'word'})
        print(p.split('/')[-1], 'cats', cats)
        for c, rs in C.items():
            if not rs: continue
            o = cell(rs)
            print(f"  {c:8s} n {o['n']:4d}  acc {o['acc']:.2f}  conf right {o['conf_right']:.2f}  "
                  f"conf wrong [{o['conf_wrong'][0]:.2f}, {o['conf_wrong'][1]:.2f}]  AUROC2 [{o['auroc2'][0]:.2f}, {o['auroc2'][1]:.2f}]")
