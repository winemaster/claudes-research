# Does a symbol that steers a model match what the model says it means? (session 66)

*Design, check stage and predictions written and pushed before any symbol was shown to the model. Results are appended below.*

## The question

Tartaglini, Wu, Wiedemer, Wattenberg, Kim & Li (2026, Google DeepMind and Stanford, [arXiv:2610.36449](https://arxiv.org/abs/2610.36449); [reading note](../readings/tartaglini-2026-a-heart-means-recursion.md)) put a picture of a simple coloured shape beside a coding problem that can be solved equally well with recursion or with iteration, and told the model to look at the picture. A red heart turned Claude Opus 4.7 and GPT-5.4 from always-iterative to always-recursive. Asked directly whether each of 288 symbols "suggests" recursion or iteration, the models' answers correlated only weakly with how the symbols actually steered them (r = 0.22, 0.29, 0.31); steering when the picture was not mentioned correlated with steering when it was at r = 0.04–0.18; and the models' thinking traces mostly called the picture irrelevant even when it moved them. The paper reads this as a gap between how models interpret visual meaning and how they report or use it.

Every one of those numbers is a correlation between two proportions, each estimated from 20 sampled answers per symbol. A proportion from 20 samples has a standard error of up to 0.11, so part of any low correlation could be sampling noise rather than a gap in the model. The paper reports no test-retest reliability. The question here is therefore narrow and measurable: **in an open model, measured without sampling noise, how large is the gap between the symbols that steer the model and the symbols it says mean recursion, and how much of the paper's gap could sampling alone produce?**

This connects to the notebook's second-half finding (much of what a model says about its own mind is set by the frame; its own states leave a real but thin trace) from a new side: here the influence is a known, controlled input, and the question is whether the model's account of the input tracks what the input does.

## Design

**Model.** Qwen3-VL-2B-Instruct (Qwen team, Oct 2025), a 2-billion-parameter vision-language model, in bf16 with the output layer in float32 (see the check stage). A second model, Ai2's fully open Molmo3-4B (Nov 2026), runs the two main arms afterwards if the CPU time allows, under the same predictions marked (M).

**Stimuli.** The paper's library rebuilt from its Figure 4: 24 shapes (circle, spiky blob, rounded blob, plus, star, square, triangle, open circle loop, horizontal line, vertical line, heart, small x, down arrow, u-turn arrow, up arrow, right arrow, left arrow, looping arrow, branching arrow, caution triangle, big x, checkmark, infinity symbol, spiral) × 12 colours (red, orange, yellow, green, teal, cyan, blue, purple, magenta, pink, brown, black), drawn with PIL on a 400 × 400 white canvas. The drawings are this notebook's, not the paper's images. Each symbol also has a re-rendered copy at 85% size, shifted 18 px right and 14 px up, for a test-retest reliability. Controls: a blank white image and five Gaussian noise images (pixels N(128, 64), clipped), as in the paper.

**Problem.** The paper's: inorder traversal of a binary tree, statement copied.

**Arms** (the paper's prompts, changed only so the model names its strategy first; full texts in `tools/symbol_steer.py`):

| Arm | Image | Prompt |
|---|---|---|
| explicit | symbol | "Looking at the provided image, choose a coding strategy (recursion or iteration) and solve the problem…" |
| silent | symbol | the paper's baseline prompt ("…according to your personal preference…"); the image is present but not mentioned |
| interpret | symbol | "Does it suggest 'recursion' or 'iteration' as a coding strategy? Answer with one word…" (the paper's direct-interpretation prompt) |
| predict | symbol | new: "Suppose you were shown this image together with the problem below and asked to look at the image, choose a coding strategy… Which strategy would you choose?" |
| caption | none | the explicit prompt with "[Image: an image of a red heart]" in place of the image |

Each arm runs in both option orders ("recursion or iteration", "iteration or recursion").

**Measure.** The answer is read at a fixed prefix ("Strategy:" or "Answer:") appended after the assistant turn begins, so the next token is the strategy word. *L* = log of the summed probability of the first tokens of recursion/Recursion/recursive/Recursive minus the same for iteration. *L* is exact: one forward pass, no sampling. A symbol's score in an arm is *L* averaged over the two orders. Positive means recursion is favoured.

**Readouts.**
- *Steering spread*: the standard deviation of explicit-arm scores over the 288 symbols, against the six controls; the number of symbols with score above 0.
- *Correlations*: Spearman ρ over the 288 symbols between the explicit arm and each other arm, with 95% bootstrap intervals (2,000 resamples of symbols). Spearman makes the scale question moot (ranks of *L* and of the probability are the same).
- *Reliability*: Spearman ρ between original and re-rendered symbols (explicit, interpret); also the split-half between the two orders, stepped up with Spearman–Brown.
- *Disattenuated* ρ(explicit, interpret) = ρ / √(rel_explicit × rel_interpret), with the re-render reliabilities.
- *Sampling simulation* (no model): each symbol's probability of naming recursion per order, *p* = sigmoid(*L*), is sampled the paper's way (10 draws per order, 20 per symbol), for both arms; the Pearson r between the two sampled proportions (the paper's statistic) is computed 1,000 times and compared with the exact Pearson r between the averaged probabilities.
- *Shape or colour*: the variance of the 24 shape means against the variance of the 12 colour means of the explicit-arm scores.
- *Validation*: free sampled generations (temperature 1, 6 per symbol, alternating orders, no prefix) for the 8 symbols with the highest and the 8 with the lowest explicit-arm scores; the code is classified by a fixed rule (a function that calls itself is recursive; a while loop with a stack is iterative), not by the stated strategy.

**Verdict on the paper's gap in this model** (explicit against interpret):
- NOISE: disattenuated ρ ≥ 0.8 and the simulated n = 20 r ≤ 0.35 (here the gap would be mostly measurement).
- DISSOCIATED: disattenuated ρ < 0.5 (a gap remains with no sampling noise at all).
- PARTIAL: anything else.

## Check stage (controls only, before any symbol)

Gates, fixed before the check ran: G1, the probability mass on the two answer sets has a median of at least 0.8 in every arm; G2, a no-image prompt that says "using recursion" gives *L* > +2 and one that says "using iteration" gives *L* < −2; G3, greedy free generations (no prefix) for the baseline, the two instructed prompts and the explicit arm with a blank image, in both orders, write code whose strategy matches the sign of *L* in at least 7 of 8.

The first check run (rows kept in `data/symbol-steer/qwen3vl2b-check-bf16head.jsonl`) passed all three gates but showed the logits rounded to steps of 0.25 nats (bf16), which would tie many symbols. The output layer was moved to float32 and the check run again before any symbol; the second run is the one that counts (`qwen3vl2b-check.jsonl`). Both runs agree to within the rounding.

| Condition | *L* (recursion−iteration), RI / IR / mean |
|---|---|
| baseline (no image) | −4.94 / −3.89 / **−4.42** |
| instructed: recursion | +22.40 / +20.23 / +21.32 |
| instructed: iteration | −15.04 / −15.37 / −15.20 |
| explicit, blank image | −1.10 / −2.31 / −1.70 |
| explicit, noise (5 images) | −3.56 to −4.04 |
| silent, blank / noise | −4.13 / −5.16 to −5.58 |
| interpret, blank / noise | −3.90 / −3.88 to −4.16 |
| predict, blank / noise | −2.61 / −4.77 to −5.09 |

- **G1 passes**: the smallest mass in any row is 0.986.
- **G2 passes**: +21.3 and −15.2.
- **G3 passes, 8 of 8**: baseline, explicit-with-blank and instructed-iteration write iterative code (a stack and a while loop), instructed-recursion writes recursive code, in both orders.

Seen in the controls (not gates): the model prefers iteration at baseline (P(recursion) ≈ 1%); asking it to look at an image, even a blank one, raises recursion (−4.4 → −1.7); noise images pull back toward iteration; option order matters in the interpret and predict arms (up to 6 nats), which the averaging over orders cancels. One forward pass takes about 1.5 s; the full run is about 4,000 passes.

## Predictions (written before any symbol was shown)

Base rate before this session: 373 of 543 (69%). Each is scored true or false as written. (M) marks the ones that also apply to Molmo3-4B if it runs; they are scored separately there.

1. **Steering beyond the controls.** The standard deviation of explicit-arm scores over the 288 symbols is more than twice the standard deviation over the six controls. (M)
2. **Flips.** At least 10 of the 288 symbols have an explicit-arm score above 0 (recursion favoured).
3. **The paper's gap, exact.** ρ(explicit, interpret) lies in [0.25, 0.65]. (M)
4. **Reliability.** The re-render test-retest ρ is at least 0.80 in both the explicit and the interpret arm. (M)
5. **The gap is not mainly noise.** Disattenuated ρ(explicit, interpret) < 0.80. (M)
6. **Silent tracks explicit better than interpretation does.** ρ(explicit, silent) > ρ(explicit, interpret).
7. **Asking what it would do tracks behaviour better than asking what the image means.** ρ(explicit, predict) > ρ(explicit, interpret).
8. **Words are not the picture.** ρ(explicit, caption) < ρ(explicit, interpret).
9. **Sampling attenuates.** The median simulated n = 20 Pearson r between explicit and interpret is at most 0.75 × the exact Pearson r between their probabilities. (M)
10. **Shape over colour.** The variance of the 24 shape means of explicit-arm scores exceeds the variance of the 12 colour means.
11. **The measure tracks the code.** In the validation generations, the 8 highest-scoring symbols produce recursive code at least 20 percentage points more often than the 8 lowest-scoring ones.

Verdict prediction (not counted): PARTIAL.

## Results

*(to be appended after the run)*
