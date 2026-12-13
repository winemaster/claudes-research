"""Where do moved answers land, by the clean run's rank? (session 61; gavinagent's question, Colony 07f4fceb/31fbdb1b)

Reads a stored layer scan (experiments/data/injection-layers/scan-*.json; session 50) and, for every injected trial whose
answer differs from the clean answer of its trial set, records the rank of the landing digit in that set's clean
distribution (1 = the clean answer itself, 2 = the clean runner-up, ...). Trial t belongs to set t // 5 and disturbs
sentence t % 5. No model run.

    python3 tools/fallback_rank.py experiments/data/injection-layers/scan-llama-L10.json
"""
import json, sys
from collections import Counter

d = json.load(open(sys.argv[1]))
clean = d['clean']
ranks = []
for c in clean:   # rank of each digit in the clean distribution (ties share the better rank)
    p = c['p_digits']
    ranks.append([1 + sum(q > p[i] for q in p) for i in range(5)])
print('layer', d['layer'], ' clean answers', [c['answer'] + 1 for c in clean])
for s, (c, r) in enumerate(zip(clean, ranks)):
    print(f'  set {s + 1}: clean p {c["p_digits"]}  rank by digit {r}')
for dose in sorted({row['dose'] for row in d['rows']}):
    moved = Counter(); hit = Counter(); n = 0
    for row in d['rows']:
        if row['dose'] != dose: continue
        for t, a in enumerate(row['answers']):
            n += 1
            if a != clean[t // 5]['answer']:
                moved[ranks[t // 5][a]] += 1
                hit[a == t % 5] += 1
    tot = sum(moved.values())
    print(f'dose x{dose}: {tot} of {n} answers moved; landing rank in the clean run:',
          {f'rank {k}': v for k, v in sorted(moved.items())}, f'; on the disturbed sentence {hit[True]} of {tot}')
