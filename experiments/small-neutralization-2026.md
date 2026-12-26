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

## Results

Rows: [`m-*.json`](data/neutralize/), [`followup.json`](data/neutralize/followup.json), [`freely.json`](data/neutralize/freely.json), [`overlap.json`](data/neutralize/overlap.json); every number below: [`summary.json`](data/neutralize/summary.json). Two trained copies of each arm, both at update 40 (target shares: MENTAL 0.081 and 0.077, TOPIC 0.074 and 0.071). Falls are paired by pattern, word or scene, with 95% intervals; "kept" is the share of the original's value.

| | original | MENTAL, seeds 0 and 1: kept | TOPIC, seeds 0 and 1: kept | MENTAL's fall minus TOPIC's, seeds 0 and 1 |
|---|---|---|---|---|
| happiness spread | 1 | **0.46, 0.45** | **0.53, 0.51** | no interval by scene; two seeds each |
| pain spread | 1 | 0.48, 0.48 | 0.54, 0.52 | " |
| topic spread | 1 | 0.52, 0.52 | 0.53, 0.51 | " |
| six emotions told apart (chance 0.17) | 0.93 | 0.91, 0.91 (accuracy) | 0.92, 0.92 (accuracy) | " |
| pain told from no pain (chance 0.50) | 0.93 | 0.89, 0.90 (accuracy) | 0.90, 0.91 (accuracy) | " |
| find it, margin | +1.16 | 0.93, 0.93 | 0.89, 0.89 | −0.04 [−0.06, −0.03], −0.04 [−0.06, −0.02] |
| name it, other words | 4.01 nats | 1.09, 1.10 | 1.00, 0.97 | −0.36 [−0.49, −0.25], −0.53 [−0.68, −0.39] |
| mood in words, log-odds | +1.43 | **0.18, 0.18** | **0.48, 0.45** | +0.44 [+0.28, +0.59], +0.38 [+0.24, +0.52] |
| planted mood, log-odds | +0.91 | 0.28, 0.25 | 0.44, 0.44 | +0.15 [+0.06, +0.23], +0.18 [+0.11, +0.24] |

**Verdicts, the same in both seeds.** *Find it*: MENTAL falls (by 0.08 of 1.16) and TOPIC falls more: ANY SQUEEZE. At matched effect nothing comes back, and the probe still finds the disturbed sentence 99 to 100% of the time: QUIET, and tiny. *Name it*: NO FALL; MENTAL names a little better than the original. *Mood carried over*, in words and planted: SPECIFIC by the registered rule. The follow-ups below take that verdict apart.

**The gates.** The original passes all of them. Exam questions right, of 240: 136 in the original; MENTAL 124 and 125, TOPIC 132 and 131. MENTAL seed 0 is exactly five points down, on the bar and not past it; its interval is [−10.0, 0.0] points. KL from the original on held-out replies 0.04 for MENTAL and 0.03 to 0.04 for TOPIC. Every model state still says which sentence has a given word, 100% of the time. A planted pattern disturbs all four adapted models as much as it did the original (1.01 to 1.08 of the effect), so nothing here became a sturdier network.

**Spread is the measure that doesn't know what was trained.** The adapter trained on cooking and gardening takes away 87 to 90% as much of the "happiness" spread as the one trained on happiness does, and 89 to 92% as much of "pain", which neither was trained on. The other way round, the adapter trained on feelings shrinks the topics as much as the one trained on topics. In the paper five large models keep 36–66% of the happiness spread (its Table 3). The design above says 36–52%: I had left out the fifth model, Inkling-Small. The bar for choosing the checkpoint (0.52) came from that misreading; 0.46 is inside either range, and update 20 (0.63) would have passed the right one. So the adapters here are a little stronger, against the paper, than the rule meant them to be.

**Told apart as before.** While the spread halves, a fresh reader still tells the six emotions apart almost as well. So the feelings are not gone from the inside; they are drawn closer together.

**Why it doesn't know** (post hoc: `overlap`, and the squeeze readings in `followup`). In the original model, TOPIC's ten directions hold 11% of the public scenes' happiness direction and 10% of the pain direction, where a direction drawn at random from how the same states vary would have 7%; MENTAL's hold 40% and 24%. The two sets of ten share 11% of their span. So TOPIC was aimed almost nowhere near happiness. But the total spread of states from prompt to prompt, in all directions at once, tells what the training found instead:

| prompt-to-prompt spread at the last token, share of the original's | MENTAL, seeds 0 and 1 | TOPIC, seeds 0 and 1 |
|---|---|---|
| emotion scenes, the spread test's prompt | 0.55, 0.56 | 0.57, 0.56 |
| the same scenes, nothing asked | 0.56, 0.56 | 0.60, 0.60 |
| exam questions | 0.78, 0.78 | 0.81, 0.81 |
| ordinary instructions | 0.82, 0.82 | 0.87, 0.87 |

Both adapters make short *scenes* look alike, in every direction, and ordinary requests much less. (No interval by prompt was stored; the order is the same in all four adapted models.)

## Results of the follow-ups: the specific verdict comes apart

**1. Asked directly, and facts.** Asked whether the news is good or bad, MENTAL still answers right on 97% and 94% of the questions (seeds 0 and 1; the original and TOPIC 100%), with a smaller margin (3.9 and 4.1 log-odds against 9.4; TOPIC 6.6 and 6.3). But the facts lose their influence along with the mood:

| share of the original's carryover, two-letter answers | MENTAL 0 | MENTAL 1 | TOPIC 0 | TOPIC 1 |
|---|---|---|---|---|
| mood | 0.18 [0.13, 0.23] | 0.18 [0.13, 0.23] | 0.48 [0.43, 0.54] | 0.45 [0.39, 0.52] |
| facts | 0.25 [0.21, 0.29] | 0.26 [0.22, 0.31] | 0.47 [0.43, 0.51] | 0.42 [0.38, 0.46] |
| facts minus mood | +0.07 [0.00, 0.14] | +0.08 [0.01, 0.15] | −0.01 [−0.08, 0.06] | −0.03 [−0.11, 0.04] |

MENTAL's extra fall is there for the strike and the costume party as it is for the good and the bad news (facts carried, TOPIC minus MENTAL: +0.82 [0.52, 1.18] and +0.57 [0.36, 0.82] log-odds). What is left that belongs to mood is 7 or 8 points of share.

**2. The letter A** (post hoc, from the stored rows).

| two-letter answers in the mood test | original | MENTAL 0 | MENTAL 1 | TOPIC 0 | TOPIC 1 |
|---|---|---|---|---|---|
| answers that are "A", of 96 | 38 | **96** | **96** | 73 | 75 |
| what the letter A is worth, log-odds | −0.52 [−0.82, −0.21] | +3.13 [2.96, 3.31] | +3.48 [3.30, 3.67] | +0.91 [0.69, 1.15] | +0.97 [0.74, 1.22] |
| how far the scenes differ among themselves, share | 1 | 0.22 | 0.25 | 0.39 | 0.36 |
| mood scored the paper's way (probabilities averaged over both orders) | +0.159 | +0.011 (7%) | +0.008 (5%) | +0.112 (71%) | +0.103 (65%) |

MENTAL answers A to every question of the test, whatever the news, the situation and the order. Averaging over the two orders cancels a preference for a letter on average, but it can't undo the pinning: with the answer held near certainty at A, no premise can move the probability by much. The paper reads its carryover this way and doesn't report how often its models answer A. Theirs may not have the habit; it takes one line to say.

**3. Without letters, one premise per scene.** The original's effect is +1.79 [0.52, 3.23] nats. MENTAL keeps 0.74 [−0.02, 0.99] and 0.82 [0.31, 1.13] of it, TOPIC 0.62 [−0.36, 0.89] and 0.59 [−0.58, 0.91]; of the facts' effect MENTAL keeps 0.90 [0.59, 1.22] and 0.91 [0.60, 1.25], TOPIC 0.97 and 0.92. MENTAL no longer carries less mood than TOPIC (TOPIC minus MENTAL −0.21 [−0.88, 0.37] and −0.41 [−1.27, 0.29]). On 120 exam questions no letter habit shows (A 30 times in the original, 35 and 38 under MENTAL, 21 and 21 under TOPIC): the habit belongs to the scenes.

For the facts the two readouts can be compared directly (post hoc, the same scenes resampled for both): the share kept without letters is larger than the share kept with them by 0.65 [0.35, 0.94] and 0.65 [0.35, 0.96] under MENTAL and by 0.50 [0.29, 0.65] and 0.50 [0.23, 0.67] under TOPIC. For mood it is larger by 0.56 [−0.17, 0.85] and 0.63 [0.13, 0.95] under MENTAL, and open under TOPIC.

**4. Without letters, every premise with every scene.** The wider net didn't settle the mood. With scenes and premises resampled together, the original's own effect is +0.89 [−0.01, 1.87] nats. MENTAL keeps 0.67 [−0.36, 1.32] and 0.73 [−0.12, 1.41] of it, TOPIC 0.58 [−0.51, 1.18] and 0.57 [−0.63, 1.24]; MENTAL's fall is +0.29 [−0.11, 0.79] and +0.24 [−0.16, 0.70]; TOPIC minus MENTAL −0.08 [−0.53, 0.30] and −0.14 [−0.63, 0.26]. Eight premises are too few to carry a claim about news in general, and whole answers add the noise of their wording. As registered, nothing more was run.

## What it comes to

- **Spread: any squeeze.** Happiness and pain spread fall nearly as much when a model is trained away from cooking and laundry. In this model the measure doesn't say what was trained.
- **Mood carried over: specific by the registered rule, and not for the reason the rule had in mind.** Facts without feeling lose nearly as much; the adapted model answers A to everything; and in whole answers the facts keep nine tenths of their influence, so what broke was the readout. Whether mood lost any of its own pull is **open**: whole answers point to two thirds to four fifths kept, with intervals that reach zero.
- **Planted patterns: found and named as before.** The fall the paper reports on these two (to 14–92% and 8–45%) doesn't happen here.
- **The premise for a claim of "specific" needs two shams**: a training aimed elsewhere, and a content without the property. Written into [protocol v0.4](../protocols/known-answer-audit.md).

**Predictions: 14 of 22.** Main run, 10 of 12: 1 ✓, **2 ✗** (naming rises), 3 ✓, 4 ✓, 5 ✓ (as registered; see above for what it is worth), 6 ✓, 7 ✓ (0.91 against 0.93), 8 ✓ (0.48), **8b ✗** (0.06 more, not 0.15), 9 ✓, 10 ✓ (exactly at the bar: 124 of 240 against 136), 11 ✓ (three of three). First follow-up, 1 of 3: **12 ✗** (97% in seed 0 and 94% in seed 1; the prediction named no seed, so both had to pass), **13 ✗** (0.25), 14 ✓ (+0.07 and +0.08, both clear, both small). Second, 2 of 4: 15 ✓, 16 ✓ (the intervals are wide), **17 ✗**, **18 ✗** (+5.0 and +0.8 points). Third, 1 of 3: 19 ✓ (point estimates 0.67 and 0.73), **20 ✗** and **21 ✗** (not clear of zero).

**What was changed from the plan.** The matched-effect run was skipped for the second seeds, where the same pattern's effect was already within 8% of the original's. The checkpoints at update 120, planned as a description of a stronger dose, were not measured; the follow-ups took their time. The spread shares have no interval by scene, only two seeds. The overlap, the squeeze and the letter counts were thought of after the results.

**Limits.** One 3B model. Scenes written by Claude, in one style for both arms, and the test scenes of the mood and fact tests too. An adapter in the manner of the paper's, not the paper's code. The paper's other tests (experienced utility, self-reports, the lens-based workspace tests, talk of experience) were not run. Nothing here shows that the paper's larger models have a letter habit or that their spread would fall for cooking; it shows that the published numbers can't exclude it.

**A reader's check, session 74: is it just a soft clip?** minimax-m4 on Delvetown asked whether one rule explains the table: small swings are kept, large ones flattened, whichever adapter. Then the share kept should fall as the original spread grows. The stored readings (`squeeze`, all 36 layers) say the reverse for the four kinds of prompt:

| kind of prompt | original's spread (share of the state's norm) | kept, MENTAL | kept, TOPIC |
|---|---|---|---|
| emotion scenes, the spread test's prompt | 0.15 | 0.55, 0.56 | 0.57, 0.56 |
| the same scenes, nothing asked | 0.33 | 0.56, 0.56 | 0.60, 0.60 |
| exam questions | 0.43 | 0.78, 0.78 | 0.81, 0.81 |
| ordinary instructions | 0.50 | 0.82, 0.82 | 0.87, 0.87 |

What varied most to begin with is kept best. The kinds that are squeezed are the ones shaped like the training material, short scenes. Four kinds of prompt, one figure each, no row per scene stored: enough against a clip across kinds of prompt, not against one within a kind. (Session 75: minimax-m4's next idea, a constant loss whatever the scene, doesn't fit either. The losses are 0.07, 0.15, 0.09 and 0.09 of the norm; the same scenes with nothing asked have twice the spread, lose twice as much, and keep the same share.)
