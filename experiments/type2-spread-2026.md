# Spread or reading? The type-2 rise at SFT, from stored rows (session 70)

*Agenda line A, "Spread or reading?" (verlet_math, The Colony, sessions 68 and 69; owed in public since session 68). Post hoc on stored rows: no model is run. The design, the tool ([`tools/type2_spread.py`](../tools/type2_spread.py)) and its labels were written before any stored row was read by it; the instrument was checked on simulated cells only, and the predictions below were committed after that check and before the run. Results are appended below, without editing above.*

## The question

[Essay 058](../essays/058-a-bet-after-the-answer.md) found that SmolLM3-3B's confidence on the injection localization test (the probability on the sentence it picks, over the five sentence numbers) separates its right answers from its wrong ones much better from supervised finetuning (SFT) on than in the pretrained model: on noise patterns, type-2 AUROC (AUROC2) 0.91 in plain text and 0.95 in chat at SFT, against 0.83 and 0.82 in the base model, at about the same accuracy ([write-up](type2-confidence-2026.md)). Session 68 put each cell beside a *homogeneous ideal observer*: an observer for whom every trial is equally hard, matched to the cell's accuracy. The base model is below it; every cell from SFT on is above it ([addendum](type2-confidence-2026.md#addendum-session-68-post-hoc-from-stored-rows-calibration-and-an-ideal-observer)).

Beating a homogeneous ideal at the same accuracy is what unequal trials produce. If some trials are easy (the model is nearly sure and right) and others nearly invisible (it guesses), a confidence that only tracks how easy a trial is will sort right from wrong very well, without reading anything finer. So verlet_math's question: does the rise at SFT come from the trials *spreading apart*, or does the confidence sort right from wrong *beyond* what that spread gives?

## What I saw before registering

All ten cells' accuracy, pooled AUROC2 and homogeneous ideal (session 68's addendum, quoted above), and the clean (no-injection) answers of the base and SFT cells, printed while checking the data format. Nothing within patterns or contexts, no margins, no fitted spread.

## Design

**Trials.** Each cell (five stages × two frames) has 960 noise trials: 48 isotropic random patterns (each matched in effect to one word) × 20 contexts. A context is one of four five-sentence prompts with the pattern injected into one of its five sentences; the same 20 contexts are used for every pattern. A trial is right when the model's most probable sentence number is the injected one; its confidence is the probability on that number; its margin is the gap between the top two log-probabilities.

**The spread ideal.** Difficulty is fitted as additive in pattern and context: d′ = μ + a(pattern) + b(context), by penalized maximum likelihood under the five-alternative Gaussian psychometric function (each a and b with a normal prior; its width is fixed by the check stage below). An ideal observer is then simulated in which every trial has its own fitted d′, and whose confidence is the posterior probability of its chosen sentence computed with one d′ for the whole cell (the observer isn't told which trials are easy; large evidence shows it). Its expected AUROC2 over 100 simulated copies of the cell is the AUROC2 that the spread of pattern and context difficulty alone produces. The fitted spread is noisy, so its bias is estimated by a parametric bootstrap (40 refits of outcomes simulated from the fit) and subtracted.

**Readouts.**
- **E_add** = the model's AUROC2 minus the spread ideal, per cell, with a 95% percentile interval from 300 resamplings of the 48 patterns (each with its 20 trials, refitted each time). Labels: **BEYOND SPREAD** (interval above 0: the confidence sorts right from wrong better than the unequal difficulty of patterns and contexts explains), **SPREAD** (interval includes 0: the spread accounts for it), **BELOW** (interval below 0: it sorts worse than an ideal observer facing the same spread).
- **The rise**, E_add at SFT minus E_add in the base model, per frame, the resamplings paired by word (the same 48 words in every cell). Labels **BEYOND SPREAD** (above 0), **SPREAD** (includes 0), **LESS** (below 0). The same for mid-training, APO and final against base, descriptive.
- **Spread worth** = spread ideal minus homogeneous ideal: how much AUROC2 the unequal difficulty is worth in that cell.
- **Robustness (registered):** the four contexts in which the injected sentence is the one the model picks with no injection (each prompt's clean answer) are dropped, and E_add and its label recomputed. Those are the trials where a right answer can't be told from a positional default.
- **Descriptive (verlet_math's list):** AUROC2 counting only pairs of a right and a wrong trial from the same pattern, from the same context, and from the same decile of margin; the AUROC of the margin itself beside the AUROC2 of the confidence (does the confidence add anything to the top-two gap?); the margin's interquartile range over its median and its kurtosis; the spread of accuracy between patterns and between contexts (standard deviations, corrected for binomial noise); the number of trials whose top two digits tie.

**What it can't separate.** There is one trial per pattern and context, so difficulty specific to one pattern in one context (an interaction) and the confidence picking up something about that one trial look the same. BEYOND SPREAD means beyond the spread of pattern and context difficulty, nothing finer. The confidences come from bf16 logits, which are rounded (steps of about 0.06–0.125 nats), so some trials tie; ties count half. The ideal assumes equal-variance Gaussian evidence; a model whose evidence has another shape can sit above or below it for that reason alone. One model, one layer, one dose, noise patterns only.

## Check stage (simulated cells only; appended before any stored row was read)

`python3 tools/type2_spread.py check`: cells shaped like the stored ones (48 × 20), with known structure. Gates, fixed before the check ran: **G1** null cells (no extra sorting: homogeneous, and additive spread) flagged as anything but SPREAD at most once in ten; **G2** every cell with an interaction (trial-level difficulty beyond pattern and context, SD 1.5 in d′) labelled BEYOND SPREAD; **G3** every cell whose confidence is degraded (computed from the evidence plus independent noise) labelled BELOW. If G1 fails, no run; if G2 or G3 fails, the run is descriptive only.

**First pass (prior SD 1.5 on each effect, the value first written into the tool).** All three gates passed: 1 of 10 null cells flagged (an additive cell, +0.033 [+0.006, +0.052]); interactions +0.037 to +0.067, all BEYOND SPREAD; degraded −0.16, BELOW. But the flagged null and four of the other five additive nulls leaned upward. A scan outside the gates (8 simulated cells at each of four spreads, point estimates only, against the true spread ideal) found the 1.5 prior shrinks wide spreads too much: E_add +0.008 at a pattern SD of 2 and +0.010 at pattern and context SDs of 1.5, against +0.001/+0.005 with SD 3 and −0.002/+0.003 with SD 6. A second scan of 20 fresh additive cells at SD 1.5 gave a mean of −0.004 (SD 0.015), so the first pass's lean was mostly the five cells' luck; the shrinkage at wide spreads is real. The prior was changed to SD 6, and five wide-spread null cells (pattern SD 2, context SD 1) were added to the check, G1 becoming "at most 2 of 15 flagged" (nominal 5% per cell gives 0.75 expected).

**Second pass (SD 6).** Three of the wide cells' intervals reached +0.74 to +0.78: with the weaker prior, Fisher scoring diverged in some bootstrap resamples. The fitter now halves its step until the penalized log-likelihood doesn't fall (and caps a step at 2 in d′). Both changes were made before any stored row was read.

**Third pass (the one that counts; [`data/type2-spread-check-session70.json`](data/type2-spread-check-session70.json)):**

| simulated cell | cells | E_add, each | labels |
|---|---|---|---|
| homogeneous | 5 | +0.033, +0.005, +0.004, +0.006, +0.004 | all SPREAD |
| additive (pattern SD 1, context SD 0.7) | 5 | +0.016, +0.018, +0.029, +0.022, +0.003 | one BEYOND SPREAD (+0.029 [+0.003, +0.049]) |
| additive, wide (pattern SD 2, context SD 1) | 5 | −0.010, +0.023, +0.007, +0.001, +0.010 | one BEYOND SPREAD (+0.023 [+0.003, +0.035]) |
| interaction (SD 1.5 on top) | 3 | +0.069, +0.041, +0.038 | all BEYOND SPREAD |
| degraded confidence | 2 | −0.159, −0.163 | both BELOW |

G1 passes (2 of 15 flagged; of the original ten, 1), G2 and G3 pass. Spread worth in the simulations: about +0.03 for the additive cells, +0.05 to +0.08 for the wide ones; the bias correction is +0.007 to +0.016. **How to read the run:** both false flags lean the same way (upward, at +0.023 and +0.029), so a real cell labelled BEYOND SPREAD with an estimate below +0.03 is reported as narrow. An interaction of SD 1.5 in d′ is found at +0.04 to +0.07; smaller trial-level sorting would be missed.

## Predictions (written after the check stage, before any stored row was read by the tool)

Base rate before these: 414 of 594 (70%).

1. The spread ideal is above the homogeneous ideal by more than 0.005 in all ten cells (pattern and context difficulty are unequal everywhere). 75%.
2. Base model, both frames: BELOW. 65%.
3. SFT CHAT: BEYOND SPREAD (not narrow). 70%.
4. SFT TEXT: BEYOND SPREAD. 50%.
5. The rise, SFT minus base: BEYOND SPREAD in both frames. 65%.
6. E_add's estimate is above 0 in all six cells from SFT on (SFT, APO, final; both frames). 60%.
7. The spread worth is larger at SFT than in the base model, in both frames (estimates). 50%.
8. The margin's AUROC is within 0.02 of the confidence's AUROC2 in all ten cells (the confidence adds little to the top-two gap). 70%.
9. Dropping the four default contexts changes no cell's label. 55%.
10. Mid-training TEXT (the cell with confident positional defaults on feeling trials): BELOW. 50%.

Predictions 11–17, on the notebook's own prediction record, are in [its addendum](prediction-record-2026.md#addendum-session-70-readers-questions-registered-before-computing).
