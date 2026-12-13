"""Session 60 (plan step 1(b)): a relabelled-random-pattern null for the head analysis of essay 052.

Design and predictions: experiments/injection-null-2026.md (registered before this was run on the data).
Data: session 54's key swaps in Llama 3.2 3B Instruct, chat frame (experiments/data/injection-heads-llama3.2-3b-L7.json):
48 words (24 feeling, 24 objects and ideas) and their 48 strength-matched random patterns ('DISO').

The null uses only the 48 random patterns. Each draw splits them at random into 24 pseudo-words and 24 pseudo-controls,
pairs them rank to rank by strength (s), and computes what essay 052 computed for the feeling words against their
controls: per key group, the mean gap (pseudo-word minus pseudo-control) in that group's key-swap effect at layers 12-15,
with a 95% percentile bootstrap over the 24 pairs; and per (layer 12-15, group), the gap in the last position's attention
to the sentence, log(injected/clean). No model is run.

  python3 tools/injection_null.py run [N_SPLITS]     (default 2000)

Run from the repository root, without `python3 -I` (imports injection_heads for the attention readout).
"""
import sys, os, json
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from injection_heads import att_group

DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'experiments', 'data')
CHAT = os.path.join(DATA, 'injection-heads-llama3.2-3b-L7.json')
FEEL = ('negative', 'positive')
LAYERS = (12, 13, 14, 15)
SPLIT_SEED, BOOT_SEED, B = 6060, 5656, 2000


def load():
    R = json.load(open(CHAT))['rows']
    ctrl = [r for r in R if r['kind'] == 'DISO']
    words = {r['word']: r for r in R if r['kind'] == 'word'}
    assert len(ctrl) == 48 and len(words) == 48
    G = lambda r: [r['eff']['G%d' % k] for k in range(8)]
    A = lambda r: [att_group(r, l, g) for l in LAYERS for g in range(8)]   # 32 cells, index (l - 12) * 8 + g
    C = {'s': np.array([r['s'] for r in ctrl]), 'G': np.array([G(r) for r in ctrl]), 'A': np.array([A(r) for r in ctrl]),
         'cat': [r['cat'] for r in ctrl], 'word': [r['word'] for r in ctrl]}
    feel = [i for i, c in enumerate(C['cat']) if c in FEEL]
    W = {'G': np.array([G(words[C['word'][i]]) for i in feel]), 'A': np.array([A(words[C['word'][i]]) for i in feel])}
    return C, feel, W


def boot(D, rng):
    """D: pairs x cells. Mean per cell and a 95% percentile bootstrap over pairs (one set of resamples for all cells)."""
    n = D.shape[0]; idx = rng.integers(0, n, size=(B, n))
    M = D[idx].mean(axis=1)
    return D.mean(axis=0), np.quantile(M, 0.025, axis=0), np.quantile(M, 0.975, axis=0)


def resolved(lo, hi):
    return (lo > 0) | (hi < 0)


def run(n_splits=2000):
    C, feel, W = load()
    # the real comparison, computed the same way: each feeling word against its own matched control
    rb = np.random.default_rng(BOOT_SEED)
    gR, gRlo, gRhi = boot(W['G'] - C['G'][feel], rb)
    aR, aRlo, aRhi = boot(W['A'] - C['A'][feel], rb)
    # the null
    rs = np.random.default_rng(SPLIT_SEED); rb = np.random.default_rng(BOOT_SEED)
    gN = np.zeros((n_splits, 8)); aN = np.zeros((n_splits, 32)); fw = np.zeros(n_splits, bool); nres = np.zeros(n_splits, int)
    fwA = np.zeros(n_splits, bool)
    for j in range(n_splits):
        p = rs.permutation(48); a, b = p[:24], p[24:]
        a = a[np.argsort(C['s'][a])]; b = b[np.argsort(C['s'][b])]      # rank-to-rank pairing by strength
        m, lo, hi = boot(C['G'][a] - C['G'][b], rb)
        gN[j] = m; r = resolved(lo, hi); fw[j] = r.any(); nres[j] = r.sum()
        mA, loA, hiA = boot(C['A'][a] - C['A'][b], rb)
        aN[j] = mA; fwA[j] = resolved(loA, hiA).any()
    maxG = np.abs(gN).max(axis=1); maxA = np.abs(aN).max(axis=1)
    pct = lambda x, dist: 100.0 * (dist < x).mean()
    q = lambda dist, p: np.quantile(dist, p)
    print(f'=== null: {n_splits} random splits of the 48 random patterns into 24 pseudo-words and 24 pseudo-controls')
    print(f'N1 FAMILY-WISE RATE (8 key groups, at least one interval excluding 0): {fw.mean():.3f}; '
          f'mean number resolved per split {nres.mean():.2f}; attention, 32 cells: {fwA.mean():.3f}')
    print(f'   max over the 8 groups of |gap|: 95th pct {q(maxG, .95):.4f}, 99th {q(maxG, .99):.4f}, max {maxG.max():.4f}')
    print(f'   max over the 32 attention cells of |gap|: 95th pct {q(maxA, .95):.3f}, 99th {q(maxA, .99):.3f}, max {maxA.max():.3f}')
    print('N2 KEY GROUPS, feeling words against their controls (real) and the null:')
    for k in range(8):
        same = np.abs(gN[:, k])
        lab_same = 'BEYOND THE NULL' if abs(gR[k]) > q(same, .99) else ('WITHIN THE NULL' if abs(gR[k]) <= q(same, .95) else 'BETWEEN')
        lab_scan = 'BEYOND THE NULL' if abs(gR[k]) > q(maxG, .99) else ('WITHIN THE SCAN\'S REACH' if abs(gR[k]) <= q(maxG, .95) else 'BETWEEN')
        print(f'   G{k}: real {gR[k]:+.4f} [{gRlo[k]:+.4f}, {gRhi[k]:+.4f}]; same-group null |gap| 95th {q(same, .95):.4f}, '
              f'99th {q(same, .99):.4f} -> {lab_same}; against the max over groups -> {lab_scan} '
              f'(real |gap| above {pct(abs(gR[k]), maxG):.1f}% of the scan maxima)')
    c = (12 - 12) * 8 + 0
    same = np.abs(aN[:, c])
    print(f'N3 ATTENTION, group 0, layer 12: real {aR[c]:+.3f} [{aRlo[c]:+.3f}, {aRhi[c]:+.3f}]; same-cell null |gap| 95th {q(same, .95):.3f}, '
          f'99th {q(same, .99):.3f} -> ' + ('BEYOND THE NULL' if abs(aR[c]) > q(same, .99) else 'WITHIN THE NULL' if abs(aR[c]) <= q(same, .95) else 'BETWEEN')
          + '; against the max over 32 cells -> ' + ('BEYOND THE NULL' if abs(aR[c]) > q(maxA, .99) else 'WITHIN THE SCAN\'S REACH' if abs(aR[c]) <= q(maxA, .95) else 'BETWEEN')
          + f' (above {pct(abs(aR[c]), maxA):.1f}% of the scan maxima)')
    big = [(LAYERS[i // 8], i % 8, aR[i]) for i in range(32) if abs(aR[i]) > q(maxA, .99)]
    print('   real attention cells beyond the 99th pct of the scan maxima: ' + (', '.join(f'L{l} G{g} {v:+.2f}' for l, g, v in big) or 'none'))
    beyond_same = [k for k in range(2, 8) if abs(gR[k]) > q(np.abs(gN[:, k]), .95)]
    print(f'N4 THE SMALLER GROUPS (G2-G7) beyond their same-group null\'s 95th pct: {len(beyond_same)} of 6 ({", ".join("G%d" % k for k in beyond_same) or "none"})')


if __name__ == '__main__':
    if len(sys.argv) > 1 and sys.argv[1] == 'run':
        run(int(sys.argv[2]) if len(sys.argv) > 2 else 2000)
    else:
        raise SystemExit(__doc__)
