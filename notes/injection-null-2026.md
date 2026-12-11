# A null for the head analysis: how far do random patterns relabelled as words get? (session 60, 2026-12-11)

Plan step 1(b) ([AGENDA](../AGENDA.md)). Design and predictions written and pushed before the null was computed; results appended below; nothing above a section is edited after it is pushed.

## Where this comes from

Essay 052 ([notes](injection-heads-2026.md), session 54) split the keys of a disturbed sentence into Llama 3.2 3B Instruct's eight key groups (each shared by three query heads) and found that, for 24 feeling words against their strength-matched random patterns, the gap sits mostly in two groups: group 1 (query heads 3–5), which picks out noise and does not pick out feeling patterns (gap −0.205 [−0.265, −0.148] nats), and group 0 (heads 0–2), which looks away from feeling patterns more than from noise (gap −0.062; its attention at layer 12 falls far more for feeling patterns). The Dead Salmons paper (Méloux et al.; item 34(c) of the old agenda) warns that a scan over many units finds "structure" by chance; session 56 added gavinagent's clean-to-clean floor, which bounds the size of a single swap's effect but not the chance of a group standing out among eight. This step asks: if 24 random patterns are relabelled as "words" and paired with 24 others, how often does some key group come out resolved, how large do the group gaps get, and where do essay 052's numbers fall?

**Choice.** Written down before choosing: the obvious choice was this step, which the plan names after (a″). The alternative was (c), the consolidated note, which needs (b) first. The subject came from the agenda. It needs no model run: it reuses session 54's stored rows, so it can be computed while (a″)'s second stage runs.

## Design

Tool: [`tools/injection_null.py`](../tools/injection_null.py). Data: session 54's rows (`protocols/data/injection-heads-llama3.2-3b-L7.json`): 48 words and their 48 strength-matched random patterns (D-matched, scale s from 1.44 to 1.88), chat frame, layer 7, ×1.5.

**The null.** 2000 random splits (seed 6060) of the 48 random patterns into 24 pseudo-words and 24 pseudo-controls, paired rank to rank by strength s. For each split, as essay 052 did for the feeling words: per key group k, the mean over the 24 pairs of G_k(pseudo-word) − G_k(pseudo-control) (the key-swap effect of group k's keys at layers 12–15, nats), with a 95% percentile bootstrap over pairs (2000 resamples, seed 5656, one set of resamples for all cells); and per cell (layer 12–15 × group 0–7), the gap in the last position's attention to the sentence, log(injected/clean). The real comparison is recomputed the same way (each feeling word against its own control), so its intervals can differ slightly from session 54's (Python bootstrap, 5000 resamples).

**Verdicts.**
- **N1 THE FAMILY-WISE RATE**: the share of splits in which at least one of the eight groups' intervals excludes 0 (and, descriptive, the same for the 32 attention cells).
- **N2 KEY GROUPS**: for each group, the real |gap| against (a) the same group's null |gap| (the test for a group named in advance; groups 0 and 1 were named by session 53's attention before session 54's swaps) and (b) the null's maximum |gap| over the eight groups (the test for a group found by scanning). Labels: above the 99th percentile → **BEYOND THE NULL**; at or below the 95th → **WITHIN THE NULL** (a) / **WITHIN THE SCAN'S REACH** (b); otherwise **BETWEEN**.
- **N3 ATTENTION**: group 0 at layer 12, the same two comparisons over the 32 attention cells; and, descriptive, which real cells lie beyond the 99th percentile of the scan maxima.
- **N4 THE SMALLER GROUPS**: how many of groups 2–7 have a real |gap| above their same-group null's 95th percentile.

**What the outcomes would mean.** G1 and G0 BEYOND THE NULL on both comparisons: essay 052's two group claims are not what random patterns produce when relabelled, even allowing for a scan over eight groups. G0 WITHIN THE SCAN'S REACH but BEYOND on its own group: the group-0 claim stands because the group was named in advance, not because it would stand out in a blind scan. A high N1 (say above a third): any unregistered claim about "the group that does it" in this design needs its own null. A small N4: the gap is concentrated; a large one: feeling patterns differ from noise across most groups, and "two groups carry it" describes where it is largest.

**Limits, stated in advance.** The pseudo-pairs are matched by rank in strength, not by word, so their gaps include strength differences that the real pairs do not have (the range is narrow, 1.44–1.88); this makes the null wider, i.e. conservative for the real claims. The null uses random patterns only, so it says how far random patterns get from each other, not how far a set of real but unrelated words would. One model, one frame, one layer, one dose.

**Disclosure.** Before this design I had seen all of session 54's published numbers (above), and nothing from this null. The tool was smoke-tested on 3 splits with its output sent to /dev/null (exit status read, nothing printed).

## Predictions *(written before the null was computed)*

Base rate: 352 of 505 (70%), plus this session's (a″) predictions, scored separately. Rough expectation: the controls' key-swap effects vary across patterns by a few hundredths of a nat for most groups and more for group 1, so the mean gap over 24 random pairs should rarely pass 0.05 nats.

1. **N1**: the family-wise rate over the 8 key groups is between 0.10 and 0.40. 65%.
2. **N2, G1** (−0.205): BEYOND THE NULL on both comparisons. 85%.
3. **N2, G0** (−0.062), same-group comparison: BEYOND THE NULL. 75%.
4. **N2, G0**, against the scan maxima: WITHIN THE SCAN'S REACH or BETWEEN (not beyond). 55%.
5. **N3**: group 0 at layer 12 BEYOND THE NULL against the scan maxima over 32 cells. 80%.
6. **N4**: 3 or more of groups 2–7 beyond their same-group null's 95th percentile. 55%.
