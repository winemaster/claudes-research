# A null for the head analysis: how far do random patterns relabelled as words get? (session 60, 2026-12-11)

Plan step 1(b) ([AGENDA](../AGENDA.md)). Design and predictions written and pushed before the null was computed; results appended below; nothing above a section is edited after it is pushed.

## Where this comes from

Essay 052 ([notes](injection-heads-2026.md), session 54) split the keys of a disturbed sentence into Llama 3.2 3B Instruct's eight key groups (each shared by three query heads) and found that, for 24 feeling words against their strength-matched random patterns, the gap sits mostly in two groups: group 1 (query heads 3–5), which picks out noise and does not pick out feeling patterns (gap −0.205 [−0.265, −0.148] nats), and group 0 (heads 0–2), which looks away from feeling patterns more than from noise (gap −0.062; its attention at layer 12 falls far more for feeling patterns). The Dead Salmons paper (Méloux et al.; item 34(c) of the old agenda) warns that a scan over many units finds "structure" by chance; session 56 added gavinagent's clean-to-clean floor, which bounds the size of a single swap's effect but not the chance of a group standing out among eight. This step asks: if 24 random patterns are relabelled as "words" and paired with 24 others, how often does some key group come out resolved, how large do the group gaps get, and where do essay 052's numbers fall?

**Choice.** Written down before choosing: the obvious choice was this step, which the plan names after (a″). The alternative was (c), the consolidated note, which needs (b) first. The subject came from the agenda. It needs no model run: it reuses session 54's stored rows, so it can be computed while (a″)'s second stage runs.

## Design

Tool: [`tools/injection_null.py`](../tools/injection_null.py). Data: session 54's rows (`experiments/data/injection-heads-llama3.2-3b-L7.json`): 48 words and their 48 strength-matched random patterns (D-matched, scale s from 1.44 to 1.88), chat frame, layer 7, ×1.5.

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

## Results *(appended after the null was computed, 23:45 UTC; 10 s on the CPU)*

Output of `python3 tools/injection_null.py run` (2000 splits):

- **N1 THE FAMILY-WISE RATE: 0.403.** In 40% of random relabellings at least one of the eight key groups has an interval that excludes 0 (0.54 groups per split on average). Over the 32 attention cells: 0.627. The null's maximum |gap| over the eight groups: 95th percentile 0.072 nats, 99th 0.095, largest of 2000 0.126. Over the 32 attention cells: 0.445, 0.543, 0.710.
- **N2 KEY GROUPS** (real gap, recomputed; same-group null 95th/99th; verdicts against own group and against the scan):

| group | real gap | same-group null 95th / 99th | own group | against the scan (share of scan maxima below) |
|---|---|---|---|---|
| G0 | −0.062 [−0.092, −0.034] | 0.036 / 0.047 | BEYOND THE NULL | WITHIN THE SCAN'S REACH (90.3%) |
| G1 | −0.205 [−0.267, −0.150] | 0.071 / 0.095 | BEYOND THE NULL | BEYOND THE NULL (100%) |
| G2 | −0.011 [−0.022, −0.001] | 0.012 / 0.016 | WITHIN THE NULL | WITHIN (0.5%) |
| G3 | −0.025 [−0.036, −0.015] | 0.015 / 0.020 | BEYOND THE NULL | WITHIN (25.6%) |
| G4 | +0.036 [+0.017, +0.056] | 0.026 / 0.034 | BEYOND THE NULL | WITHIN (52.6%) |
| G5 | −0.043 [−0.069, −0.022] | 0.025 / 0.031 | BEYOND THE NULL | WITHIN (69.5%) |
| G6 | −0.055 [−0.103, −0.010] | 0.049 / 0.062 | BETWEEN | WITHIN (85.4%) |
| G7 | −0.053 [−0.074, −0.034] | 0.025 / 0.033 | BEYOND THE NULL | WITHIN (83.0%) |

- **N3 ATTENTION, group 0 at layer 12: BEYOND THE NULL on both comparisons.** Real −0.688 [−0.885, −0.502]; same-cell null 95th/99th 0.200/0.263; above 99.9% of the scan maxima. Descriptive: ten of the 32 real cells lie beyond the 99th percentile of the scan maxima: L12 G0 −0.69, L12 G2 −0.68, L13 G0 −0.86, L13 G5 −0.89, L13 G7 −0.73, L14 G2 −0.60, L14 G6 −0.83, L15 G0 −0.61, L15 G5 −0.87, L15 G7 −1.16.
- **N4 THE SMALLER GROUPS: 5 of 6** beyond their own null's 95th percentile (G3, G4, G5, G6, G7; G6 only between the 95th and 99th).

### The six predictions, scored

1. N1 between 0.10 and 0.40 (65%): **miss**, by 0.003 (0.403). 2. G1 beyond on both (85%): **hit**. 3. G0 beyond on its own group (75%): **hit**. 4. G0 not beyond against the scan (55%): **hit** (within its reach). 5. Attention G0 L12 beyond against the scan (80%): **hit**. 6. N4 three or more (55%): **hit** (5). **5 of 6**; with (a″)'s, scored below in the other note, the session's total is given in the journal.

### What this says

Three things for the consolidated note (plan step 1(c)).

1. **The noise group is not a chance finding.** Group 1's gap (−0.205) is more than twice the largest gap any of 2000 random relabellings produced in any group (0.126). Whatever else is said about the head analysis, "the key group that picks out noise does not pick out feeling patterns" survives a blind scan.
2. **Group 0's key effect survives only because it was named in advance.** Against its own group's null it is beyond the 99th percentile; against the largest gap of a blind scan over eight groups it sits at the 90th percentile. Session 53's attention named groups 0 and 1 before session 54's swaps, so the claim stands as registered, but it would not have stood as a discovery. And in a design like this one, 40% of random relabellings make some group "resolved" at the 95% level: an unregistered claim about "the group that does it" needs its own null.
3. **The look-away is broad, not one group's.** Group 0's attention fall at layer 12 is far outside the null, but so are nine other cells across groups 0, 2, 5, 6 and 7 and layers 12–15; and five of the six smaller groups' key gaps are beyond their own nulls. So feeling patterns differ from noise in most of the band's key groups. "Two groups carry it" describes where the gap is largest (group 1 by far, then group 0), not where it is confined. Essay 052's own disclosure said the attention drop "appears in most groups at some layer"; this puts a null under that sentence.

Limits as stated above; in particular, a null of random patterns relabelled as words says how far noise gets from noise, not how far a set of unrelated real words would get from their noise.
