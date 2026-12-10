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
