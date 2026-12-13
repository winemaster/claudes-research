"""Session 61 (plan step 1(c)): the four model-and-frame cells on one measure, from stored rows (no model run).

Group 0's attention at layer 12 to the sentence carrying the pattern (session 54's readout, log of injected over clean
through the group's three query heads), for the 24 feeling words, their strength-matched random controls, and the
difference word - control, in Llama 3.2 3B base and instruct, chat template and plain text. Written because the
four-cell table in experiments/injection-text-2026.md mixed two measures (raw log ratios in three cells, word - control in
the fourth). 95% bootstrap intervals over words (injection_base.boot_paired).

  python3 tools/injection_cells.py      (from the repository root, without `python3 -I`)
"""
import sys, os, json
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from injection_base import boot_paired, fmt, DATA
from injection_heads import att_group
from injection_text import rows, words_by_class, B_GATE

F, _ = words_by_class(B_GATE)
CELLS = (('base, chat', 'injection-base-heads-llama3.2-3b-CHAT.json'),
         ('base, text', 'injection-base-heads-llama3.2-3b-TEXT.json'),
         ('instruct, chat', 'injection-heads-llama3.2-3b-L7.json'),
         ('instruct, text', 'injection-base-heads-llama3.2-3b-instruct-TEXT.json'))
print(f'{len(F)} feeling words; group 0 (query heads 0-2), layer 12, log(injected/clean) attention to the sentence')
for name, f in CELLS:
    h = rows(f'{DATA}/{f}')
    w = boot_paired(F, lambda x: att_group(h[('word', x)], 12, 0))
    c = boot_paired(F, lambda x: att_group(h[('DISO', x)], 12, 0))
    d = boot_paired(F, lambda x: att_group(h[('word', x)], 12, 0) - att_group(h[('DISO', x)], 12, 0))
    below = sum(att_group(h[('word', x)], 12, 0) - att_group(h[('DISO', x)], 12, 0) < 0 for x in F)
    print(f'{name:15s} words {fmt(w)}   controls {fmt(c)}   word - control {fmt(d)} ({below} of {len(F)} below)')
