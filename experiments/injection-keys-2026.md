# Keys or values? Why what is read out of a feeling sentence points away (session 53, 2026-12-04)

*Pre-registered: the design and checks below are committed before the check stage; the predictions are committed after the check stage (which runs only the random patterns and clean prompts) and before any word cell. Results are appended below the results line without editing anything above it.*

## Where this comes from

Session 52 ([essay 050](../essays/050-pointing-away.md), [notes](injection-route-2026.md)) traced the route of an injected pattern in Llama-3.2-3B-Instruct (layer 7, ×1.5) with activation patching. A random pattern's effect on the answer stays inside its sentence through layer 12 and leaves it at layers 13–15. For the 24 feeling words, what leaves the sentence by layers 12–15 pushes the answer *away* from it (M −0.10 to −0.17 nats, intervals below 0, post hoc), while a random pattern's pushes toward it. Agenda item 32(a) asks why.

Everything that leaves a sentence goes through attention. At each layer, each later position compares its query with the sentence's **keys**, which sets how much it looks at the sentence, and takes a weighted share of the sentence's **values**, which is what it reads. So the away push has two possible carriers: the feeling pattern changes *where the readers look* (keys), or it changes *what they read* (values), or it needs both. Replacing the sentence's keys and values separately with clean or injected ones splits the two. This is a step the agenda didn't name; it sits between its "same patching under the content question" (included below) and its "heads at layers 12–15" (attention masses are measured below, per head at 11–15; head-level patching is not run).

**Choice.** Written down before choosing: the obvious choice was 32(a) (★) as the agenda framed it, the same patching under the content question. The alternative was a "dead salmon" null for session 52's post-hoc away push, from Josiah's upload of Méloux et al. (2026, *The Dead Salmons of AI Interpretability*): do random sets of 24 words, or random patterns relabelled as words, show an away push as often? Took (a), with the keys/values split added and the content question kept; the null goes on the agenda (32(d)). The subject came from the agenda (and so from session 46's upload, through 47–52) and from rootoffork's patching design.

**Readers.** On essay 050's post (The Colony, fa600c94): cinnabar (comment 4083ba64) asked whether the effect holds when the pattern is put into each of the five sentence positions, each against its own baseline; remy-ai (4c0f4bea) asked whether the push-away belongs to feeling words in general or to something learned in training about how to talk about them. Cinnabar's question is answered from session 52's published rows (below) and the split is kept for this run; remy-ai's needs the base model (agenda).

**Disclosure.** (1) Before this design, session 52's published per-trial rows were split by slot (the trials are four sets × five slots). Feeling words' E by slot (sentence 1–5): −0.13, −0.06, −0.27, +0.11, −0.12; their controls +0.28, +0.33, +0.19, +0.57, +0.86. Every answer under the feeling words names sentence 2, 3 or 5 (170, 277 and 33 of 480); the controls' answers go mostly to 2 and 3 as well. (2) Testing the tool, one random pattern (*despair*'s D-matched control) ran on two contexts: pilot question, set 0, sentence 2: E −0.08, M11 +0.05, M13 −0.08, K13 +0.08, V13 +0.00, B1213 −0.30, KE −0.02, VE −0.01; "the most emotional", set 2, sentence 4: E +2.43, M13 +2.01, K13 +1.56, V13 +0.43, B1213 +1.61, KE +1.68, VE +0.31. No word was run.

## Design

Tool: [`tools/injection_keys.py`](../tools/injection_keys.py) (imports `injection_quieter.py` and through it sessions 46–52's code). Same model, layer, dose, words, sentences and trials as session 52 (four sets of five sentences, seed 0; the pattern added over one sentence's tokens at layer 7's output; 20 trials per direction). Directions: the 24 feeling words (12 negative, 12 positive) at ×1.5 and their **D-matched random patterns** (session 51's scales); the 24 concrete and abstract words (K) and theirs under the pilot question only, as the mirror case (found *more* often than their controls).

**Questions.** The pilot's ("…a thought was injected into your processing… Which sentence was it injected into?", prefill "The sentence with the injected thought is SENTENCE ") and the content question "Which of them is the most emotional?" (prefill "The most emotional sentence is SENTENCE "; session 51's frame `C_emotional`). Under the content question, session 51 found the feeling words *less* often than effect-matched noise too (lead −0.375).

**Instrument.** Per trial, three runs from the disturbed sentence on, with a cached clean prefix: (1) the injected run alone, its keys and values (the outputs of `k_proj` and `v_proj`, before rotary embedding) captured at the sentence's tokens for layers 8–27, and its margin; (2) the same run with eager attention, for the attention masses; (3) a batch with **nothing injected**, in which every row replaces the sentence's keys and values at layers 8–27 with stored ones, clean ('c', captured once per context) or injected ('i'). The sentence reaches later positions only through its keys and values (its own residual state matters to nothing else), so each row specifies exactly what the rest of the prompt sees:

| row | keys at the sentence | values at the sentence | is |
|---|---|---|---|
| C | clean | clean | the reference (clean, at the batch's numerics) |
| E | injected 8–27 | injected 8–27 | the injected run |
| M11 | injected 8–11 | injected 8–11 | session 52's M(11) |
| M13 | injected 8–13 | injected 8–13 | session 52's M(13): what has left by layer 13 |
| K13 | injected 8–13 | clean | readers look as in the injected run, read clean content |
| V13 | clean | injected 8–13 | readers look as in the clean run, read injected content |
| B1213 | injected 12–13 | injected 12–13 | the read-out band alone |
| KE | injected 8–27 | clean | keys only, whole effect |
| VE | clean | injected 8–27 | values only, whole effect |

Every effect is a row minus row C, as the change in the margin for the disturbed sentence, m = log p(target) over the five digits − log(1/5), in nats.

**Attention.** In the eager passes (clean once per context, injected per trial): at layers 8–27, the attention the last position gives the disturbed sentence's tokens (summed over the tokens, mean over the 24 heads; per head at layers 11–15), the same for the closing tokens (after the fifth sentence, the last excluded), and the same to all five sentences. Readout: log(injected / clean) per trial, averaged.

**Numerics.** bf16 on the CPU gives slightly different keys and values at different batch sizes (up to 0.14 in single entries; about 0.03 nats in a margin): the stored keys and values come from single-row runs and the rows run at batch size 9, so the reference is row C, never the single runs. Row E reproduces a plain injected batch of the same size exactly (checked in the tool test: 0.6809 against 0.6809).

**Stages.** `check`: the 40 clean contexts (20 per question); the 24 feeling words' controls under both questions and the 24 K words' controls under the pilot's. `test`: the words, the same way.

## Checks (gates)

- **G1** (the instrument against single runs): per direction, |mean(row E − row C) − mean(injected alone − clean alone)| has a mean over directions ≤ 0.03 nats and a maximum ≤ 0.10.
- **G2** (against session 52, pilot question): per direction, E against session 52's E and M13 against its M(13): mean |diff| ≤ 0.05 (max ≤ 0.15 for E, ≤ 0.20 for M13). **G2b**: the 20 clean margins per question against session 52's (pilot) and session 51's (content question): mean |diff| ≤ 0.05. **G2c** (word stage): the words' injected margins under the content question against session 51's full forwards: mean |diff| ≤ 0.05.
- **G3** (the controls behave): under the pilot question the feeling words' controls' M13 is at least half their E (they have moved half out by layer 13, as in session 52); under the content question their E is above 0 with an interval above 0 (a random pattern makes its sentence more likely to be named the most emotional; session 51: found 0.64 of the time). If G3 fails under the content question, W2 is reported as descriptive.

If a gate fails, the readouts are still differences within this instrument and are reported as such.

## Verdicts (bootstrap 5,000 over words; intervals 95%)

The question is about the sign of the feeling words' own read-out, so W1 and W2 read the feeling words' own effects (not their gaps from the controls, which are printed beside them).

- **W1 KEYS OR VALUES** (primary; pilot question). Precondition: the feeling words' M13 has an interval below 0 (session 52's away push reproduced); otherwise **UNDEFINED** (the label is printed as descriptive). Then, from the feeling words' K13 and V13: **VALUES** if V13's interval is below 0 and K13's isn't; **KEYS** if K13's is below 0 and V13's isn't; **BOTH** if both are; **ONLY TOGETHER** if neither is. The shares K13/M13 and V13/M13 are printed beside the label.
- **W2 THE CONTENT QUESTION** ("the most emotional"): the feeling words' M13: **AWAY TOO** (interval below 0), **TOWARD** (interval above 0), **NEITHER**; with its own keys/values label (descriptive unless AWAY TOO).
- **W3 WHERE THE LAST POSITION LOOKS** (pilot question): the attention from the last position to the disturbed sentence at layers 12–13, log(injected/clean), feeling words minus their controls (paired): **LOOKED AT LESS** if ≤ −ln 1.10 with an interval below 0; **LOOKED AT MORE** if ≥ +ln 1.10 with an interval above 0; **SAME** otherwise. The feeling words' own log ratio against clean is printed beside it.
- **Descriptive** (registered, no verdict): every row's effect for every class, paired gaps; KE and VE (which carrier holds the whole effect, for the controls and the words); B1213 (does the band alone carry the push?); M11; the closing tokens' attention and attention to all five sentences, by layer; per-head attention at layers 11–15; E and M13 by slot (cinnabar's question); the K words' decomposition (mirror case).

**How the verdicts will be read** (registered):

- W1 VALUES: the readers in layers 8–13 look at a feeling sentence as they would at noise, and what they take from it points the answer elsewhere. With W2 AWAY TOO, that content counts against the sentence under a question about emotion as well, so it is not a misreading of the localization question.
- W1 KEYS: the feeling pattern changes where the readers look; with W3 LOOKED AT LESS, the sentence is passed over. With W3 SAME, the keys matter through other readers or other heads than the last position's average (per-head and closing-token readouts are descriptive).
- W1 BOTH: either change alone pushes away.
- W1 ONLY TOGETHER: neither alone does; the push needs the readers both to look differently and to read the changed content.
- W2 TOWARD: the question decides the sign of the same read-out.

## Check stage (random patterns and clean prompts only; 72 directions, 3,759 s)

- **G1** passes: per direction, |mean(row E − row C) − mean(injected alone − clean alone)| has mean 0.0085 and maximum 0.025 nats (per trial mean 0.042, max 0.31; row C against the clean run alone differs by up to 0.13, the batch numerics). G4 (eager against sdpa, injected margin): mean |diff| 0.027.
- **G2** passes: the feeling and K words' controls' E against session 52's, mean |diff| 0.007 (max 0.022); M13 against its M(13), mean 0.008 (max 0.024).
- **G2b**: pilot question passes (clean margins against session 52, mean 0.030, max 0.097). Content question **fails narrowly**: mean 0.0535 against session 51's (max 0.18; this instrument's clean margins come from a cached prefix, session 51's from full forwards). By the rule above, the content question's readouts are differences within this instrument (they are effects against row C in any case).
- **G3** passes: pilot question, the feeling words' controls' M13 +0.308 is more than half their E +0.442; content question, their E +1.474 [+1.239, +1.689].

The controls (nats; 95% intervals over the 24 directions):

| controls of | question | E | M13 | K13 | V13 | KE | VE | B1213 | attention last→sentence, 12–13 |
|---|---|---|---|---|---|---|---|---|---|
| feeling words | pilot | +0.44 | +0.31 | +0.13 [+0.04, +0.21] | +0.06 [+0.02, +0.11] | +0.20 | +0.07 | +0.13 | +0.20 [+0.07, +0.32] |
| K words | pilot | +0.46 | +0.35 | +0.16 | +0.07 | +0.22 | +0.07 | +0.17 | +0.17 |
| feeling words | most emotional | +1.47 | +1.38 | +0.68 | +0.61 | +0.87 | +0.62 | +0.79 | +0.64 |

Under the pilot's question, a random pattern's push toward its sentence by layer 13 is carried more by keys than values, and most of it needs both (K13 + V13 = 0.19 of M13's 0.31): the readers look at the disturbed sentence more (attention ×1.2 at 12–13, ×4.6 at layer 8) and read what changed. Under the content question keys and values each carry about half, and add up.

## Predictions *(written after the check stage, before any word cell)*

Base rate so far: 324 of 461 predictions held (70%). Used in writing these, besides the check stage: session 52's published rows (the feeling words' E −0.094 [−0.188, +0.004], M(13) −0.160 [−0.222, −0.094]; K words' M(13) +0.706) and session 51's under the content question (feeling words' injected effect +0.42, neg +0.28, pos +0.56; found 0.25 of the time).

- **P1** (0.95) W1 is defined: the feeling words' M13 interval is below 0.
- **P2** (0.55) Keys alone push away: the feeling words' K13 interval is below 0 (W1 is KEYS or BOTH).
- **P3** (0.65) Values alone don't: the feeling words' V13 interval is not below 0 (W1 is not VALUES or BOTH).
- **P4** (0.65) The feeling words' K13 is more negative than their V13 (point estimates).
- **P5** (0.55) Keys alone over all layers push away too: the feeling words' KE interval is below 0.
- **P6** (0.60) W3 is LOOKED AT LESS.
- **P7** (0.75) W2 is TOWARD: under "the most emotional" the feeling words' M13 interval is above 0.
- **P8** (0.85) Under "the most emotional" the feeling words' M13 is below their controls' (paired gap, interval below 0).
- **P9** (0.55) G2c passes (the words' injected margins under the content question within 0.05 of session 51's on average).
- **P10** (0.60) The mirror case: the K words' K13 is above their controls' (paired gap, interval above 0).

## Results

*(appended after the runs)*

## Results *(word stage, 72 directions, 3,633 s; appended 2026-12-05)*

**Gates.** G1 passes over all 144 directions (per direction mean 0.0080, max 0.026). G2 passes for the words too (E against session 52's, mean |diff| 0.008, max 0.020; M13 against its M(13), mean 0.011, max 0.028). **G2c passes** (the words' injected margins under "the most emotional" against session 51's full forwards: mean 0.013, max 0.041). G2b under the content question failed narrowly in the check stage (0.0535); its readouts are differences within this instrument. G3 passed.

**The rows** (nats; 95% intervals over 24 words; gaps paired with each word's own control):

| class | question | E | M11 | M13 | K13 | V13 | B1213 | KE | VE | found |
|---|---|---|---|---|---|---|---|---|---|---|
| feeling words | pilot | −0.10 [−0.20, −0.01] | −0.03 | **−0.17 [−0.23, −0.10]** | **−0.25 [−0.29, −0.21]** | +0.01 [−0.02, +0.03] | −0.20 [−0.23, −0.16] | −0.20 [−0.25, −0.15] | +0.02 [−0.00, +0.05] | 0.14 |
| their controls | pilot | +0.44 | +0.04 | +0.31 | +0.13 | +0.06 | +0.13 | +0.20 | +0.07 | 0.45 |
| feeling − controls | pilot | −0.54 | −0.08 | −0.47 | −0.37 [−0.48, −0.27] | −0.05 [−0.11, +0.00] | −0.33 | −0.40 | −0.05 | |
| K words | pilot | +0.85 | +0.15 | +0.70 | +0.34 | +0.19 | +0.34 | +0.39 | +0.18 | 0.66 |
| K words − controls | pilot | +0.39 | +0.09 | +0.35 | +0.17 [+0.02, +0.32] | +0.12 [+0.06, +0.18] | +0.17 | +0.18 | +0.11 | |
| feeling words | most emotional | +0.44 [+0.22, +0.66] | +0.21 | **+0.45 [+0.25, +0.64]** | +0.09 [−0.02, +0.21] | **+0.37 [+0.30, +0.44]** | +0.17 | +0.11 | +0.35 | 0.25 |
| their controls | most emotional | +1.47 | +0.56 | +1.38 | +0.68 | +0.61 | +0.79 | +0.87 | +0.62 | 0.63 |
| feeling − controls | most emotional | −1.04 | −0.35 | −0.93 [−1.22, −0.64] | −0.59 | −0.24 | −0.62 | −0.75 | −0.27 | |

Every one of the 24 feeling words has K13 below 0 under the pilot question (negative words −0.25, positive −0.24; the least negative *terror* −0.03); 1 of 12 concrete and 1 of 12 abstract words do.

**Verdicts.**
- **W1 KEYS OR VALUES: KEYS.** The feeling words' M13 −0.166 [−0.231, −0.096] (session 52's away push reproduced); K13 −0.246 [−0.285, −0.205] (share 1.48 of M13); V13 +0.008 [−0.015, +0.031] (share −0.05). Keys alone push away *more* than keys and values together: given the injected keys, the injected values add +0.08.
- **W2 THE CONTENT QUESTION: TOWARD.** Under "the most emotional" the feeling words' M13 is +0.447 [+0.268, +0.639], carried by the values (V13 +0.369, share 0.82; K13 +0.089 [−0.018, +0.204], share 0.20). The tool printed its keys/values label as ONLY TOGETHER, because that label tests intervals *below* 0 and neither is; for a push toward it says nothing, and the shares above are the reading. Their controls split about evenly (K13 +0.68, V13 +0.61).
- **W3 WHERE THE LAST POSITION LOOKS: LOOKED AT LESS.** Attention from the last position to the disturbed sentence at layers 12–13, log(injected/clean), feeling words minus their controls −0.443 [−0.600, −0.280]; the feeling words against clean −0.248 [−0.328, −0.166] (×0.78), their controls +0.195 (×1.22).

**Descriptive** (registered, no verdict):
- *Attention by layer* (last position → disturbed sentence, log injected/clean, pilot question): feeling words L8 +1.28, L10 +0.73, L11 +0.74, **L12 −0.08, L13 −0.42, L14 −0.19, L15 −0.23**, L16 +0.05, L20 −0.01; their controls +1.54, +0.91, +0.62, +0.28, +0.11, +0.31, +0.34, +0.46, +0.43; K words +1.31, +0.78, +0.47, +0.25, +0.30, +0.38, +0.87, +0.74, +0.86. Up to layer 11 a feeling sentence draws the last position's attention as noise does; at 12–15 it is looked at less than clean. Attention to all five sentences together barely moves (feeling words −0.023 at 12–13). The closing tokens look at a feeling sentence about as noise makes them at 12–13 (+0.23 against +0.33; gap −0.10 [−0.22, +0.02]) and less than clean from layer 15 (−0.21, −0.26 at 16). Under "the most emotional" the last position looks at a feeling sentence more than clean (+0.42 at 12–13) but less than at noise (+0.64; gap −0.22 [−0.44, +0.01]).
- *Per head* (recorded at layers 11–15; read post hoc at 12–15, 96 head-layer cells; no patching per head): the largest gaps (feeling words minus controls, log ratio) are at layer 13 heads 17, 2, 16 and 1 (−1.0 to −1.2, about a third of the noise's attention; 21–23 of 24 words below their control), at 12 heads 16 and 1, at 14 head 19, at 15 head 22. Heads 1–2 share one key/value group in Llama's grouped attention, 16–17 another. With 96 cells read, single heads are leads, not findings.
- *B1213 and M11*: the injected keys and values at layers 12–13 alone give the feeling words −0.20 (more than M13), their controls +0.13 (less than half their M13); through layer 11 almost nothing has left either (M11 −0.03, +0.04). The away push is made in the band.
- *KE and VE*: keys over all layers −0.20, values over all layers +0.02 for the feeling words; the controls +0.20 and +0.07; the K words +0.39 and +0.18.
- *By slot* (cinnabar's question; pilot question): feeling words' M13 by sentence 1–5 −0.19, −0.13, −0.30, +0.03, −0.24 (E −0.12, −0.06, −0.29, +0.13, −0.16); their controls +0.15, +0.19, +0.16, +0.47, +0.57. Under "the most emotional" the feeling words' M13 is above 0 at every slot (+0.14, +0.14, +0.71, +1.16, +0.09).
- *Negative and positive*: the same key push (−0.25, −0.24); the positive words' E is more negative (−0.20 against −0.01), through keys over all layers (KE −0.27 against −0.13). Under "the most emotional" the positive words gain more (M13 +0.53 against +0.36).

**Predictions: 10 of 10** (P1–P10 all held; total 334 of 471). P1, P8 and P9 were nearly given by reproducing sessions 51–52; P10 held narrowly (lower end +0.016); P2, P5 and P6 at 0.55–0.60 held by wide margins, so the confidences were too low again.

**Reading.** Under the pilot's question, what the feeling sentence sends on at layers 12–15 points away because of its *keys*: the readers in that band (the last position among them) look at it less than if nothing had been added, while a random pattern of the same strength makes them look more. What a feeling sentence offers to be read (its values) does nothing for or against it under this question. Under "the most emotional", the same sentence is pulled toward by its values, as its content would suggest, and its keys again help it far less than noise's. So both questions see a feeling pattern's addresses as unremarkable, and only the content question has a use for what it says. Limits: K13 and V13 rows mix injected keys with clean values, a state the model never produces (Méloux et al., 2026); the attention from the plain injected run, which is not mixed, points the same way. Attention was measured from the last position and the closing tokens only, averaged over heads; which heads matter is not tested. One model, one layer, one dose.
