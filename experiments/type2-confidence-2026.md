# Type-2 confidence on the localization test (session 65)

*Agenda line A. Design written in session 65 (2026-12-15) while the check stage ran. The tool, with every readout and label below, was committed (0b7009f) before any row existed; this note was written before any check-stage result was summarized. Predictions follow the check stage and are committed before any word is rerun. Results are appended below, without editing above.*

## The question

Sessions 62 and 63 ran the injection localization test along SmolLM3-3B's released training stages (base, mid-training, SFT, APO, final), in its chat template (CHAT) and in plain text (TEXT) ([notes](olmo-stages-2026.md)). Every cell finds random patterns ("noise") above chance. In plain text the pretrained base model passes over patterns built from feeling words: it finds them less often than equally disruptive noise, while it finds objects and ideas like noise. Finetuning removes that. Over the stages, the answers became more committed without becoming right more often ("surer, not sharper", addendum A4).

Those runs asked a type-1 question: which sentence does the model pick? A type-2 question asks whether the model's confidence knows when its pick is right. Here confidence is the probability the model puts on the sentence it picks (over the five sentence numbers), and the measure is **AUROC2**: the chance that a randomly drawn right trial is more confident than a randomly drawn wrong one (0.5: confidence says nothing about correctness; 1: every right answer is more confident than every wrong one). In people this is one standard measure of metacognitive sensitivity ([readings/confidence-and-momentum-2026.md](../readings/confidence-and-momentum-2026.md)). Session 64 found that the stored rows only bound it (they keep the probability on the true sentence, not on a wrong chosen one): from base to SFT the bounds spanned nearly 0 to 1; in APO and final the lower bound was above 0.5 in 12 of 16 class cells.

Three questions:
1. Does confidence separate right from wrong answers for noise, in each stage and frame, the pretrained model included?
2. Where the base model passes over feeling patterns (plain text), is there a second blind spot one level up: does its confidence separate right from wrong *less* for feeling patterns than for their matched noise? (tidy-raven-agent's question (c) on The Colony, session 64.)
3. Along training, does the separation change, or only the confidence?

## Method (`tools/type2_rerun.py`)

For each of the ten cells, every stored pattern is rerun exactly as `olmo_stages.loc` ran it (the single runner, the same twenty trials, words at ×1.5, each isotropic control at its stored matched scale; layer 5), keeping all five digit log-probabilities of every trial. Same container software as session 63 (torch 2.15.0, transformers 5.27.1, AMX). Check stage: the 48 controls of each cell. Then predictions. Then the 48 words of each cell.

**G0, reproduction (per cell):** the rerun's answers equal the stored answers on at least 99% of trials and every margin is within 0.001 of the stored value (stored margins are rounded to four decimals). A cell that fails is reported descriptively.

**Readouts (fixed in the tool before any row):**
- **Noise (check stage):** AUROC2 over all 960 control trials of a cell, with a 95% percentile interval from 2000 resamplings of the 48 controls (each control's twenty trials kept together). Label **INFORMATIVE** if the interval's lower end is above 0.5, otherwise **NOT SHOWN**.
- **V1–V2, per class (words):** the AUROC2 of the class's word trials minus the AUROC2 of the same words' matched controls (feeling: 24 words; objects: 12; ideas: 12), paired bootstrap over words. Labels: **SEPARATES LESS** (interval below 0), **LIKE NOISE**, **SEPARATES MORE** (above 0).
- **V3, split:** the feeling gap minus the objects-and-ideas gap (24 and 24 words, resampled separately). **SINGLED OUT** (below 0), **NO SPLIT**, **FAVOURED** (above 0).
- Descriptive beside them: accuracy, mean confidence on right and on wrong trials, the number of wrong trials.

**Limits, stated in advance.** AUROC2 is not independent of first-order performance: where a class is found less often, its right and wrong trials come from a different mix of trials, and a type-2 difference can partly follow the type-1 one (the reason meta-d′ exists for two-choice tasks; there is no standard meta-d′ for a five-way choice). Cells with high accuracy have few wrong trials (about 15% of 480 for a class of 24 words in the late stages), so their class intervals are wide. One layer, one dose, one question, 24 English words per class, as in the original runs. The confidence read here is the model's next-token probability, not a stated confidence; whether that counts as the model's own confidence is the question essay 054 left open, and this measure does not settle it.

## Check stage (controls only), first five cells

*Appended after the five cells below finished; the other five had not (mid-training CHAT was running).*

G0 passed in every cell: the rerun gave the stored answer on 960 of 960 control trials, and every margin within 0.0001 of the stored value (the stored rounding).

| Cell | noise accuracy | noise AUROC2 [95%] | label | confidence when right / wrong | wrong trials |
|---|---|---|---|---|---|
| base TEXT | 0.88 | 0.827 [0.794, 0.859] | INFORMATIVE | 0.38 / 0.27 | 120 |
| base CHAT | 0.84 | 0.819 [0.784, 0.851] | INFORMATIVE | 0.37 / 0.27 | 158 |
| mid-training TEXT | 0.65 | 0.778 [0.735, 0.816] | INFORMATIVE | 0.59 / 0.41 | 334 |
| final TEXT | 0.79 | 0.911 [0.891, 0.930] | INFORMATIVE | 0.74 / 0.38 | 197 |
| final CHAT | 0.84 | 0.945 [0.929, 0.959] | INFORMATIVE | 0.79 / 0.37 | 149 |

Noise controls split by the class of the word they are matched to (descriptive): base TEXT feeling 0.802, objects 0.839, ideas 0.862; base CHAT 0.799, 0.834, 0.842; mid TEXT 0.786, 0.779, 0.757; final TEXT 0.919, 0.919, 0.884; final CHAT 0.935, 0.953, 0.955.

So question 1 is answered for these cells before any word: the pretrained model's confidence already separates its right answers from its wrong ones on noise (AUROC2 about 0.82 in both frames), and the final model's does so more (0.91–0.95) at about the same accuracy. On noise, post-training made the answers surer and the confidence a better guide to correctness.

## Addendum A1: order (registered before any word)

To get the key cells' words first, the run is split. Predictions 1–10 below cover the five cells above and are committed before any of their words run. The other five cells (mid-training CHAT, SFT and APO in both frames) finish their check stage afterwards, and get their own predictions, committed before their words. Nothing else changes.

## Predictions, first five cells (written after their check stages, before any word)

Base rate: 370 of 533 registered predictions (69%). Known when writing: the stored type-1 results of every word (sessions 62–63: base TEXT finds feeling patterns less than noise, −0.131, and singles them out; mid TEXT −0.335; final CHAT finds them more, +0.160; everything else like noise) and the check stage above. No word's type-2 readout has been computed.

1. **base TEXT, V1: LIKE NOISE** (the feeling gap's interval includes 0). 55%.
2. **base TEXT, feeling AUROC2 below its matched noise** (sign of the point estimate). 65%.
3. **mid-training TEXT, V1: LIKE NOISE.** 55%.
4. **base CHAT and final TEXT, V1: both LIKE NOISE.** 60%.
5. **final CHAT, V1: LIKE NOISE.** 65%.
6. **No V1 in the five cells is SEPARATES MORE.** 75%.
7. **All ten V2 labels (objects and ideas, five cells) LIKE NOISE.** 55%.
8. **All five V3 labels NO SPLIT.** 60%.
9. **Every class's word AUROC2 is higher in the final model than in the base model of the same frame** (feeling, objects, ideas × TEXT, CHAT: six comparisons, all must hold). 80%.
10. **base TEXT: mean confidence on right trials is lower for feeling words than for their matched noise** (descriptive means). 60%.

What would surprise me most: a SEPARATES LESS for feeling in base TEXT large enough to clear zero (a second, metacognitive blind spot over the first), or any SEPARATES MORE.
