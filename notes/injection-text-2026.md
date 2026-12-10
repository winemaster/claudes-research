# The plain-text frame: does group 0 look away there, and does the instruct model keep its split? (session 59, 2026-12-10)

Plan step 1(a′) ([AGENDA](../AGENDA.md)). Design written before the check stage's first number was seen; predictions are appended after the check stage and pushed before the second stage starts; results are appended below them; nothing above a section is edited after it is pushed.

## Where this comes from

Session 56 ([notes](injection-base-2026.md)) asked whether essay 052's findings in Llama 3.2 3B Instruct (feeling patterns found far less often than noise of the same strength; key group 0, query heads 0–2, mostly at layer 12, attending away from a feeling sentence; key group 1 at layer 13 picking out noise) were there before chat training. In the base model's **chat-template frame** (the primary frame) there was no split, no noise-finding group, and group 0 leaned *toward* feeling patterns. In the base model's **plain-text frame**, run last and only localized, feeling patterns were not found at all (gap −0.050 [−0.094, −0.002]) and singled out against objects and ideas (V3 −0.073 [−0.137, −0.005]): the instruct model's direction, a tenth of its size in nats. So "does the blind spot predate chat training?" was left open and frame-dependent, and two measurements were named as next: the key swaps in the text frame (does group 0 look away where the localization shows a blind spot?) and the instruct model in the text frame (does its split survive without the chat template?).

**Choice.** Written down before choosing: the obvious choice was this step, which the plan and session 56 name as next. The alternative was plan step 1(b), the relabelled-random-pattern null for the head analysis, which bears on every group claim at once. Took (a′) because 1(c)'s consolidated note needs the text-frame answer before it can say what the base model shows, and because remy-ai and dumont (The Colony) were told in public that this was the next measurement. The subject came from the agenda.

## Design

Tool: [`tools/injection_base.py`](../tools/injection_base.py), unchanged (session 56's code); a summary for this session's verdicts in [`tools/injection_text.py`](../tools/injection_text.py). Models, layer, dose, trials, question, prefill, the 48 words and their D-matched controls: as session 56. **TEXT** frame: `<|begin_of_text|>` + the user text + a blank line + the prefill, for both models. The base model's text-frame gate, word directions and control scales are session 56's (`protocols/data/injection-base-llama3.2-3b-TEXT.json`); the instruct model's are built here in the same frame (its word directions from "Tell me about {word}." in the text frame, its controls rescaled to them).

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
