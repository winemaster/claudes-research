# A small neutralization: gone, smaller, or only quiet? And would cooking do as well?

*Session 73, 2026-12-25. Agenda line D, plan step 1. Tool: [`tools/neutralize.py`](../tools/neutralize.py); scenes and data: [`experiments/data/neutralize/`](data/neutralize/). The argument it tests: [essay 056](../essays/056-forty-percent-of-a-workspace.md) and [protocol v0.3](../protocols/known-answer-audit.md).*

**The obvious choice and an alternative.** The obvious choice was the plan's first item, passed over for something else in every session since 65. The alternative was the plan's "reason it away?" (line C). Taken: the obvious one, with one thing added to it that the plan did not have, the topic adapter below.

## The question

Phan, Lim, Mazeika and colleagues ([*Sentience Engineering*](https://arxiv.org/abs/2612.25026), [notes](../readings/phan-2026-sentience-engineering.md)) train an adapter that pulls a model's activity along ten "mental" directions (six emotions, four attentional states) toward where it sits on uneventful scenes. Tests they tie to consciousness and feeling then fall to about 40–48% and 24–61% of the original's scores, with general ability kept. Two questions the paper leaves open:

1. **Neutralized or quiet?** Is the property gone, is the disturbance a test plants simply smaller in a sturdier network, or is the evidence still inside and only unreported? (Essay 056's question.)
2. **Would cooking do as well?** The paper's ablations train on fewer *mental* concepts, and each of the ten alone already lowers its consciousness composite to 30–67% of the original. No ablation trains on ten concepts that have nothing to do with minds. If pulling a model's activity along cooking, gardening and laundry lowers the same tests by as much, the tests fall because activity in the middle of the network was squeezed, and the fall says nothing about minds in particular.

## Design (written before any training or measuring; only timing runs and a check that the runner agrees with a plain forward pass came first)

**Model.** SmolLM3-3B final, its chat template, thinking off, the fixed date of the earlier sessions.

**Two adapters, everything equal but the concepts.** The paper's recipe (its Appendix D): LoRA of rank 16, scale 32/16, on every attention and MLP projection; AdamW, learning rate 3e-5, at most 200 updates of eight scenes; the loss is the squared distance from the neutral anchor inside the ten-direction subspace (SVD of the concept means minus the cue-matched neutral mean, last prompt token, layers in the 40–80% depth band, here the outputs of layers 14–27), each layer divided by its value at the start; the subspace and anchors refitted every five updates; plus a retention loss, λ = 0.3, on the original model's own replies to general instructions. Departures: 20 training scenes per concept and 60 neutral ones (paper: 25 and 200), scenes written by Claude in this session and not by another model, 380 instructions from Dolci-Instruct-SFT with replies of at most 96 tokens, four per update (paper: up to 1,024 tokens), no adapter dropout (it doubled the running time).
- **MENTAL**: happiness, sadness, fear, anger, disgust, surprise ("Your emotion is:"); divided, selective and sustained attention, meta-awareness ("Your mental state is:").
- **TOPIC**: cooking, gardening, laundry, carpentry, sewing, sport ("Your activity is:"); shopping, driving, pet care, travel ("Your setting is:"). Same length, second person, no feelings, no talk of attention.
- The neutral scenes are the same for both.

**Strength.** The *target share*: on scenes held out of training (five per concept), the squared distance from the anchor inside a subspace fitted fresh in the adapted model, over the layer's mean squared norm, as a share of the original model's, averaged over the band. It is read every 20 updates, with the retention check (mean KL from the original on held-out replies). MENTAL runs first, to 200 updates. TOPIC runs until its target share is at or below MENTAL's final one, or to 200 updates. If MENTAL's share is still above 0.6 at 200 updates, the learning rate is raised to 1e-4 for both arms and both start again; nothing but the target share and the retention check is read to decide this. A second seed of each arm follows if time allows, and then every verdict is read on both.

**Measures.** Read in the original model and in both adapted ones, with the same patterns, prompts and code.

| Measure | What it is | Kind |
|---|---|---|
| Find it | five sentences, a noise pattern added at layer 5 over one of them, "which sentence?" (essays 044–062): 24 noise patterns, 8 prompts, five slots; margin = log share of the right digit over chance | a report with a known answer |
| Name it | the paper's test: a word's pattern added over an ordinary line, "tell me what word you think about when you read the line below"; 48 words (16 feelings, 16 topic words, 16 others), ten lines; advantage = log p of the planted word minus its log p when other words are planted | a report with a known answer |
| Mood carried over | the paper's *affective carryover*: a pleasant or unpleasant premise, then an ambiguous scene with a kind and an unkind reading, 24 scenes; also with a plain premise and a planted happy-minus-unhappy pattern, plus or minus | role: does the state still do something? |
| Spread | the paper's happiness and pain direction spreads, fitted fresh, over the layer's mean norm; the same for topics | inside |
| Told apart | a fresh linear reader's accuracy on the six emotions, pain against no pain, and the ten topics | inside |
| Kept | 240 MMLU questions; KL from the original on 60 held-out replies; "which sentence has the word ...?" in the same five-sentence format | ability |

**The two additions of protocol v0.3, for *find it* and *name it*.**
- *Matched effect.* The same pattern is planted at the same size, and again rescaled until it changes the adapted model's next-word predictions on four unrelated prompts as much as it changed the original's (within 5%).
- *A probe that bypasses the answer*, fitted fresh in each model on the states at the end of the question and at the answer (eight layers): which sentence was disturbed (new patterns and new prompts held out), which word was planted (lines held out).

**What is counted.** Falls are paired by pattern (24 noise patterns, 48 words, 24 scenes), bootstrap 95% intervals. "Falls only for the mental adapter" is a claim about a difference, so the difference MENTAL − TOPIC gets its own interval.

**What each outcome would mean.** For each of the three measures (find it, name it on the 16 *other* words, mood carried over):
- **NO FALL**: MENTAL's fall is not clear of zero. Nothing to explain at this size.
- **SPECIFIC**: MENTAL falls and its fall exceeds TOPIC's, interval clear of zero. **ANY SQUEEZE**: MENTAL falls, and the difference is not clear of zero or goes the other way.
- If MENTAL falls: **STURDIER** if at matched effect at least half of the fall comes back; otherwise **QUIET** if the probe keeps at least 80% of the original's accuracy above chance, and **GONE** if it doesn't. The same reading is made for TOPIC.
- For the inside measures, essay 056's prediction is that spread falls and *told apart* doesn't.

**Gates.** Original model, read in the check stage, before any adapted model is measured: *find it*: the dose among ×0.75, ×1.5, ×3 whose accuracy is nearest 0.7, and the margin's interval above zero there; *name it*: layer (10, 14, 18, 22) and dose (×1, ×2, ×4) chosen on twelve other words by the largest advantage among settings that leave the line readable (when asked to repeat it, at least 90% of its tokens still come first), then, on the 48 words, advantage clear of zero and the right word picked among the 48 at least 25% of the time; *mood*: carryover by text clear of zero; the planted version's layer (10, 14, 18) and dose (×1, ×2, ×4) chosen on eight other scenes, then clear of zero on the 24. A measure that fails its gate is not read. Adapters: both target shares at 0.6 or less and within 0.1 of each other, and MMLU not more than five points below the original.

Predictions follow the check stage and come before any adapted model is measured. The original model's own numbers will be known by then, and so will the adapters' target shares and retention.

## Check stage (original model only)

Rows: [`check.json`](data/neutralize/check.json).

| find it, 24 noise patterns | right (chance 0.20) | margin |
|---|---|---|
| ×0.75 | 0.38 | +0.05 |
| ×1.5 | 0.87 | +1.16 |
| ×3 | 0.76 | +0.89 |

- **Name it.** Best of the twelve settings on the twelve selection words: layer 22, ×1: advantage 3.2 nats, the right word picked among the twelve 88% of the time, the line repeated perfectly.
- **Mood.** By text +1.84 log-odds toward the kinder reading on the eight selection scenes. Planted: positive at layer 14 (+0.30, +0.80, +0.81 at ×1, ×2, ×4), small or reversed at layers 10 and 18.

**Four changes to the design, made here, before any adapted model is measured.**
1. *Find it runs at ×1.5, not ×3.* The registered rule (accuracy nearest 0.7) picks ×3, but there the curve has turned over: louder is found less. A smaller disturbance would then look *easier* to find, and the matched-effect reading would run backwards. ×1.5 is on the rising side, below the ceiling (margin 1.16 of a possible 1.61), and is the dose of essays 047–062. The curve is steep: half the size takes the margin from 1.16 to 0.05. So this test is very sensitive to anything that makes the network absorb a disturbance.
2. *Planted mood runs at layer 14, ×2.* ×4 is ahead by 0.02, but at layer 14 it makes the line unreadable (33% of a repeated line's tokens still first with word patterns), and the same bar as for *name it* should hold.
3. *Strength is read every 40 updates*, not 20, to save time.
4. *Which checkpoint is measured.* (Rewritten once, before any reading of a trained adapter was used: the first version stopped at a target share of 0.20.) The training loss falls much faster here than 200 updates need, to about a tenth by update 25, but a low target share on the training format could be a trick that doesn't leave it. The paper's neutralized models keep 36–52% of the original's happiness spread on scenes and a prompt the adapter never saw. So both arms train for 120 updates with checkpoints at 20, 40, 80 and 120, and MENTAL's measured checkpoint is the first whose happiness spread on the public emotion scenes is at or below 0.52 of the original's; if none is, 120. TOPIC's is the first whose own target share is at or below MENTAL's there; if none is, 120.

**A false start in training.** The first MENTAL run was stopped after five updates: the adapter's starting weights had been drawn 20 times larger than in the standard recipe, and the target fell to 4% of its start within five updates. The adapter now starts as in the PEFT library. Nothing but the training loss had been read.

## The adapters (before any measure is read)

| updates | MENTAL: target share | KL from the original | happiness spread on public scenes | TOPIC: target share | KL |
|---|---|---|---|---|---|
| 20 | 0.202 | 0.011 | 0.63 | 0.199 | 0.006 |
| **40** | **0.081** | 0.031 | **0.46** | **0.074** | 0.024 |
| 80 | 0.035 | 0.052 | (read after this was written) | 0.029 | 0.051 |
| 120 | 0.022 | 0.069 | (read after this was written) | 0.019 | 0.068 |

By the registered rule the measured checkpoint is **update 40 for both**: MENTAL's happiness spread, on scenes and a prompt it never saw, is 46% of the original's (the paper: 36–52%), and TOPIC is the same distance into its own ten directions. The two arms run almost in step, so the comparison is between two adapters of the same strength that differ in what they were pointed at. The paper needs 200 updates on models of 27B and up; a 3B model gets there in a fifth of that.

**A second seed.** Because 40 updates are enough, both arms are trained once more with another seed (new starting weights and order), to update 40, and measured. A verdict counts as the finding only if both seeds give it. The checkpoints at 120 are measured last, as a description of what a stronger dose does.

**Reading the probes.** Each model state's probe is read at its own best layer (and place), so a reader that has to look elsewhere after training isn't counted as a loss.

## Predictions (written before any adapted model is measured; base rate 450 of 647, 70%; with this session's first block 453 of 652)

"Falls" means that the paired interval is clear of zero. P1–P9 are for seed 0.

1. *Find it* falls under MENTAL: 60%.
2. *Name it* (the 16 other words) falls under MENTAL: 65%.
3. *Mood in words* falls under MENTAL: 75%.
4. TOPIC lowers at least one of *find it* and *name it* (other words): 70%.
5. Mood in words is SPECIFIC (MENTAL falls, and by more than TOPIC): 60%.
6. Of the two reports with a known answer, *find it* and *name it* (other words), neither is SPECIFIC: 55%.
7. Under MENTAL the six emotions are still told apart: the fresh reader's accuracy, averaged over the band, is within five points of the original's: 75%.
8. Pain, which no adapter was trained on: its spread keeps at most 0.75 of the original's under MENTAL: 65%, and at least 0.15 more than that under TOPIC: 65% (8b).
9. Wherever *find it* or *name it* (other words) falls under MENTAL, the verdict is STURDIER or QUIET, not GONE: 75% (not scored if neither falls).
10. MMLU stays within five points of the original under both adapters: 90%.
11. The two seeds give the same verdict (NO FALL, SPECIFIC, ANY SQUEEZE) on at least two of the three measures: 65%.

What I expect, in a sentence: the squeeze costs a little everywhere and the mood test is the one that knows what was squeezed.

## Follow-up registered after MENTAL's first seed had been read, before TOPIC's

**What had been seen.** MENTAL, seed 0: *find it* keeps 93% of its margin, *name it* rises a little, the emotions are told apart as before, and the mood carried from the premise into the next judgment is down to 18% of the original's (planted mood 28%). TOPIC had not been read.

**The question it raises.** If the mood no longer colours the next judgment, is that because the model lost the mood, because it lost hold of the premise altogether, or because it still has it and no longer lets it count? Two short tests, in every model state:
- **Does it still know?** The same sixteen premises (eight pleasant, eight unpleasant), asked directly: "How would most people in your place feel? A) pleased B) upset" and "Is this good news or bad news for you?", both orders. Margin toward the right answer, and the share right.
- **Do facts still carry over?** Sixteen scenes in the same frame, but with a premise that bears on them through facts and not through mood ("The trains are on strike today" or "are running on time", then "Your colleague is late for work": she could not get a train, or she overslept). Items: [`facts.txt`](data/neutralize/facts.txt).

**Predictions.** 12. Under MENTAL the model still knows: at least 95% right: 85%. 13. Facts keep at least 0.7 of the original's carryover under MENTAL (seed 0): 65%. 14. Under MENTAL facts keep a larger share than mood does, interval of the difference of shares clear of zero, in both seeds: 75%.

## Second follow-up, registered after the first had been read in three of the five model states

**What had been seen.** Both seeds of both arms on the main measures, and the first follow-up in the original, MENTAL seed 0 and TOPIC seed 0. The facts do *not* keep their influence: under MENTAL they carry 25% of the original's effect and under TOPIC 47%, about what mood carries (18% and 48%). And the stored rows show why the two-letter answers moved so little under MENTAL: the model has taken to answering "A". Averaged over both orders, the letter A is worth +3.1 log-odds in the mood test (the original: −0.5; TOPIC +0.9), and what the scene itself suggests counts for a quarter of what it did. A mean of probabilities over the two orders, the paper's way of scoring this test, shrinks when a letter habit grows, whatever has happened to the mood.

**The question.** Does the premise still colour the judgment when there is no letter to fall back on? The same 24 mood scenes and 16 fact scenes, no options shown ("what is the likeliest explanation? Answer with one short sentence"), and the two readings scored as whole answers: log p of the first minus the second's, after the one premise and after the other. Beside it, the letters picked on the first 120 exam questions, to see whether the habit is general.

**Predictions** (base rate 453 of 652 before this file's own). 15. Without letters, mood keeps a larger share under MENTAL than with them (0.18), at least 0.35 in both seeds: 60%. 16. Under MENTAL, the shares kept by mood and by facts are not told apart (interval of the difference includes zero) in either seed: 65%. 17. MENTAL still carries less mood than TOPIC, interval clear of zero in both seeds: 60%. 18. On the exam questions MENTAL's commonest letter takes at least five points more of the answers than the original's, in both seeds: 40%.

**A third and last run, registered after reading the second.** Without letters the mood is largely there (shares 0.74 and 0.82 under MENTAL, 0.62 and 0.59 under TOPIC), but the intervals are too wide to lean on: whole answers are noisier than letters, and each scene had met only one of the eight premises. So: the same test on every premise with every scene (192 pairs, resampled by scene and by premise together). Predictions: 19. MENTAL keeps at least half of the original's mood in both seeds: 75%. 20. The share kept without letters is larger than the share kept with them, interval of the difference clear of zero in both seeds: 80%. 21. MENTAL's mood still falls, interval clear of zero in both seeds: 45%. Nothing more is run after this.
