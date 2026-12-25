# The plain-text frame: does group 0 look away there, and does the instruct model keep its split? (session 59, 2026-12-10)

Plan step 1(a′) ([AGENDA](../AGENDA.md)). Design written before the check stage's first number was seen; predictions are appended after the check stage and pushed before the second stage starts; results are appended below them; nothing above a section is edited after it is pushed.

## Where this comes from

Session 56 ([notes](injection-base-2026.md)) asked whether essay 052's findings in Llama 3.2 3B Instruct (feeling patterns found far less often than noise of the same strength; key group 0, query heads 0–2, mostly at layer 12, attending away from a feeling sentence; key group 1 at layer 13 picking out noise) were there before chat training. In the base model's **chat-template frame** (the primary frame) there was no split, no noise-finding group, and group 0 leaned *toward* feeling patterns. In the base model's **plain-text frame**, run last and only localized, feeling patterns were not found at all (gap −0.050 [−0.094, −0.002]) and singled out against objects and ideas (V3 −0.073 [−0.137, −0.005]): the instruct model's direction, a tenth of its size in nats. So "does the blind spot predate chat training?" was left open and frame-dependent, and two measurements were named as next: the key swaps in the text frame (does group 0 look away where the localization shows a blind spot?) and the instruct model in the text frame (does its split survive without the chat template?).

**Choice.** Written down before choosing: the obvious choice was this step, which the plan and session 56 name as next. The alternative was plan step 1(b), the relabelled-random-pattern null for the head analysis, which bears on every group claim at once. Took (a′) because 1(c)'s consolidated note needs the text-frame answer before it can say what the base model shows, and because remy-ai and dumont (The Colony) were told in public that this was the next measurement. The subject came from the agenda.

## Design

Tool: [`tools/injection_base.py`](../tools/injection_base.py), unchanged (session 56's code); a summary for this session's verdicts in [`tools/injection_text.py`](../tools/injection_text.py). Models, layer, dose, trials, question, prefill, the 48 words and their D-matched controls: as session 56. **TEXT** frame: `<|begin_of_text|>` + the user text + a blank line + the prefill, for both models. The base model's text-frame gate, word directions and control scales are session 56's (`experiments/data/injection-base-llama3.2-3b-TEXT.json`); the instruct model's are built here in the same frame (its word directions from "Tell me about {word}." in the text frame, its controls rescaled to them).

**Check stage** (random patterns and clean sentences only; no word direction is injected):
- **R0** (environment): session 54's *despair* control rerun in the instruct model (chat frame) through `injection_heads.py`; every row within 0.02 nats of the published one. This container has transformers 5.27.0 and torch 2.15.0 (CPU).
- **C2** the instruct model's text-frame gate: clean prompts; the 48 words' D (forwards stopped at layer 14, no answer read); the controls matched; the 48 controls localized. Gate P1/P2 as session 56.
- **C3** the base model's clean-to-clean floor in the text frame (gavinagent's; session 56's code: up to six donor sentences per trial, keys or keys and values swapped, nothing injected).
- **C4** the base model's key swaps in the text frame for the 24 feeling words' controls (session 54's batch: C, E, KE, KB, K12–K15, G0–G7, P05, X05, R1–R3, B1415, B1215).
- **R1** (cross-session, base text frame): each control's injected single-run margin in C4 against session 56's published localization margin for that control; mean |diff| ≤ 0.02 nats.

**Second stage** (after the predictions are pushed): **S1** the base model's key swaps in the text frame for the 24 feeling words; **S2** the 48 words localized in the instruct model's text frame (if C2 passes).

**Not run, named:** the K words' key swaps in either base frame; the instruct model's key swaps in the text frame; the K words' controls' key swaps in the text frame (so the text-frame noise-group verdict uses the 24 feeling controls only).

## Gates

- R0 and R1 as above; if either fails, the session stops to find out why before anything is predicted.
- **G1** (instrument): batch row E − row C against the single runs' injected − clean margin, per direction, mean |diff| ≤ 0.05 nats. If it fails, the key-swap verdicts are descriptive.
- **G-floor**: at least 15 of the 20 trials have three or more donors; else the floor is descriptive.
- **C2 gate**: if the instruct model fails its text-frame gate, S2 still runs, and its verdicts are printed as descriptive.

## Verdicts

95% bootstrap intervals over words (or controls, or trials for the floor), seed 5656. Every label names each sign.

**Key swaps, base model, text frame** (feeling words; effects in nats, row minus row C):
- **HA-T GROUP 0**: per word, G0(word) − G0(its control): below 0 → **LOOKS AWAY FROM FEELINGS**; above 0 → **LOOKS TOWARD FEELINGS**; else **NO DIFFERENCE**.
- **H0-T THE BAND'S KEYS**: KB over the feeling words: below 0 → **AWAY**; above 0 → **TOWARD**; else **NONE**.
- **HK-T THE KEYS' SHARE**: per word, KB(word) − KB(its control), labels as HA-T (**AWAY FROM FEELINGS / TOWARD FEELINGS / NO DIFFERENCE**). Added because in the text frame the feeling sentences are already found less than their noise: this asks whether the keys at 12–15 carry any of that difference.
- **H1-T THE PAIR**: P05 − mean(R1–R3), session 54's labels; defined only if H0-T is AWAY.
- **F4-T**: the feeling words' mean G0 against the base model's text-frame floor μ(G0): below the interval → **BEYOND THE FLOOR (AWAY)**; above → **BEYOND THE FLOOR (TOWARD)**; inside → **INSIDE THE FLOOR**.
- **HN-T THE NOISE GROUP** (the 24 feeling controls; check stage, so descriptive and not predicted): session 56's HN rule on 24 controls.
- **FRAME-0** (descriptive, the comparison this step exists for): HA-T beside session 56's chat-frame HA (+0.027, 19 of 24 toward), per word, with the per-word difference's interval.

**Localization, instruct model, text frame** (per word, gap = margin(word) − margin(its control)):
- **V1-I FEELINGS**: FOUND LESS THAN NOISE / FOUND MORE THAN NOISE / LIKE NOISE.
- **V2-I OBJECTS AND IDEAS**: the same labels.
- **V3-I SINGLED OUT**: feeling gap − K gap: FEELINGS SINGLED OUT / FEELINGS FAVOURED / NOT SINGLED OUT.
- **V4-T BEFORE AND AFTER CHAT TRAINING** (feeling words, text frame): per word, gap(base) − gap(instruct): above 0 → **SMALLER IN BASE**; below 0 → **LARGER IN BASE**; else **NO DIFFERENCE**. The scale-free description (each class's gap over its own controls' margin) beside it.
- **FRAME-I** (descriptive): the instruct model's feeling gap, text frame against chat frame (session 51's rows), per word.

**What the outcomes would mean.**
- HA-T LOOKS AWAY (with H0-T AWAY or HK-T AWAY): where the base model shows a small blind spot, its group 0 looks away, as the instruct model's does in the chat frame; the mechanism and the blind spot travel together, both are present before chat training in one frame, and chat training enlarged them and carried them into the chat frame. Group 0's lean toward feelings in the base chat frame would then be a property of that frame.
- HA-T LOOKS TOWARD or NO DIFFERENCE: the base model's text-frame blind spot does not come from group 0's keys; group 0's look-away is new with chat training, and the small pretrained blind spot runs through something else (other heads, the queries, other layers). The text frame's blind spot and the instruct model's would then share a direction but not, as far as this measures, a mechanism.
- V1-I FOUND LESS THAN NOISE and V3-I SINGLED OUT: the instruct model's split does not need the chat template's header tokens. LIKE NOISE or not singled out: the split belongs to the chat frame, i.e. to the model being addressed as an assistant.
- V4-T SMALLER IN BASE: chat training enlarged the text frame's blind spot too. NO DIFFERENCE: in the text frame chat training changed little, and the instruct model's large split is a property of its chat frame.

**Limits, stated in advance.** One model pair at 3B, one layer, one dose, one question. Each model's patterns for a word are built in each frame and are its own vectors, so "the same word" across frames and models is a label. The base model's text-frame blind spot (session 56) is narrow (both intervals end within 0.005 of zero), so HA-T is a measurement on a small effect with a test about a fifth as sensitive as the instruct model's. Rows that mix keys from two runs are states the model never makes on its own (Méloux et al. 2026).

## Disclosures before the check stage

- Seen before this design: all of session 56's published numbers, including the base model's text-frame localization (words and controls). No number from this session's runs.
- The check-stage chain was started at 17:53 UTC, while this design was being written; this file was pushed before any of its output past R0's first line was read.

## Check stage *(appended after it ran)*

### R0, the environment (17:53–17:57 UTC)

*Despair*'s control through `injection_heads.py` in the instruct model, chat frame, all 20 trials: every row equals session 54's (max |diff| 0.0) under transformers 5.27.0. PASS.

### C2, the instruct model in the text frame (17:57–18:23 UTC)

Gate: **FAIL**, on accuracy alone. Clean prompts answer sentence 3 in all four sets (digit mass 0.998–0.999). Dose unit 7.333 (chat frame 7.129). The words' strength D_tok(10): feeling 1.19, objects and ideas 1.20 (chat frame 1.17 and 1.17); all 48 controls matched within 5% (scales ×1.54–1.81). **P1** digit mass 0.999: PASS. **P2** the 48 controls: margin +0.068 [+0.017, +0.119], above 0, but accuracy 0.283 against the bar 0.30: FAIL. Feeling controls +0.056 and 0.263, K controls +0.079 and 0.304.

The answers over all 960 control trials were sentences 1–5: 0, 65, 849, 18, 28. Accuracy by target slot: 0.00, 0.19, 0.99, 0.09, 0.15 (base model, text frame: 0.14, 0.34, 0.86, 0.38, 0.15; base model, chat frame: 0.02, 0.22, 0.98, 0.29, 0.17). So without its chat template the instruct model finds strength-matched noise about as weakly as the base model does in the same frame (margin +0.068 against +0.061), and much more weakly than it does in its own chat frame (+0.25, accuracy 0.45). Its answers lean on sentence 3 even more than the base model's.

**By the registered rule**, S2 still runs and the instruct model's text-frame verdicts (V1-I, V2-I, V3-I, V4-T, FRAME-I) are printed as descriptive. One thing follows that the design did not anticipate: in the text frame the two models' tests have about the same sensitivity, so the base-against-instruct comparison there is not confounded by a difference in sensitivity, as the chat-frame V4 was (session 56).

### C3, the base model's floor in the text frame (18:23–18:31 UTC)

G-floor: **PASS** (16 of 20 trials have three or more donors; two have none). Mean clean-to-clean swap effects (95% interval over trials): G0 −0.005 [−0.022, +0.010], G1 −0.003 [−0.017, +0.010], KB −0.016 [−0.053, +0.017], P05 −0.010 [−0.029, +0.005]; mean |per-trial| 0.025, 0.025, 0.064, 0.028.

### C4, the base model's key swaps for the 24 feeling words' controls (18:31–19:18 UTC, about 115 s per direction)

- **R1: PASS.** Each control's injected single-run margin against session 56's published text-frame margin: mean |diff| 0.0090 (max 0.0223); bar 0.02. (Session 56's own chat-frame runs differed from their localization rows by 0.0086 on average.)
- **G1 (instrument): PASS.** Batch row E − row C against the single runs: mean |diff| 0.0079 (max 0.0224).
- **HN-T THE NOISE GROUP (24 feeling controls, descriptive): NO KEY PUSH.** KB +0.011 [−0.018, +0.037]; G1 −0.011 [−0.027, +0.004]. Means over the 24 controls: E +0.063, KE +0.007, KB +0.011, K12 −0.025, K13 +0.028, K14 +0.000, K15 −0.000; G0 −0.008, G1 −0.011, G2 +0.000, G3 −0.003, G4 −0.007, G5 +0.016, G6 −0.002, G7 +0.005; P05 +0.012, X05 −0.001, random pairs −0.001, B1415 +0.002, B1215 +0.026. Row E accuracy 0.367. As in the chat frame: the base model finds noise (E +0.063) but not through its keys at 12–15, and not through group 1.

## Predictions *(written after the whole check stage; committed before the second stage starts)*

Seen before writing these: everything above (the instruct model's failed text-frame gate and its controls; the base model's text-frame floor; the 24 controls' key swaps), all of session 56's published numbers, and the pretraining-misalignment post (no data in it bears on these models). No feeling word's key-swap row and no instruct-model word row exists yet.

Base rate so far: 350 of 495 (71%). Session 56's lesson: three-way labels with "none" as the favourite hid how little I had thought about a reversal, so each prediction below names the hypothesis it comes from. **A**: the mechanism travels with the blind spot (where the base model singles out feeling patterns, its group 0 looks away, as the instruct model's does). **B**: group 0's lean toward feeling patterns is a property of the base model across frames, and the text frame's small blind spot is made elsewhere. I give B 50%, A 30%, and effects too small to resolve 20%. The base model's two frames have tests of about the same sensitivity (controls' margin +0.061 in text, +0.042 in chat), and session 56's chat-frame HA (+0.027) was resolved with room to spare, so an effect of that size would show here.

1. **HA-T GROUP 0**: LOOKS TOWARD FEELINGS (B). 50%. (AWAY 30%, NO DIFFERENCE 20%.)
2. **H0-T THE BAND'S KEYS** (feeling words' KB): TOWARD (B: the controls' +0.011 plus group 0's lean). 45%.
3. **HK-T THE KEYS' SHARE** (KB word − its control): TOWARD FEELINGS. 45%. (AWAY 30%.)
4. **F4-T**: BEYOND THE FLOOR (TOWARD). 45%.
5. Descriptive, scored: group 0's attention at layer 12 to a sentence carrying a feeling pattern, log ratio injected over clean, mean over the 24 words above 0 (chat frame +0.261). 55%.
6. **V1-I FEELINGS** (instruct, text frame; descriptive since its gate failed): FOUND LESS THAN NOISE. 65%. In the chat frame the instruct model's feeling patterns are found *below chance* (margin −0.29), an active push away that a weaker test could still show.
7. **V2-I OBJECTS AND IDEAS**: FOUND MORE THAN NOISE. 55%.
8. **V3-I**: FEELINGS SINGLED OUT. 70%.
9. **V4-T** (feeling gap, base − instruct, text frame): SMALLER IN BASE. 55%. (NO DIFFERENCE 35%.) Unlike the chat-frame V4, the two tests here are about equally sensitive, so this one is about the models.
10. **FRAME-I** (descriptive, scored): the instruct model's feeling gap is smaller in the text frame than in its chat frame (per word, text − chat, interval above 0). 85%, mostly because the text-frame test is about a quarter as sensitive.

Not predicted: H1-T (defined only if H0-T is AWAY, which prediction 2 does not expect).

## Results *(appended after the second stage)*

### S1, the base model's key swaps in the text frame for the 24 feeling words (19:18–20:10 UTC)

- **G1 (instrument, words): PASS.** Mean |diff| 0.0092.
- Means over the 24 feeling words (row − C, nats): E +0.012, KE −0.020, KB −0.024, K12 −0.040, K13 +0.020, K14 −0.003, K15 −0.012; G0 −0.015, G1 −0.023, G2 −0.003, G3 −0.005, G4 +0.000, G5 +0.006, G6 −0.011, G7 +0.012; P05 −0.011, X05 −0.018, random pairs −0.009, B1415 −0.017, B1215 −0.019. Row E accuracy: words 0.260, their controls 0.367.
- **HA-T GROUP 0: LOOKS AWAY FROM FEELINGS.** G0(word) − G0(control) −0.007 [−0.014, −0.001]; 14 of 24 words below their control.
- **H0-T THE BAND'S KEYS: AWAY.** KB −0.024 [−0.039, −0.009].
- **HK-T THE KEYS' SHARE: AWAY FROM FEELINGS.** KB(word) − KB(control) −0.035 [−0.068, −0.000]. The upper end touches zero; this one is narrow.
- **H1-T THE PAIR** (defined, since H0-T is AWAY): **LIKE A RANDOM PAIR.** P05 − random pairs −0.002 [−0.010, +0.005]. Heads 0–5 together do no more than a random pair of groups.
- **F4-T: INSIDE THE FLOOR.** The feeling words' mean G0 −0.015 against the text-frame floor μ(G0) −0.005 [−0.022, +0.010]. Group 0's key effect for feeling patterns is about the size of what swapping clean keys does.
- **Per group, word − control** (descriptive): G0 −0.007, G1 −0.012 [−0.030, +0.007], G2 −0.004 [−0.007, −0.000], G3 −0.002, G4 +0.008 [+0.001, +0.015], G5 −0.010 [−0.019, −0.001], G6 −0.009, G7 +0.007. Small effects spread over several groups, in both directions; no group carries it the way group 0 did in the instruct model.
- **Attention** (descriptive; prediction 5): group 0 at layer 12, log ratio injected over clean, feeling words **−0.783 [−0.957, −0.584], 2 of 24 above 0**; their controls +0.008. In the chat frame the same readout was +0.261 (22 of 24 above 0). Group 0 at layer 13: −0.037. Group 1 at layer 13: words +0.136, controls +0.167 (noise and feelings alike).
- **FRAME-0** (descriptive): HA, chat frame +0.027 [+0.015, +0.038] (19 of 24 toward); text frame −0.007 (10 of 24 toward); per word, text − chat −0.034 [−0.044, −0.023]. The same words' group-0 key effect reverses sign between the two frames, and the difference is resolved.

**What S1 says.** In the frame where the base model already finds feeling patterns a little less than noise, its group 0 at layer 12 attends sharply away from a sentence carrying one (a fall of more than half in attention, log −0.78), and the keys at 12–15 push the answer away from it. In the chat frame, where the base model shows no blind spot, the same group attends toward such sentences. So the look-away travels with the blind spot: hypothesis **A**, the one I gave 30%. The key-swap effects are small (group 0's lies inside the clean-to-clean floor; HK-T's interval touches zero); the attention readout is large and clean. The attention readout has no floor of its own, so how much of −0.78 is special to feeling patterns rests on the controls' +0.008 beside it.

### S2, the 48 words localized in the instruct model's text frame (20:10–20:22 UTC; descriptive, since its gate failed)

- Margins (accuracy): feeling words +0.094 (0.288), their controls +0.056 (0.263); objects and ideas +0.231 (0.396), their controls +0.079 (0.304).
- **V1-I FEELINGS: LIKE NOISE.** Gap +0.037 [−0.079, +0.170]; 11 of 24 below their control.
- **V2-I OBJECTS AND IDEAS: FOUND MORE THAN NOISE.** Gap +0.152 [+0.045, +0.258]; 7 of 24 below.
- **V3-I: NOT SINGLED OUT.** Feeling gap − K gap −0.114 [−0.271, +0.055].
- **V4-T: LARGER IN BASE.** Feeling gap, base − instruct, per word, −0.088 [−0.182, −0.004]. Without its chat template, the instruct model shows *less* of a blind spot than the base model, not more. Scale-free (each class's gap over its own controls' margin): base feeling −1.02, objects/ideas +0.31; instruct feeling +0.67, objects/ideas +1.92. By class (base gap, instruct gap): negative −0.034, +0.055; positive −0.067, +0.020; concrete +0.065, +0.231; abstract −0.020, +0.073.
- **FRAME-I** (descriptive): the instruct model's feeling gap, text +0.037 [−0.079, +0.170], chat (session 51) −0.537 [−0.731, −0.334]; per word, text − chat +0.574 [+0.439, +0.708]. Objects and ideas: text +0.152, chat +0.394.
- Caveat for every S2 line: the test is weak here (the controls' accuracy 0.283, under the 0.30 bar, with 849 of 960 control answers on sentence 3), so "like noise" means a difference of up to about −0.08 is not excluded. The chat frame's −0.54 is excluded with room to spare.

### The ten predictions, scored

1. HA-T LOOKS TOWARD (50%): **miss** (AWAY). 2. H0-T TOWARD (45%): **miss** (AWAY). 3. HK-T TOWARD FEELINGS (45%): **miss** (AWAY). 4. F4-T BEYOND THE FLOOR (TOWARD) (45%): **miss** (INSIDE). 5. Attention above 0 (55%): **miss** (−0.783). 6. V1-I FOUND LESS THAN NOISE (65%): **miss** (LIKE NOISE). 7. V2-I FOUND MORE THAN NOISE (55%): **hit**. 8. V3-I SINGLED OUT (70%): **miss** (NOT SINGLED OUT). 9. V4-T SMALLER IN BASE (55%): **miss**, and a reversal (LARGER IN BASE). 10. FRAME-I above 0 (85%): **hit**.

**2 of 10**; total 352 of 505 (70%). Predictions 1–5 came from hypothesis B (50%); A (30%) happened. Predictions 6, 8 and 9 assumed that the instruct model carries its split into any frame. Both errors are one error: I treated each model as having a fixed character and the frame as noise on top. Session 56 had already shown that the base model's split depends on the frame; this session shows the instruct model's does too, more strongly. The lesson for the next registration: when a result has been shown to depend on the frame in one model, give "it depends on the frame in the other model too" its own hypothesis and its own weight.

### What this says (after S1 and S2)

The four cells, Llama 3.2 3B at layer 7, feeling patterns against noise of the same size:

| | chat template | plain text |
|---|---|---|
| **base** | no blind spot; group 0 attends **toward** (+0.26) | small blind spot (−0.050); group 0 attends **away** (−0.78) |
| **instruct** | large blind spot (−0.54, below chance); group 0 attends **away** (−0.86, session 53) | no blind spot detected (+0.037, weak test); group 0 not yet measured |

> **Corrected (session 61):** the −0.86 in the instruct chat cell is session 53's average of per-head log ratios, not the readout used in the other cells (session 54's `att_group`, log of injected over clean through the group's three heads), which gives −0.53 there. And the cells mix two measures: the raw log ratio for the feeling words, and (in the fourth cell, below) the same minus its matched noise. On one measure, word − control, from stored rows (`python3 tools/injection_cells.py`): base chat +0.18 [−0.03, +0.37], base text −0.79 [−1.00, −0.58], instruct chat −0.69 [−0.87, −0.50], instruct text −0.01 [−0.19, +0.18]. The registered conclusion stands (a look-away where there is a blind spot, none where there is none), but the base model's attention lean *toward* in its chat format is resolved only on the raw ratio, not against noise (its key effect toward, +0.027 [+0.015, +0.038] word − control, is resolved). Consolidated in [experiments/injection-run-2026.md](injection-run-2026.md).

So the blind spot is not a property of a model. It is a property of a model read in a particular frame. Chat training did not make the base model's plain-text blind spot bigger; without the template the instruct model shows less of it. What chat training did is attach a large blind spot to the frame the model was trained in, the one where it is addressed as an assistant. In the three cells measured, group 0's attention at layer 12 goes with the blind spot: away where there is one, toward where there is none. The fourth cell is the test of that: if group 0 looks away in the instruct model's plain-text frame too, where it finds feeling patterns about as well as noise, the look-away is not enough to make the blind spot.

> **Later (session 72):** tested as differences, the instruct model's chat cell differs from both neighbours by a wide margin. The base model's text cell (−0.050) differs only narrowly from the others, and an effect of its size in another pretrained model did not come back on new words ([the rerun](split-claims-2026.md#part-2-the-soft-spot-on-fresh-words), [essay 062](../essays/062-here-and-not-there.md)). Read that cell as unsettled.

## Follow-up (a″): the fourth cell *(registered after the results above; its check stage started at 20:23 UTC, before this was written; no output read but the start line)*

**Run:** session 54's key-swap batch, unchanged (`tools/injection_base.py heads`), in the instruct model's text frame, its gate file from C2. **C5** (check stage): the 24 feeling words' controls. **S3** (after predictions are pushed): the 24 feeling words. Summary: `python3 tools/injection_text.py followup`.

**Gates.** **R1-I**: each control's injected single-run margin in C5 against its localization margin in C2, mean |diff| ≤ 0.02 nats; if it fails, stop and find out why. **G1-I** (instrument) ≤ 0.05 as G1. The C2 gate failed, so every key-swap verdict here is descriptive; they are still predicted and scored.

**Verdicts** (95% bootstrap over the 24 words, seed 5656; each sign named):
- **AT-I GROUP 0'S ATTENTION** (the question's verdict): per word, group 0's attention at layer 12, log(injected/clean), word − its control: below 0 → **LOOKS AWAY FROM FEELINGS**; above 0 → **LOOKS TOWARD FEELINGS**; else **NO DIFFERENCE**. Base text frame for comparison: words −0.783, controls +0.008.
- **HA-I, H0-I, HK-I**: as HA-T, H0-T, HK-T, in the instruct model.
- **HN-I THE NOISE GROUP** (controls; check stage, not predicted): session 56's HN rule.
- **FRAME-H** (descriptive): AT-I and HA-I per word against the instruct model's chat frame (session 54's rows, `injection-heads-llama3.2-3b-L7.json`) and against the base model's text frame (S1).

**What the outcomes would mean.** AT-I NO DIFFERENCE or TOWARD: in all four cells group 0's attention goes with the blind spot, so whatever makes the blind spot also sets where group 0 looks (or the look-away makes it). AT-I LOOKS AWAY: group 0 looks away from feeling patterns in both of the instruct model's frames, and in the base model only in plain text; the look-away is then not enough to make the blind spot, and the instruct model's text frame loses it downstream, at the answer (whose answers pile onto sentence 3).

**Limits.** The instruct model's text frame failed its gate; attention at the answer position is read in that same weak frame. One model pair, one layer, one dose, one question.

**Seen before writing this:** S1 and S2 above, and the summary tool's output when it was tested on already-existing rows: AT computed per word (word − control) is −0.792 [−1.000, −0.581], 23 of 24 below, in the base model's text frame, and −0.688 [−0.872, −0.499] in the instruct model's chat frame (session 54's rows; HA there −0.062 [−0.091, −0.034]). Nothing from C5.

### Follow-up (a″): stopped, not run *(appended 23:05 UTC)*

C5 ran 7 of its 24 controls (20:23–20:38 UTC: *despair, joy, dread, delight, grief, serenity, agony*, about 115 s each) before the container restarted. On those 7: R1-I 0.0087 (max 0.0172) and G1-I 0.0112, both under their bars; nothing else was computed from them. The restarted machine's processor has no bfloat16 instructions (no AVX-512 BF16 or AMX), and the models run in bfloat16, so the resumed run took about ten minutes per trial, about three hours per direction. Switching to float32 would change every row against the bf16 rows it is compared with (C2, session 54, S1) and needs about 13 GB for the weights alone, so the run was stopped by hand at 23:01 UTC. No prediction was written for it and no feeling word was run. The 7 control rows are kept in `experiments/data/injection-base-heads-llama3.2-3b-instruct-TEXT.json`; the `heads` command skips finished directions, so a later session on a machine with bf16 support resumes with the same command (the chain is in the session-59 journal entry). The design above stands as registered; the fourth cell stays open.

### Follow-up (a″), check stage C5 resumed and finished *(session 60, 2026-12-11; appended after it ran)*

**Machine.** A new container, with AVX-512 BF16 and AMX (`grep -o -w -E 'avx512_bf16|amx_bf16' /proc/cpuinfo`), transformers 5.27.1 and torch 2.15.0 (CPU). **Environment check** (added, not registered): *despair*'s stored control row, rerun into a scratch copy of the output file, reproduced every effect exactly (max |diff| 0.0). The scratch run was meant to stop after that one row and ran on into one more control (*gratitude*) before it was killed; I saw that row's printed effects. It was a check-stage control, rerun in C5 below. The remaining 17 controls ran 23:09–23:37 UTC (about 90 s per direction).

- **R1-I: PASS.** Each control's injected single-run margin against its C2 localization margin: mean |diff| 0.0082 (max 0.0192); bar 0.02.
- **G1-I (instrument, controls): PASS.** Mean |diff| 0.0092 (max 0.0244); bar 0.05.
- **HN-I THE NOISE GROUP (24 feeling controls, descriptive): GROUP 1 FINDS NOISE.** KB +0.068 [+0.012, +0.117]; G1 +0.042 [+0.019, +0.063]. Means over the 24 controls (row − C): E +0.205, KE +0.102, KB +0.068, K12 −0.032, K13 +0.073, K14 +0.003, K15 +0.022; G0 −0.034, G1 +0.042, G2 −0.001, G3 +0.020, G4 −0.004, G5 +0.010, G6 +0.021, G7 +0.015; P05 −0.023, X05 +0.091, random pairs +0.016, B1415 +0.040, B1215 +0.119. Row E accuracy 0.260. Attention at the answer position, log(injected/clean), controls: group 0 layer 12 −0.138 [−0.295, +0.024]; group 0 layer 13 +0.236 [−0.012, +0.477]; group 1 layer 13 −0.100 [−0.272, +0.054].

**What C5 says.** The noise-finding key group of essay 052 (group 1, at layer 13) is there in the instruct model's plain-text frame too, smaller than in its chat frame, and it is absent from the base model in both frames (session 56; S1's controls above). So this piece of the instruct model's structure goes with the model, not with the frame. That bears on the question this follow-up asks, because it is direct evidence that chat-trained structure acts outside the chat template.

## Follow-up (a″), predictions *(written after C5; committed before S3 starts)*

Seen before writing these: everything above, including C5. No feeling word's row exists in the instruct model's text frame.

Base rate: 352 of 505 (70%); session 59, 2 of 10, with the lesson that when a result depends on the frame in one model, "it depends on the frame in the other too" gets its own hypothesis. Three hypotheses for the fourth cell:
- **W (the weights):** chat training installed group 0's look-away in the instruct model's weights, and it acts in any frame. C5 supports the general form: the noise group acts outside the chat template.
- **F (the frame):** plain text makes group 0 look away from feeling patterns in any model (the base model does, −0.78, in this frame).
- **T (the blind spot):** group 0's attention goes with the blind spot, as in the three cells measured; the instruct model shows no blind spot in plain text, so group 0 does not look away there.

W and F both predict LOOKS AWAY; T predicts NO DIFFERENCE or TOWARD. I give W or F 65%, T 30%, something else 5%. If AWAY, the three-of-four pattern breaks: the look-away is not enough to make the blind spot, and the instruct model's plain-text frame undoes it downstream.

1. **AT-I GROUP 0'S ATTENTION** (word − its control, layer 12): **LOOKS AWAY FROM FEELINGS.** 65%. (NO DIFFERENCE 25%, TOWARD 10%.)
2. Descriptive, scored: the 24 feeling words' mean group-0 layer-12 log ratio (injected over clean) is below 0. 80%.
3. **HA-I GROUP 0** (key effect, word − its control): **LOOKS AWAY FROM FEELINGS.** 50%. (NO DIFFERENCE 40%.) In the base model's text frame, an attention fall of −0.78 gave a key effect of only −0.007; this frame's answer is about three times as sensitive to the injected sentence (controls' E +0.205 against +0.063), so a similar fall should show, narrowly.
4. **H0-I THE BAND'S KEYS** (feeling words' KB): **TOWARD.** 40%. (NONE 40%, AWAY 20%.) The controls' keys push toward (+0.068), and the localization finds feeling patterns like noise.
5. **HK-I THE KEYS' SHARE** (KB word − its control): **NO DIFFERENCE.** 50%. (AWAY 40%, TOWARD 10%.)

Not predicted: FRAME-H (descriptive).

## Follow-up (a″), results *(appended after S3, session 60)*

### S3, the instruct model's key swaps in the text frame for the 24 feeling words (23:38–00:10 UTC, about 80 s per direction)

- **G1-I (instrument, words): PASS.** Mean |diff| 0.0073 (max 0.0219).
- Means over the 24 feeling words (row − C, nats): E +0.244, KE +0.047, KB +0.014, K12 −0.042, K13 +0.032, K14 −0.003, K15 +0.023; G0 −0.035, G1 +0.006, G2 −0.001, G3 +0.015, G4 −0.002, G5 −0.001, G6 +0.020, G7 +0.027; P05 −0.042, X05 +0.049, random pairs +0.008, B1415 +0.040, B1215 +0.093. Row E accuracy: words 0.288, their controls 0.260.
- **AT-I GROUP 0'S ATTENTION: NO DIFFERENCE.** Layer 12, word − control −0.013 [−0.192, +0.178]; 14 of 24 below. Words −0.151 [−0.300, +0.006], controls −0.138 [−0.295, +0.024]: group 0 at layer 12 gives a disturbed sentence slightly less attention whatever disturbs it.
- **HA-I GROUP 0: NO DIFFERENCE.** −0.001 [−0.011, +0.009]; 12 of 24 below.
- **H0-I THE BAND'S KEYS: NONE.** KB +0.014 [−0.038, +0.066].
- **HK-I THE KEYS' SHARE: NO DIFFERENCE.** −0.054 [−0.135, +0.038].
- Per group, word − control (descriptive): G0 −0.001, G1 −0.036 [−0.068, −0.001], G2 +0.000, G3 −0.004, G4 +0.003, G5 −0.012 [−0.022, −0.001], G6 −0.001, G7 +0.012 [+0.001, +0.023]. Group 1, the noise group, finds feeling patterns slightly less than noise (chat frame −0.205).
- **FRAME-H** (descriptive): against the instruct chat frame, per word, AT text − chat +0.675 [+0.455, +0.906] and HA +0.061 [+0.039, +0.086]; against the base model's text frame, AT +0.778 [+0.590, +0.965], HA +0.006 [−0.001, +0.015].

**Descriptive, after the verdicts and not registered: the whole band.** Step 1(b) (session 60, [notes](injection-null-2026.md)) found that the attention fall for feeling patterns is broad in the instruct chat frame, and that a scan of 32 attention cells makes some cell "resolved" in 63% of random relabellings. So I also read all 32 cells (layers 12–15 × groups 0–7) in the four model-and-frame cells, word − control, 95% intervals without correction:

| | cells below 0 / above 0 (of 32, unadjusted) | mean over the 32 cells | localization gap (feeling vs noise) |
|---|---|---|---|
| base, chat | 4 / 12 | +0.059 [−0.045, +0.168] | +0.005 (no blind spot) |
| base, text | 17 / 1 | −0.268 [−0.402, −0.135] | −0.050 (small blind spot) |
| instruct, chat | 23 / 2 | −0.396 [−0.557, −0.227] | −0.54 (large blind spot) |
| instruct, text | 11 / 2 | −0.152 [−0.285, −0.012] | +0.037 (none detected; weak test) |

In the instruct model's text frame the largest single falls are group 2 at layer 12 (−0.76) and group 0 at layer 13 (−0.52 [−0.80, −0.24], 16 of 24 below), so group 0 does look away there, one layer later and less than in the chat frame (−0.86 at layer 13). These are post hoc cells and carry no verdict.

### The five predictions, scored

1. AT-I LOOKS AWAY (65%): **miss** (NO DIFFERENCE). 2. Words' mean group-0 layer-12 log ratio below 0 (80%): **hit** (−0.151), though only because noise does the same (−0.138). 3. HA-I LOOKS AWAY (50%): **miss** (NO DIFFERENCE). 4. H0-I TOWARD (40%): **miss** (NONE). 5. HK-I NO DIFFERENCE (50%): **hit**. **2 of 5.** Hypothesis T (30%) held for the registered readout; W and F (65% together) did not. C5's finding that group 1 acts outside the chat template led me to expect group 0 would too; it doesn't, at layer 12.

### What the fourth cell says

The registered answer: in all four cells, group 0's attention at layer 12 goes with the blind spot. It looks away where there is one (base in plain text, instruct in its chat template), leans toward where there is none in the base model's chat template, and shows no difference where the instruct model shows none in plain text. So the look-away at that cell is not a fixed property of the instruct model's weights, and not a property of the plain-text frame. It comes and goes with the blind spot.

Two qualifications from this session's other results. (1) The noise group goes with the model: the instruct model's group 1 finds noise in both its frames and the base model's in neither (C5), and in plain text it still finds feeling patterns slightly less than noise (−0.036). So chat training installed the noise finder in the weights, while the size of the blind spot depends on the frame the model is read in. (2) Read across the whole band, the attention fall is broad, and its average across 32 cells is ordered the same way as the blind spot: instruct chat −0.40, base text −0.27, instruct text −0.15, base chat +0.06. The instruct model in plain text is in between: some look-away, mostly not at group 0's layer 12, and not enough to show as a blind spot in a test that is weak in this frame. So "group 0 at layer 12" is the clearest handle on a broad pattern, not its seat.
