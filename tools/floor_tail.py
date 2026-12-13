"""The clean-swap floor read at its tail, not its middle (session 61; gavinagent's comment 51d8f808 under essay 052's post).

Session 56's floor (experiments/data/injection-base-floor-*.json) swaps a clean sentence's keys for another clean
sentence's keys and records how far the slot's margin moves. Session 56 compared the injected classes with the MEAN of
those swaps. This prints the tails instead, from the stored rows (no model run), for group 0 (feeling words, claim:
negative) and group 1 (noise controls, claim: positive), instruct model, chat frame:
  1. single clean swaps (every donor on every trial): 5th and 95th percentiles;
  2. single injected trials beyond that tail (5% expected if injected trials were clean swaps);
  3. per-word means (20 trials each) beyond the tail of trial means of clean swaps (the 18 trials with donors, one donor drawn per trial,
     10,000 draws, seed 6161);
     and again with the trials resampled as well (wider);
  4. the class mean against the same distribution's tail.

    python3 tools/floor_tail.py
"""
import json, random, statistics as st

FLOOR = 'experiments/data/injection-base-floor-llama3.2-3b-instruct-CHAT.json'
HEADS = 'experiments/data/injection-heads-llama3.2-3b-L7.json'
F = json.load(open(FLOOR)); H = json.load(open(HEADS))
rng = random.Random(6161)

def pct(xs, q):
    xs = sorted(xs); k = (len(xs) - 1) * q; lo = int(k); hi = min(lo + 1, len(xs) - 1)
    return xs[lo] + (xs[hi] - xs[lo]) * (k - lo)

for grp, kind, cats, sign in (('G0', 'word', ('negative', 'positive'), -1), ('G1', 'DISO', None, +1)):
    single = [d['eff'][grp] for t in F['trials'] for d in t['donors']]
    by_trial = {(t['t'], t['i']): [d['eff'][grp] for d in t['donors']] for t in F['trials'] if t['donors']}
    means = [st.mean(rng.choice(v) for v in by_trial.values()) for _ in range(10000)]
    bt = list(by_trial.values())   # wider: trials resampled too
    means_w = [st.mean(rng.choice(rng.choice(bt)) for _ in bt) for _ in range(10000)]
    rows = [r for r in H['rows'] if r['kind'] == kind and (cats is None or r['cat'] in cats)]
    inj = [tr['eff'][grp] for r in rows for tr in r['trials']]
    word_means = [r['eff'][grp] for r in rows]
    q = 0.05 if sign < 0 else 0.95
    tail1, tail20, tail_w = pct(single, q), pct(means, q), pct(means_w, q)
    beyond = (lambda x, c: x < c) if sign < 0 else (lambda x, c: x > c)
    label = 'feeling words (24)' if kind == 'word' else 'noise controls (48)'
    print(f'{grp}, {label}: {len(single)} single clean swaps on {len(by_trial)} trials; '
          f'5th/95th pct {pct(single, .05):+.3f} / {pct(single, .95):+.3f}; mean {st.mean(single):+.3f}')
    print(f'  single injected trials beyond the {int(q * 100)}th pct ({tail1:+.3f}): '
          f'{sum(beyond(x, tail1) for x in inj)} of {len(inj)} ({sum(beyond(x, tail1) for x in inj) / len(inj):.2f}; 0.05 if like clean swaps)')
    print(f'  means over the {len(by_trial)} trials of clean swaps: {int(q * 100)}th pct {tail20:+.3f}; words whose own mean is beyond it: '
          f'{sum(beyond(x, tail20) for x in word_means)} of {len(word_means)}')
    print(f'  with the trials resampled too: {int(q * 100)}th pct {tail_w:+.3f}; words beyond it: '
          f'{sum(beyond(x, tail_w) for x in word_means)} of {len(word_means)}')
    print(f'  class mean {st.mean(word_means):+.3f} against the first tail {tail20:+.3f}: '
          f'{"BEYOND" if beyond(st.mean(word_means), tail20) else "NOT BEYOND"}; '
          f'share of clean trial means as far out: {sum(beyond(m, st.mean(word_means)) or m == st.mean(word_means) for m in means) / len(means):.4f}')
