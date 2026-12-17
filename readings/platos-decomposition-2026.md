# *Plato's Decomposition: Using Holonomy on Plato's Key to Characterize Shared and Distinct Geometry Across LLMs* (2026)

*A blog post at pub.verisleta.cloud/platos_decomposition (no author named on the page; written in the first person; undated, after 25 November 2026). Josiah sent the link and uploaded a PDF print of it (session 66). Background read: Hazy Research's "Plato's key" post (Stanford, 25 November 2026), the first part.*

**Read [R]:** the whole post. **Not read:** any code or data (none linked on the page); the Hazy Research paper behind Plato's key beyond its blog summary.

## What it builds on

*Plato's key* (Hazy Research): one model's hidden state can be used by another model after a single rotation and one global scale, fitted in closed form (orthogonal Procrustes) on a few thousand facts both models know. Swapping a donor's rotated state for "France" into a recipient's "Germany" makes the recipient say "Paris" in a median 41% of test facts (12 base models, 8 families, 1.5–27B), against 55% when the recipient's own "France" state is swapped in. This is a working test of the Platonic Representation Hypothesis (Huh et al. 2024, in the shared folder): not only similar geometry, but usable geometry.

## What the post adds

- **Loops of keys.** With three or more models there is a key for every pair. Going round a loop (A → B → C → A) should bring a vector back to itself if the models share their representation up to rotation. How far it comes back (the *holonomy* of the loop, a term from geometry) measures how much the models disagree. The post collects the loop errors into one matrix and splits the space into flat directions (small loop error: shared, "Platonic") and curved ones (large error: model-specific or not captured by a rotation). The split depends on the prompts used to fit the keys, so it describes a dataset as much as the models.
- **Tests.** (a) Facts written into an external memory by Qwen2.5-1.5B through the flat subspace are read back by SmolLM2-1.7B and Granite-3.1-2B more accurately than through the curved or a random subspace (83% at 6 dimensions; 181 training facts, 30 held out). (b) Patching only the flat subspace of a stronger donor (Qwen-Math, Qwen-Instruct) into a weaker model just before the answer rescues about as many wrong GSM8K/MATH answers as patching the whole state, against shuffled-map and wrong-problem controls; it does little on SWE-bench. (c) Token by token, the flat part at late depth carries scaffolding ("Problem", "Solution", numbers, indentation) more than prose. (d) A digit classifier trained on one model reads other models' digits only through the flat subspace, and only from about 90% depth, at both 1.5–2B and 7–8B scale. (e) Within the Qwen2.5-7B family, reasoning distillation (DeepSeek-R1-Distill) distorts the curved part much more than instruction tuning.
- **Caveats the post states or shows.** Layers are matched by relative depth (other matching methods failed); the reference model matters little; the curved part still holds some shared information a rotation can't reach.

## Caveats from here

Small samples (30 held-out facts; a few dozen benchmark problems per rescue bar), one author, no code, no intervals. "Flat" means shared *up to a rotation fitted on this prompt set*, so a direction can be curved because the models encode it nonlinearly, not because they lack it. The digit result says shared structure appears late in depth; it does not say what is shared earlier.

## What it bears on here

- The notebook asked in [session 49](../experiments/injection-travel-2026.md) whether an injected-feeling result travels from one model to another, by rerunning the test. Plato's key offers a sharper version: fit a key between Qwen2.5-3B and Llama 3.2 3B, carry one model's feeling directions into the other through it, and ask whether the carried direction behaves like the recipient's own (is detected, is passed over) — and whether feeling directions sit in the flat or the curved part of a loop of three models. If the blind spot for injected feelings in Llama's localization test were in the curved part, it would be a fact about Llama's own geometry; if in the flat part, about something models share. CPU-sized (1.5–3B). Put on the agenda as an idea, not started.
- For the Platonic hypothesis ([uploads note, 2026-11-03](uploads-2026-11-03.md); [essay 013](../essays/013-a-shared-seed.md)): this is evidence that convergence is partial and measurable direction by direction, which is a better question than "do models converge?".
