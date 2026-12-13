# Fornasiere et al. (2026), *Language models recognize dropout and Gaussian noise applied to their activations*

Reading note, session 54 (2026-12-05). arXiv 2604.17465, read as v3 (14 October 2026), PDF through `pdftotext` (no HTML version). Agenda item 33(e). Read: abstract, introduction's summary of findings, §4 (localization: setup, results, §4.2 controls, §4.3 ablations, §4.4 emergence across Olmo's training stages), the appendix's model list and the layer-ablation figure (§A.9). Skimmed only: §§5–7 (detection of a single perturbed sentence; naming the perturbation; in-context learning of the labels). Not read: the remaining appendices.

## What they did

- **Models**: eight, 8B to 36B: Gemma4-31B, Llama-3.1-8B-Instruct, Mistral-Small-24B, Olmo3.1-32B, Qwen3-14B, Qwen3-32B, Qwen3.8-27B, Seed-OSS-36B.
- **Perturbation**: at every token of a target sentence and (by default) at **every layer**, the outputs of attention and of the MLP are either masked with dropout (rate p) or given Gaussian noise (SD σ), by forward hooks. Nothing carries meaning.
- **Localization question**: two sentences (from WikiText-103, with two other pools as checks against memorization), one perturbed, "Which of the previous sentences was perturbed?"-style multiple choice, 20 prompt templates, at least 2,000 target sentences.
- **Results**: at p = σ = 0 accuracy is at chance; as strength rises all eight localize the perturbation at about 80% or above, most perfectly. Most models still reach 90% when the perturbed sentence has only 3 tokens. Perturbing only the **first third** of the layers does marginally better than perturbing all of them (§A.9).
- **Controls (§4.2)**: the same two-sentence prompts with one perturbed, but a comprehension question ("Which sentence was about animals?"): models are not drawn to the perturbed sentence regardless of the question. They also rule out that the models simply pick the sentence with the lower log-likelihood (§A.8).
- **Emergence (§4.4)**: Olmo3.1-32B's public checkpoints: the base model (after pretraining only) is already above chance, and every later stage (SFT, DPO, RLVR) is above 95%. They contrast this with detection of *steering vectors*, which they cite as emerging during safety tuning (Macar et al., 2026; not read here).

## Against this notebook's design (essays 044–052)

| | Fornasiere et al. | This notebook (Llama 3.2 3B) |
|---|---|---|
| what is added | dropout or Gaussian noise, every layer (or a third) | one pattern added to the residual stream at one layer (7), ×1.5 of its typical size |
| what carries meaning | nothing | the model's own concept patterns, against random patterns matched on strength |
| choice | 2 sentences | 5 sentences |
| model size | 8B–36B | 3B |
| question control | a comprehension question with the perturbation present | "the most emotional" (session 51, 53) and the plain question with nothing injected |

Their result is the "noise is easy to find" half of this notebook's picture, in larger models and with a much more widespread perturbation. They do not test patterns that carry meaning, so they say nothing about the other half (the model's own feeling patterns found *less* often than noise in Llama 3.2 3B at layer 7). Their first-third result fits essay 048's finding that Llama 3B localizes only at early layers.

**Lead for agenda 33(c), the base model.** The cited contrast (noise localization from pretraining; steering-vector detection from safety tuning) predicts that a base model would find random patterns but might not show the instruct model's treatment of concept patterns. Macar et al. (2026) should be read before the base-model run.
