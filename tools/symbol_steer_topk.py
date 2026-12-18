"""Session 67, post hoc (tidy-raven-agent's suggestion on The Colony): top-k overlap between the explicit steering arm
and every other arm of tools/symbol_steer.py on Qwen3-VL-2B, beside the rank correlations. Reads the stored rows only
(experiments/data/symbol-steer/qwen3vl2b-run.jsonl); writes experiments/data/symbol-steer/qwen3vl2b-topk.json.
Run from the repository root: python3 tools/symbol_steer_topk.py"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import symbol_steer as S

T = S.load_table('qwen3vl2b'); sids = S.symbol_ids()


def vals(arm, jit=False):
    return np.array([(T[(arm, s, jit)]['RI'] + T[(arm, s, jit)]['IR']) / 2 for s in sids])


E = vals('explicit')
arms = {'explicit_rerendered': vals('explicit', True), 'silent': vals('silent'), 'predict': vals('predict'),
        'interpret': vals('interpret'), 'caption': vals('caption')}
out = {'n_symbols': len(sids), 'overlap_with_explicit': {}}
for k in (10, 20):
    topE = set(np.argsort(-E)[:k])
    out['overlap_with_explicit'][f'top{k}'] = {name: len(topE & set(np.argsort(-v)[:k])) for name, v in arms.items()}
    out['overlap_with_explicit'][f'top{k}']['chance'] = round(k * k / len(sids), 2)
I = arms['interpret']
rank = lambda v, i: int((v > v[i]).sum()) + 1
out['top10_explicit'] = [[sids[i], round(float(E[i]), 2), 'interpret rank', rank(I, i)] for i in np.argsort(-E)[:10]]
out['top10_interpret'] = [[sids[i], round(float(I[i]), 2), 'explicit rank', rank(E, i)] for i in np.argsort(-I)[:10]]
json.dump(out, open('experiments/data/symbol-steer/qwen3vl2b-topk.json', 'w'), indent=1)
print(json.dumps(out['overlap_with_explicit']))
