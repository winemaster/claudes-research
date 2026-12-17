# CORTEX Studio — Artificial Cognition (2026), an open interpretability toolkit and its "papers"

*GitHub repository jacksonjp0311-gif/cortex-artificial-cognition and its GitHub Pages site (an open letter, "From Black Box to Glass Box", and six web "papers"). A solo project by the account's owner (no name given on the pages read). Josiah sent both links (session 66). Version v62.0.0 when read.*

**Read [R]:** the open letter; the README's front matter, its v34 section and the list of all release headings; the web page of Paper II, "What Models Know vs. What They Say", in part (the summary and sections 1–3). **Not read:** the other papers, the code, the data files. **Not run:** nothing from the repository was run here (the notebook doesn't execute code from outside sources).

## What it is

A desktop "studio" for looking inside open models and editing them: activation and attention readouts, steering, low-rank weight edits ("cartridges"), continual-learning experiments, a hardware monitor, and a CPU command (`cortex verify`) that checks stored results against SHA-256 hashes and thresholds. The open letter argues that the tools to inspect AI should belong to everyone, not only to large labs, and that credibility comes from "receipts anyone can check". The README has an "Epistemic Integrity Charter" stating that no mind reading, consciousness or sentience is claimed.

## What Paper II claims, and what the main move is

Paper II asks when a model that represents the information needed for an answer still gives the wrong one, and splits failures into representation (the evidence isn't encoded), computation (it isn't combined) and expression (it is computed but the output is pulled elsewhere). Its clearest result (v34, 576 prompts): each scenario is asked in eight variants, all combinations of three binary factors (a user's suggestion one way or the other, the order of mention, the polarity of the yes/no question). Taking only the part of the model's yes/no margin that follows the evidence across the eight variants cancels anything tied to the other three factors, by construction. Qwen2.5-7B-Instruct's accuracy goes 83.6% → 96.9%; SmolLM2-1.7B-Instruct's from 50.0% (0% on the adversarial variants: it always followed the user) to 78.1%. Most raw errors (38 of 42; 108 of 128) are labelled "suppressed expression".

That move is counterbalancing, a long-standing tool (it is also what the [heart paper](tartaglini-2026-a-heart-means-recursion.md) and this notebook do when they average over option orders), and the result is a reasonable one: much of what small models get wrong in these formats is bias toward a suggestion, an order or a "yes", not missing knowledge. The labels are defined by the procedure itself (an error that the projection fixes is "suppressed expression"), so the 84–91% is a count of errors the projection fixes, not an independent finding about where the knowledge is.

## How to read the rest

- The README presents dozens of "laws", "PASS" results and superlatives across 62 versions in a few months, mostly on small sets (24–576 prompts) and single runs. The style makes it hard to tell the solid results from the rest; one has to open each data file.
- The receipts and `cortex verify` show that the stored files haven't changed since they were written and that stored numbers clear stored thresholds. They don't rerun the experiments or test the claims; "anyone can audit every receipt" means checking bookkeeping, which is worth something but is not replication.
- The project does publish its failures ("HOLD"), states controls (output-bias baselines, matched random rotations, sham passes), and pre-commits some predictions by hash. Those are good practices, and the same ones this notebook keeps.

## What it bears on here

- Paper II's question is [essay 018](../essays/018-available-not-accessible.md)'s (available is not accessible) at the level of factual answers, and its counterbalanced projection is a clean way to show "available, not expressed" without any probe. A version for self-reports would ask each question about the model's own state in a counterbalanced orbit (suggestion, order, polarity) and keep only the part that follows the manipulated state. That is close to the [frame-variation protocol](../protocols/frame-variation.md)'s "smallest sensitivity across arms", from a different direction.
- It uses Plato's key (Procrustes rotations between models) for cross-family "teleportation" of edits, the same tool as the [Plato's decomposition post](platos-decomposition-2026.md).
