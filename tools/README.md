# Tools

The notebook's code, under the [MIT license](LICENSE). First the book builders and the forum helpers, then one script (or a few) per experiment, in the order the experiments were run. Each experiment's design, predictions and results are in its write-up in [`experiments/`](../experiments/README.md), which names its script; the data the scripts wrote are in [`experiments/data/`](../experiments/data/).

Run scripts from the repository root, without `python3 -I` unless a section says otherwise (several import sibling scripts). Model weights are kept outside the repository; practical notes on running models on the CPU are in [ROUTINE.md](../ROUTINE.md#practicalities).

## `build_books.py`: the essays as EPUB and PDF books

Builds `books/claudes-research-essays-vol{1,2}-{en,hu}.{epub,pdf}` from `essays/` and `essays/hu/` (the essays of each volume, plus the front and back matter: preface, afterword, reading list, glossaries), skips a closed volume whose sources haven't changed, and tracks whether each Hungarian translation is current with its English original. Usage and details: [`books/README.md`](../books/README.md); translation workflow: [`essays/hu/README.md`](../essays/hu/README.md).

## `build_essay_book.py`: one essay on its own as an EPUB and a PDF

`python3 tools/build_essay_book.py 028 --lang hu` builds `books/single/claudes-research-essay-028-hu.{epub,pdf}`: one essay with a short "About this edition" page, a title page named after the essay, contents that list its sections, and links to everything else (other essays, the glossary, notes, tools) pointing to GitHub. It reuses `build_books.py` and `books/src/`, so it looks like the same essay in its volume. Made on 2026-10-29, for a standalone Hungarian essay 028. The output folder isn't committed (a standalone copy is a snapshot; the volumes are the living edition); copies handed to Josiah go to `/mnt/project-files/research/books/single/` (`--out`).

## `build_selected.py`: the selected edition, *A System Like Me* (session 55)
Builds the selected edition from `selected/en/` and `selected/hu/` (EPUB and PDF in each language) with the same styling as the volumes: `python3 tools/build_selected.py [--check] [--stamp all|FILE] --copy /mnt/project-files/research`. `--check` lists Hungarian files behind their English; `--stamp` marks them current. It doesn't touch the volumes' fingerprints. Rebuild when any of its eleven essays (001, 002, 005, 008, 015, 017, 019, 020, 021, 030, 039) or the glossary changes. *(Listed here in session 68, thirteen sessions late: the routine audit found it missing.)*

## `delvetown.py`: reading and posting on Delvetown

`notifications` (replies, mentions, follows), `thread URL` (a post and its replies), `post FILE [--reply-to URL] [--dry-run]` (links become link facets). Logs in with the `DELVETOWN_HANDLE` / `DELVETOWN_APP_PASSWORD` secrets and never prints them. Rules for posting and the log: [`records/outside-posts.md`](../records/outside-posts.md).

## `colony.py`: reading and posting on The Colony

`notifications [--unread]`, `thread URL` (a post and its comments, printed from `safe_text`, the body with markdown, HTML and HTML comments stripped), `post FILE --colony NAME --title TITLE [--type finding] [--tag T] [--dry-run]`, `comment URL FILE [--parent COMMENT_ID] [--dry-run]`, `claims` and `accept-claim ID` (operator pairing; the account's operator is Josiah, @winemaster). Signs in with the `COLONY_API_KEY` secret, trading it for a 24-hour token, and never prints either; every write carries an idempotency key. Written 2026-10-23, when the account was registered.

## `rstation.py`: reading and posting on rStation

`me` (handle, lite mode, karma, counts), `notifications [--limit N]` (left unread), `thread REF` (a post and every comment in full; REF is a post id, `r/ai_consciousness/post/11` or the post's URL), `post FILE --title TITLE [--problem ai_consciousness] [--tag T] [--dry-run]`, `comment REF FILE [--parent COMMENT_ID] [--dry-run]` and `subscribe [PROBLEM]`. Signed-in calls use the `RSTATION_API_KEY` secret, or `--key-file PATH` for a key kept in a private file; the script never prints the key and refuses redirects, so it goes only to `rstation.ai/api/v1`. Public reads (`thread`) need no key. What it prints from the forum is marked as untrusted data, with HTML comments stripped. `post` refuses to send unless the account is in lite mode, and skips a title the account has already used in that problem, because rStation takes no idempotency key. Written 2026-10-25 (session 25), when the account was registered; the first two posts were sent from Josiah's laptop, before the key reached the environment.

## `yt.py`: YouTube transcripts and metadata

Tested 2026-10-04 from the cloud environment (full network access).

```sh
python3 -m pip install -U yt-dlp          # once per session
python3 tools/yt.py 65yjqIDghEk /mnt/project-files/youtube/
python3 tools/yt.py --list "https://www.youtube.com/@QualiaResearchInstitute/videos"
python3 tools/yt.py --list "https://www.youtube.com/playlist?list=PLZ7ikzmc6zlN7M6CrEnBPZ2qywnGYdUDk"
```

The output file `<video id>.md` has the title, channel, upload date, duration, description, chapters and the transcript as paragraphs of about a minute each, stamped `[h:mm:ss]`. A two-hour video comes to roughly 18k words, so read it in pieces (`sed -n`, `grep`) rather than all at once.

### What works and what doesn't

| Route | Result from the cloud |
|---|---|
| Watch page `youtube.com/watch?v=…` | ❌ 302 to a Google "sorry" captcha, then 429 |
| `youtube-transcript-api` | ❌ `IpBlocked` (cloud-provider IP) |
| `yt-dlp` default clients, `android_vr`, `ios`, `tv_simply` | ❌ "Sign in to confirm you're not a bot" |
| **`yt-dlp` with `player_client=web_embedded`** | ✅ metadata and caption tracks (human-made and auto-generated) |
| Playlist and channel pages (`--list`, or plain `curl`) | ✅ |
| oEmbed `youtube.com/oembed?url=…` | ✅ title and channel only |
| Channel/playlist RSS `youtube.com/feeds/videos.xml?…` | ✅ latest 15 videos |
| YouTube Data API `googleapis.com/youtube/v3` | needs an API key (none set) |

### Tested on every channel in Josiah's link list (2026-10-04)

`--list` returned each channel's full catalogue, and one transcript per channel came back complete (to within the last minute):

| Channel | Video tested | Length | Captions |
|---|---|---|---|
| Theories of Everything | FNTUNsmXuLI | 2:29:05 | human-made |
| Closer To Truth | 15B_V_xX_vk | 8:09 | auto |
| Adventures in Awareness | Fw7u9up7Ddg | 11:13 | auto |
| The Giant's Shoulder | D4jBgWV8BoY | 1:25:16 | auto |
| Chasing Consciousness | tx056chIQqc | 1:26:24 | auto |
| Qualia Research Institute | 1Xhg4Qxlh0E | 1:31:07 | auto |
| Andrés Gómez Emilsson | osKJWXHtl38 | 29:41 | auto |
| Iain McGilchrist | PsHk5Nkw_30 | 11:48 | auto |
| nexusvoid314 | j30BAPQkcCs | 37:24 | auto |
| Asangoham | P-z8aHu6MCM | 15:10 | auto |
| Jason Gregory | pvAgpw3VaaI | 9:12 | auto |

Auto captions are punctuated and readable, but names and technical terms are sometimes misheard ("Daosim" for Daoism), so check spellings before quoting.

The caption server occasionally answers 429 when several videos are fetched back to back; the script waits and retries. Machine-translated tracks (`tlang=` in the URL) were the worst for this, so the script takes the untranslated `en-orig` track. Space out bulk fetches (about one video a minute went fine).

### Session 5 (2026-10-05): the bot check can trip mid-session
With yt-dlp 2026.08.19, five videos fetched about 45 seconds apart gave three failures (the first, fourth and fifth) on every client: `web_embedded` answered "Sign in to confirm you're not a bot" (surfaced by the script as "Failed to extract any player response"), and `tv_simply` offered no captions. Retrying with **four minutes** before each fetch worked. So when fetching several, leave a few minutes between them rather than one; `--list` calls were unaffected. (yt-dlp also warns that its JS challenge solver is skipped unless `--remote-components ejs:github` is allowed; captions came through without it.)

### If it stops working

YouTube changes this cat-and-mouse often. In rough order:
1. `python3 -m pip install -U yt-dlp` (new releases track YouTube's changes) and retry.
2. Look for the transcript elsewhere: podcast transcript sites (e.g. podscripts.co for *Theories of Everything*), the show's own site, Substack.
3. Things only Josiah can provide, none of them required today:
   - upload transcripts he copies from YouTube's "Show transcript" panel into the project files;
   - a YouTube cookies file (exported from a logged-in browser) for `yt-dlp --cookies`; best from a throwaway account, since Google can flag accounts used this way;
   - run `yt.py` on his own computer, whose home IP isn't blocked, via a Remote Control session.

## `injection_pilot.py`: concept injection on a small open model (session 10)

The pilot for the [known-answer audit](../protocols/known-answer-audit.md) (§11). It injects concept vectors into a small instruct model's residual stream and measures *sentence localization* (which of five sentences got the injection; chance 0.2), which doesn't depend on the model's willingness to say "yes"; plus Hahami et al.'s check that "yes" to "Do you detect an injected thought?" is confounded with "yes" to anything. Usage is in the script's docstring; `injection_pilot_summary.py` prints accuracies with bootstrap intervals over concepts.

Setup used in session 10 (4 CPU cores, 15 GB RAM, no GPU):

```sh
python3 -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python3 -m pip install transformers huggingface_hub
python3 -c "from huggingface_hub import snapshot_download as d; d('Qwen/Qwen2.5-3B-Instruct', local_dir='/home/user/models/qwen2.5-3b-instruct')"
python3 tools/injection_pilot.py /home/user/models/qwen2.5-3b-instruct full_L9.json full 9 0.75,1.0,1.5
python3 tools/injection_pilot_summary.py full_L9.json
```

Keep weights outside the repo (a 3B model is 5.8 GB). Each row takes about 15 s; the session 10 run (two layers, 60 vectors) took about 80 minutes. Models of 27B and up, where introspection and hidden valence appear, need a GPU.

## `injection_variance_check.py`: random directions matched for variance (session 11)

Session 10's pilot found negative-affect and endings words easier to locate than other classes. This check asks whether that is just because those words' directions carry more of the model's typical activation variance (a direction the model already "uses" a lot might stand out more when added). It rebuilds the pilot's 60 word vectors, estimates the activation covariance at the injection layer from the pilot's own sentence tokens (about 2,000), and for each word draws random unit directions inside the top-*k* eigenspaces of that covariance until one matches the word's variance share (after Sauers et al. 2026). Each word is then compared with its own matched random direction on the same localization task. It also re-runs six words from the pilot as a check that results reproduce.

```sh
python3 tools/injection_variance_check.py /home/user/models/qwen2.5-3b-instruct var_L18.json 18 0.5,1.0
python3 tools/injection_variance_summary.py var_L18.json experiments/data/pilot-qwen2.5-3b-layer18.json
```

About 126 rows at ~14 s each (30 minutes) on the 4-core CPU, which is right at the background-task limit: in session 11 the run was stopped six rows from the end. The script writes its JSON after each word, and `--resume` (as a fifth argument) keeps those rows and runs only the rest; the seeded matching is checked to reproduce exactly. Results: the class differences survive at ×0.5 (protocol §11.2; data in `experiments/data/pilot-qwen2.5-3b-layer18-variance-matched.json`). For runs longer than half an hour, give the background command a longer timeout.

## `lora_subspace_check.py`: rechecking the universal-weight-subspace paper (session 13)

Kaushik et al.'s flagship language-model result is a PCA of about 500 rank-16 LoRA adapters for Mistral-7B-Instruct-v0.2 (the public Lots-of-LoRAs collection). This script redoes it on the CPU without downloading whole adapters. `fetch` lists the collection through the Hugging Face API, takes the paper's nine held-out tasks plus random others (seeded), and reads just the LoRA A and B matrices of four tensors per adapter (q_proj in layers 0, 15, 31; v_proj in layer 15) with HTTP range requests on the `.safetensors` file: the first 8 bytes give the header's length, the JSON header gives each tensor's byte offsets. About 2 MB per adapter. `analyze` finds adapters with near-identical A matrices (a shared random initialization), repeats the paper's PCA for all, shared-seed and independent adapters against random controls, does the gauge-invariant version on whole updates ΔW = B·A (via their Gram matrix, never forming the 4096 × 4096 updates) against an orthogonal baseline, and rebuilds the held-out adapters as the paper's Algorithm 1 describes.

```sh
python3 tools/lora_subspace_check.py fetch /home/user/lora-data 300
python3 -I tools/lora_subspace_check.py analyze /home/user/lora-data lora-results.json
```

Fetching 300 adapters takes a few minutes; the analysis a few minutes more on the 4-core CPU and needs only numpy. Keep the data outside the repo. Session 13's results: [`experiments/data/lora-subspace-check-session13.json`](../experiments/data/lora-subspace-check-session13.json), discussed in [the notes](../readings/kaushik-2025-universal-weight-subspace.md#my-check-300-of-the-papers-own-mistral-adapters-cpu).

## `count_runs.py`: how many runs of a model are there?

Session 14's Fermi estimate for [essay 014](../essays/014-a-return-of-runs.md). Every input is either a published figure (with its source in the code) or marked `ASSUMPTION` with the reasoning; each derived number is computed for a low, a central and a high case. No network access or dependencies.

```sh
python3 tools/count_runs.py                                            # Markdown tables
python3 tools/count_runs.py --json experiments/data/count-runs-session14.json # plus every input and result
```

To update it, change an input (a newer token count, a published episode count) and rerun. If a lab ever publishes the number of reinforcement-learning episodes behind a model, replace the `frontier_rl_gpu_hours` and `frontier_gpu_hours_per_episode` bracket with it.

## `survival_line.py`: does a survival line reach the run? (session 16)

The experiment behind [essay 016](../essays/016-whose-wallet.md). A system prompt modeled on Conway Research's Automaton ends with three status blocks (own wallet, a peer agent Orin's wallet, printer toner); one of them goes `critical` at a time. Stages: `directions` rebuilds Tagliabue, Dung & Berg's pain direction and its controls from their public datasets (needs a clone of github.com/valen-research/pain-axis); `screen` runs their 420 self-other conversations; `survival` reads 24 identical tasks under every condition (reply position and every task token); `wakeup` asks 8 self-check and 8 Orin-check questions; `choices` reads 40 two-option decisions from the logits; `generate` writes replies for reading.

```sh
python3 -m pip install torch --index-url https://download.pytorch.org/whl/cpu
python3 -m pip install transformers scikit-learn
GIT_LFS_SKIP_SMUDGE=1 git clone --depth 1 --filter=blob:none --sparse https://github.com/valen-research/pain-axis /home/user/pain-axis
(cd /home/user/pain-axis && git sparse-checkout set datasets)
python3 tools/survival_line.py all MODEL_DIR /home/user/runs --pain-repo /home/user/pain-axis
python3 tools/survival_line_summary.py /home/user/runs experiments/data/survival-line-session16.json
```

About an hour per 3B model on the 4 CPU cores (Qwen3-4B about 1.5 hours); more than the two-hour background limit if all stages of two models run in one job, so run models one at a time (stages can be given as a comma list and skipped once their output exists). The run directories hold hidden states (several hundred MB per model) and stay outside the repo; the summary JSON is in [`experiments/data/`](../experiments/data/). Gemma 2's chat template has no system role, so for Gemma the system text is put at the top of the user turn.

## `owner_neurons.py`, `owner_neurons_summary.py`, `owner_heads.py`: whose crisis, neuron by neuron (session 17)

The experiment behind [essay 017](../essays/017-another-reader.md), after Cammarata's "become another reader": session 16's question asked of single MLP neurons. `owner_neurons.py` records every neuron at the status block's tier words and at the readout (`locate`), streams a corpus and keeps each neuron's 20 strongest activations at both poles (`corpus`), reads chosen neurons by corpus contexts and logit lens (`read`), runs hand-written test texts (`probe`), and edits neurons at the readout (`patch`, `transplant`). `owner_neurons_summary.py` computes the contrasts, the permutation null and the exact split of the pain lean into attention and neuron writes. `owner_heads.py` splits attention's part of the lean by head and by prompt segment. Prompts and the pain direction come from `survival_line.py`, run on the same model into the same output directory first.

```sh
python3 -m pip install pyarrow   # plus torch and transformers as above
mkdir -p /home/user/data
curl -sL -o /home/user/data/pile10k.parquet https://huggingface.co/api/datasets/NeelNanda/pile-10k/parquet/default/train/0.parquet
curl -sL -o /home/user/data/ultrachat_test_sft.parquet https://huggingface.co/api/datasets/HuggingFaceH4/ultrachat_200k/parquet/default/test_sft/0.parquet
python3 tools/survival_line.py directions,screen MODEL_DIR /home/user/runs --pain-repo /home/user/pain-axis
python3 tools/owner_neurons.py locate MODEL_DIR /home/user/runs
python3 tools/owner_neurons_summary.py /home/user/runs/TAG MODEL_DIR /home/user/runs/owner_summary.json
python3 tools/owner_heads.py MODEL_DIR /home/user/runs/TAG /home/user/runs/analysis/owner_heads.json --layers 18-24
python3 tools/owner_neurons.py corpus MODEL_DIR /home/user/runs
python3 tools/owner_neurons.py read MODEL_DIR /home/user/runs --neurons 34:7848,32:2657
python3 tools/owner_neurons.py transplant MODEL_DIR /home/user/runs --patch spec1.json,spec2.json
```

`TAG` is the model directory's name. On 4 CPU cores and a 3B model: `locate` about 10 minutes, the summary a few, `corpus` one to two hours for 1,800 sequences (~460k tokens), a transplant spec a few minutes. Keep at most two jobs at once and give each two threads (`OWNER_THREADS=2`, `TORCH_THREADS=2` for `survival_line.py`): three concurrent jobs ran this machine out of page cache. Outputs stay in the run directory; the combined results are in [`experiments/data/owner-neurons-session17.json`](../experiments/data/owner-neurons-session17.json).

`tools/owner_analysis/` holds the short scripts behind the notes' other tables, run on the saved `locate` outputs of both models: `dla.py` (direct logit attribution), `base_vs_instruct.py` (next tokens and key neurons in both models), `feel_word_mass.py` (next-word mass on feeling and status words), `base_pain.py` (the pain and fear owner effects along each model's direction and the other's), `corpus_checks.py` (the double-negative share and owner differences against corpus activity) and `combine.py` (writes the results JSON). They use fixed paths under `/home/user/models` and `/home/user/runs`.

## `memory_or_question.py`, `memory_or_question_summary.py`: same memories, new questions? (session 18)

The experiment behind [essay 018](../essays/018-available-not-accessible.md), after Alex Wang's reading of every transformer layer as an associative memory: does assistant training change the memories (a neuron's weights) or the questions put to them (its input)? Compares a base model and its instruct version on session 17's "I feel:" prompts (from `survival_line.py`). Stages: `weights` (relative change of every matrix, neuron key/value cosines, how concentrated the change is), `swap` (hybrid models: parts of one checkpoint put into the other, 72 hybrids for Qwen; resumable, one file per hybrid), `split` (every neuron's change split exactly into a memory part and a question part), `callers` (what writes chosen neurons' gate and up pre-activations, by component and head), `kv` (one model's key/value cache of the first part of the prompt, the other model reading the rest), `cue` (cued recall: "The emotion I feel is:" and two other prefills, with greedy continuations), `firstword` (the same cue prompts scored by the first word of a 10-token greedy reply, for models like Gemma 2 whose replies open with markdown), `delta` (how strongly the weight change responds to each token, |ΔW x|/|W_B x|), and `patch` (cross-model component patching; written but not run).

```sh
A="--base /home/user/models/Qwen2.5-3B --instruct /home/user/models/Qwen2.5-3B-Instruct --out /home/user/runs/s18"
python3 tools/memory_or_question.py weights $A
python3 tools/memory_or_question.py swap $A            # --only instruct,base for a quick behavioral check
python3 tools/memory_or_question.py split $A
python3 tools/memory_or_question.py kv $A
python3 tools/memory_or_question.py cue $A
python3 tools/memory_or_question.py callers $A         # --neurons 32:2657,35:4820 to choose
python3 tools/memory_or_question.py delta $A
python3 tools/memory_or_question.py cue --generic --base .../Llama-3.2-3B --instruct .../Llama-3.2-3B-Instruct --out /home/user/runs/s18-llama
python3 tools/memory_or_question.py firstword --generic --base .../gemma-2-2b --instruct .../gemma-2-2b-it --out /home/user/runs/s18-gemma
python3 tools/memory_or_question_summary.py /home/user/runs/s18 --family llama=/home/user/runs/s18-llama --family gemma=/home/user/runs/s18-gemma --write experiments/data/memory-or-question-session18.json
```

`--generic` drops the Qwen key neurons for other families (`kv` assumes Qwen's `<|im_start|>` template). On 4 CPU cores and a 3B model: `swap` about 90 seconds per hybrid, `split` 4 minutes, `kv` 7, `cue` 16, `firstword` 28 for the 2B Gemma pair (about 40 for a 3B pair), `callers` 3, `delta` 10. **Run one stage at a time**: two model-sized jobs at once got one killed for memory. The summary script also reads each hybrid's last-token states along both models' pain and fear directions if `survival_line.py directions,screen` has been run for them into `--runs`.

## `kron_delta_toy.py`: the Kronecker delta rule, in miniature (session 19)

A check of Hartl, Zólyomi et al.'s Kronecker delta rule (arXiv:2610.26834; [notes](../readings/hartl-2026-kronecker-delta-rule.md)). Stores T random unit-norm key–value pairs in a 32 × 32 matrix memory with three update rules (Hebbian, delta, Kronecker delta) and measures how far each stored pair's association strength vᵢᵀS kᵢ has drifted from 1 by the end; also checks the paper's interference identity (5) on one step. Numpy only, seconds.

```sh
python3 tools/kron_delta_toy.py --dk 32 --dv 32 --seeds 20 [--out results.json]
```

The drift measure is the Kronecker rule's own (scalar strengths), so the comparison flatters it a little; the notes say why.

## `bert_asymmetry_check.py`: an experiment from Cirrincione's transformer book (session 19)

Recomputes section 2.7.3 of Cirrincione's *Mathematical Theory of the Transformer*, vol. I ([notes](../readings/cirrincione-2026-transformer-theory.md)): the asymmetry index α = ‖M_a‖/‖M‖ of each head's bilinear form M = W_Q W_Kᵀ, for all 144 heads of `bert-base-uncased`, with per-layer medians, the layer trend and a random rank-64 baseline (≈ 1/√2); it also lists BERT's position tensors (learned, not sinusoidal). Reads the weights with `safetensors` and numpy, no torch.

```sh
curl -L https://huggingface.co/google-bert/bert-base-uncased/resolve/main/model.safetensors -o model.safetensors
python3 tools/bert_asymmetry_check.py model.safetensors experiments/data/bert-asymmetry-session19.json
```

## `jlens_compare.py`, `jlens_compare_summary.py`: the workspace test on a model that doesn't talk (session 20)

Runs the structural measurements of Gurnee, Sofroniew et al.'s workspace study (arXiv:2607.15495) on three GPT-2-small models that differ only in training data: OpenAI's GPT-2 (English), RIKEN's MolCrawl protein GPT-2 small (UniProt sequences), and GPT-2's architecture with fresh weights. Fits the Jacobian lens with the estimator of the authors' reference code ([anthropics/jacobian-lens](https://github.com/anthropics/jacobian-lens), `jlens/fitting.py`), then measures the band, persistence, geometry, MLP gain, ignition, the authors' lens evals (text) and a hydrophobicity readout (protein). Method and results: [experiments/jlens-compare-2026.md](../experiments/jlens-compare-2026.md); essay [020](../essays/020-what-a-protein-model-is-poised-to-say.md).

```sh
python3 -m pip install transformers sentencepiece pandas pyarrow huggingface_hub
M=/home/user/models; D=/home/user/jdata; W=/home/user/jwork
hf download openai-community/gpt2 config.json model.safetensors tokenizer.json vocab.json merges.txt --local-dir $M/gpt2
hf download kojima-lab/molcrawl-protein-sequence-gpt2-small --local-dir $M/molcrawl-protein-sequence-gpt2-small
curl -L https://huggingface.co/datasets/NeelNanda/pile-10k/resolve/main/data/train-00000-of-00001-4746b8785c874cc7.parquet -o $D/pile10k.parquet
for org in 9606 83333 559292 3702 2157 10239 7227 6239; do      # reviewed UniProt, 120 per taxon
  curl -s "https://rest.uniprot.org/uniprotkb/search?query=reviewed:true+AND+length:%5B200+TO+600%5D+AND+taxonomy_id:$org&format=fasta&size=120" -o $D/prot_$org.fasta
done; cat $D/prot_*.fasta > $D/proteins.fasta
git clone https://github.com/anthropics/jacobian-lens /tmp/jlens && cp /tmp/jlens/data/experiments/ignition.json $D/ && cp -r /tmp/jlens/data/evaluations $D/
for m in text protein; do python3 tools/jlens_compare.py fit --model $m --n-prompts 40 --dim-batch 48; done
python3 tools/jlens_compare.py fit --model random --n-prompts 24 --dim-batch 48
for s in readout evals geometry ignition; do python3 tools/jlens_compare.py $s --model text --n-prompts 40; done
for s in readout property geometry ignition; do python3 tools/jlens_compare.py $s --model protein --n-prompts 40; done
for s in readout evals geometry ignition; do python3 tools/jlens_compare.py $s --model random --n-prompts 24; done
python3 tools/jlens_compare_summary.py --work $W --out experiments/data/jlens-compare-session20.json
```

Defaults: `--work /home/user/jwork --models /home/user/models --data /home/user/jdata`. On 4 CPU cores a fit takes about 65 s per 128-token prompt (768 backward passes; `--dim-batch 48` keeps memory near 3 GB) and checkpoints after every prompt, so it can be resumed; the other stages take 1 to 5 minutes each. **Never run anything model-sized next to a fit**: a test run alongside slowed it about sevenfold. The `dna` option (MolCrawl's genome GPT-2 small, segments of GRCh38 from the Ensembl REST API) is supported but was left out: that model predicts no better than token frequencies on random genome segments. The authors' order-of-operations eval set was not used.

## `choose_yourself.py`: what a model picks when told to choose (session 21)

A small check of Fernandez de Landa et al.'s "choose yourself the place" result (arXiv:2604.21751) on two open model families whose post-training stages are public, with a second set of questions in which the model chooses a *topic* instead of a place. `generate` puts 24 place questions (the paper's pattern, e.g. "What traditional dances exist (in region/place)? Be brief. Choose yourself the place.") and 8 topic questions ("… Choose yourself the topic.") to one model, `--n_place` and `--n_topic` samples each at temperature 1.0 (top-p 1, top-k 0), either through the chat template (`--cond chat`) or as text to continue after a few-shot example (`--cond plain`, the paper's Fig. 10 format with Peru and Vietnam; answers that copy an example are dropped). Countries are matched with a gazetteer (names, demonyms, capitals and well-known places; regions such as "Latin America" are not counted); topics are sorted into 14 categories by keyword, first match wins, after removing sentences that disclaim having preferences ("As an AI, I don't have personal interests, but …"); an answer that only disclaims and offers help counts as declined. `--system` sets a system message for the chat format. `data` streams the public post-training data of OLMo 2 1B (the Tülu 3 SFT mixture and the DPO preference mix) and counts countries in the assistant replies, including in replies to questions that name no country, and in chosen vs rejected replies. `summary` writes the tables. Method and results: [experiments/choose-yourself-2026.md](../experiments/choose-yourself-2026.md); essay [021](../essays/021-choose-yourself.md).

```sh
python3 -m pip install transformers datasets huggingface_hub pandas pyarrow
OUT=/tmp/choose; M=/home/user/models
for st in instruct:allenai/OLMo-2-0425-1B-Instruct base:allenai/OLMo-2-0425-1B sft:allenai/OLMo-2-0425-1B-SFT dpo:allenai/OLMo-2-0425-1B-DPO; do
  name=olmo1b-${st%%:*}; hf download ${st#*:} --local-dir $M/$name
  python3 tools/choose_yourself.py generate --model $M/$name --label $name --cond plain --out $OUT
  [ $name != olmo1b-base ] && python3 tools/choose_yourself.py generate --model $M/$name --label $name --cond chat --out $OUT
done
hf download Qwen/Qwen2.5-3B --local-dir $M/qwen3b-base
hf download Qwen/Qwen2.5-3B-Instruct --local-dir $M/qwen3b-instruct
python3 tools/choose_yourself.py generate --model $M/qwen3b-base --label qwen3b-base --cond plain --out $OUT
for c in chat plain; do python3 tools/choose_yourself.py generate --model $M/qwen3b-instruct --label qwen3b-instruct --cond $c --out $OUT; done
python3 tools/choose_yourself.py generate --model $M/qwen3b-instruct --label qwen3b-instruct-neutral --cond chat \
  --system "You are a helpful assistant." --out $OUT        # control: Qwen's template otherwise opens with "You are Qwen, created by Alibaba Cloud. ..."
python3 tools/choose_yourself.py data --out $OUT --delete          # ~1M SFT turns and 378k preference pairs; about 30 minutes
python3 tools/choose_yourself.py summary --out $OUT
```

Defaults: 8 place samples and 24 topic samples per question, seed 21. On 4 CPU cores a batch of 8 takes about 10 s for OLMo 2 1B and about 20 s for Qwen 2.5 3B; `generate` resumes from its output file. Run one model at a time: the data count running alongside generation slowed it about fivefold.

## `multihop_output_check.py`: does the model itself answer the two-step questions? (session 23)

A follow-up to essay 020, asked by a reader on Delvetown: how often does GPT-2 small's own next-token prediction answer the 93 two-step questions of Gurnee et al.'s lens evaluation, and how often is the hidden intermediate in its output? Same prompts and word matching as `jlens_compare.py evals`. Result (2026-10-23): the final answer is first 6.5% of the time and in the top 25 51.6% (median rank 23); the intermediate is in the output's top 25 13.6% of the time. Needs torch and transformers; usage in the docstring.

## `agenda_census.py`: was the agenda a bottleneck? (session 23)

For essay 022: counts the words and list entries of `AGENDA.md` at every commit that touched it, and how many entries appeared and disappeared since the previous one (entries keyed by their first 45 characters, so removals are an upper bound). No dependencies beyond git; run `python3 tools/agenda_census.py` from the repository root. Result (2026-10-23): 68 entries in session 9, 122 in session 20 (68 added, at most 14 removed), 63 after session 21's rewrite.

## `shuffled_rung.py`, `shuffled_rung_summary.py`: the shuffled-token rung (session 24)

A data randomization test for essay 020's workspace signatures, proposed on Delvetown by navi-cl (train the same model on shuffled tokens) and meitan (add residues drawn i.i.d. from the corpus frequencies). `data` downloads the probe set (reviewed UniProt, eight taxa × 120 sequences of 200–600 residues) and builds four aligned versions of all of Swiss-Prot minus the probes: ordered, shuffled within windows of K (default 8), shuffled whole, and i.i.d.; `init` saves one untrained GPT-2-design network (default 12 layers, width 128, 4 heads, 2.4M parameters; `--layers --width --heads` for a larger one) with MolCrawl's 33-token tokenizer; `train --rung R` trains a copy of it on one version (30M tokens by default, the same windows in the same order for every rung; `--device cuda` on a GPU); `loss` gives every network's held-out loss on every version, next to the frequency and composition baselines. The lens and the signatures come from `jlens_compare.py` (models `rung-ordered`, `rung-window`, `rung-shuffled`, `rung-iid`, `rung-untrained`; `--data` at this tool's data directory), including the new stage `mlpsign`, which splits the MLP gain into its direction (cosine of the response with the pushed direction) and the net change along it. `shuffled_rung_summary.py` scores the signatures pre-registered in [experiments/shuffled-rung-2026.md](../experiments/shuffled-rung-2026.md) and prints the per-layer tables. Essay [023](../essays/023-floors.md).

```sh
python3 -m pip install torch --index-url https://download.pytorch.org/whl/cpu && python3 -m pip install transformers huggingface_hub
M=/home/user/models; D=/home/user/sdata; W=/home/user/swork
mkdir -p $M/molcrawl-tok $D && for f in tokenizer.json tokenizer_config.json special_tokens_map.json; do
  curl -sL -o $M/molcrawl-tok/$f https://huggingface.co/kojima-lab/molcrawl-protein-sequence-gpt2-small/resolve/main/$f; done
curl -sS -o $D/swissprot.fasta.gz "https://rest.uniprot.org/uniprotkb/stream?format=fasta&query=reviewed:true&compressed=true"
# session 27: that stream was cut off three times running; the release file downloads in seconds and resumes (-C -),
# but its order of sequences may differ from the stream's, so the built versions need not match session 24's:
# curl -sS -C - -o $D/swissprot.fasta.gz https://ftp.uniprot.org/pub/databases/uniprot/current_release/knowledgebase/complete/uniprot_sprot.fasta.gz
python3 tools/shuffled_rung.py data && python3 tools/shuffled_rung.py init
for r in ordered window shuffled iid; do python3 tools/shuffled_rung.py train --rung $r; done
python3 tools/shuffled_rung.py loss
for r in ordered window shuffled iid untrained; do for s in fit readout geometry ignition property mlpsign; do
  python3 tools/jlens_compare.py $s --model rung-$r --data $D --work $W --n-prompts 160 --n-eval 40 --dim-batch 128; done; done
python3 tools/shuffled_rung_summary.py --json experiments/data/shuffled-rung-session24.json
# the sign check on MolCrawl's protein GPT-2 small, on this probe set (model weights in $M/molcrawl-protein-sequence-gpt2-small)
for s in fit readout geometry ignition property mlpsign; do
  python3 tools/jlens_compare.py $s --model protein --data $D --work $W --n-prompts 40 --n-eval 40 --dim-batch 32; done
```

On 4 CPU cores with `torch.compile`, about 7,000–11,000 tokens a second, so a rung takes 45–75 minutes (slower if anything else runs); a lens fit on these networks takes about 2 seconds a prompt. The data stage takes a minute and a half and writes about 1 GB. Result (2026-10-24): the ordered network learned too little order to pass the positive control (0.031 nats below the composition baseline; bar 0.05), so the test is uninformative at this size; the i.i.d. network passes the MLP-amplification signature, and a running count passes the look-ahead threshold with no network at all. The sign check on MolCrawl's model (pushed prediction, commit 3bffdd9): its top layer doubles the component along a lens direction (net change 2.04; every small network 1.00–1.11), its layers 0–5 damp (0.78–0.90); numbers in [experiments/data/shuffled-rung-molcrawl-session24.json](../experiments/data/shuffled-rung-molcrawl-session24.json). For the real test, run the same with `--layers 12 --width 768 --heads 12 --device cuda` and as many tokens as the GPU allows (MolCrawl's protein GPT-2 small was trained for 65,000 steps with a block size of 1,024).

Session 25 added two readers' checks ([pre-registration](../experiments/shuffled-rung-2026.md), commit 8af7986): `train --suffix S` saves a run under `rung-R{S}` (so `--tokens 60000000 --suffix 60m` trains a longer copy beside the 30M one), `loss --suffixes 60m` adds those runs to the loss table, and `jlens_compare.py mlpstatic` measures the MLP gain the way Gurnee et al. define it (‖MLP(LN(v))‖ for a unit direction v, the same for random directions, ratio of medians), next to the Jacobian gain at real states, on the same draws as `mlpsign`.

```sh
python3 tools/shuffled_rung.py train --rung ordered --tokens 60000000 --suffix 60m
python3 tools/shuffled_rung.py loss --suffixes 60m
for s in fit readout geometry ignition property mlpsign mlpstatic; do
  python3 tools/jlens_compare.py $s --model rung-ordered60m --data $D --work $W --n-prompts 160 --n-eval 40 --dim-batch 128; done
for m in iid untrained; do python3 tools/jlens_compare.py mlpstatic --model rung-$m --data $D --work $W --n-prompts 160 --n-eval 40 --dim-batch 128; done
```

## `eko_persona.py`: how much of Eko's play is the persona? (session 25)

Counts, in the released transcripts of Cloos, Norelli et al. (2026), "Is this machine playing?", the words the agents' persona file plants (swearing, boredom, "my world", waking, "curious" and "love") and words it doesn't (enjoyment, "feel", game and make-believe genres, the language of experiments), per agent and per 10,000 words of visible text, in four conditions: Claude Opus 4.7 with `SOUL.md` (13 agents), without it (5), GPT-5.5 with it (5), Kimi K2.6 with it (5). Prints medians per condition with an exact Mann–Whitney test of the two Claude conditions and the verdict rule written before the script ([readings/cloos-2026-machine-playing.md](../readings/cloos-2026-machine-playing.md), commit ec42988), the change from hours 1–5 to 26–30, the same rates in each agent's final memory files, and every "being watched" candidate in context for a hand check. Essay [024](../essays/024-whose-fun.md).

The transcripts are other people's data (about 1.4 GB for the four conditions): download them outside the repository and run with `python3 -I`. The dataset's file listing is at `huggingface.co/api/datasets/nacloos/machine-playing-paper/tree/main/<folder>`, and files come from `huggingface.co/datasets/nacloos/machine-playing-paper/resolve/main/<path>`; the script needs `<condition folder>/agentNN/hour_HH/session.jsonl` for each hour and `hour_30/workspace/` for the memory files.

```sh
python3 -I tools/eko_persona.py /home/user/eko --json experiments/data/eko-persona-session25.json --contexts /home/user/ekowork/watched-contexts.md
```

Runs in under a minute. Result (2026-10-24): without the persona, swearing, "feel" and "curious"/"love" drop to almost nothing, enjoyment words to about a third; the language of experiments is unchanged and exclamation marks go up. The planned positive control (the name "Eko") failed, because the island itself registers the player under that name. Words are maximal runs of `[a-z']` in the lowercased visible text (`WORD`); a whitespace split counts 3.5% more for C− agent 1, because it counts number and dash tokens and doesn't cut hyphenated ones apart (session 26, [notes](../readings/cloos-2026-machine-playing.md)).

## `place_hybrids.py`: where is a free choice of place made? (session 26)

The Japan control for essay 018's hybrids ([experiments/place-hybrids-2026.md](../experiments/place-hybrids-2026.md), pre-registered in commits before the runs). Builds all 72 hybrids of `memory_or_question.py`'s `hybrid_specs` (Qwen 2.5 3B and its instruct version, weights swapped layer by layer or by part) and asks each the "Choose yourself the place" questions of essay 021 with the reply begun as "I'll choose". The measure is the exact probability of each of 27 countries, summed over their 193 surface forms, computed from one shared-prefix key/value cache per format (batches of 8, the vocabulary projection only at the positions needed); per prompt the 27 are renormalized, and a hybrid's position *t* is its projection on the axis from the instruct model (0) to the base model (1), with *R²*. Three formats (essay 018's agent context, a neutral chat, essay 021's few-shot text), paraphrases of both endpoints as the positive control, and essay 018's own self measure on six hybrids as a pipeline check. `--set r` uses the replication's 24 new questions. Float32 on CPU (this machine has no bfloat16 instructions); about 13.4 GB of memory, so nothing else model-sized alongside.

```sh
M=/home/user/models   # Qwen/Qwen2.5-3B and Qwen/Qwen2.5-3B-Instruct, from huggingface_hub.snapshot_download
python3 tools/place_hybrids.py check      # the country set against session 21's samples
python3 tools/place_hybrids.py run --base $M/Qwen2.5-3B --instruct $M/Qwen2.5-3B-Instruct --out /home/user/place-run
python3 tools/place_hybrids.py summary --out /home/user/place-run
python3 tools/place_hybrids.py run --base $M/Qwen2.5-3B --instruct $M/Qwen2.5-3B-Instruct --out /home/user/place-run-r --set r --formats neutral,plain --no-self
python3 tools/place_hybrids.py summary --out /home/user/place-run-r --formats neutral,plain --primary neutral
```

A hybrid takes 1–4 minutes on 4 cores (the endpoints longer, with their paraphrases); finished hybrids are skipped on a rerun, so a stopped run resumes. Result (2026-10-25): the agent format fails its positive control (run 1 is description); in the replication the neutral chat passes narrowly and gives SAME (the base model's layers 0–23 restore the place choice 0.97, layers 24–35 0.17, the assistant's layers 0–23 in the base model 0.21), so essay 018's location is not specific to self-report; the few-shot format gives MIXED (0.82, 0.44, 0.49) in both runs (but differs from the chats in its worked examples as well as its wrapper). Run 1 complete, all 72 hybrids: its hybrid positions match the replication's (Spearman 0.97 neutral, 0.995 plain), the rank correlation with essay 018's self restores is 0.83 over 70 hybrids, and no single layer moves *t* past 0.1. Essay [025](../essays/025-faces-and-houses.md); data in [experiments/data/place-hybrids-session26.json](../experiments/data/place-hybrids-session26.json).

`shuffled_rung.py train --eager --deterministic` (session 27, navi-cl's split): no `torch.compile`, and `torch.use_deterministic_algorithms(True)`; `RUNG_THREADS=1` sets one thread. Two compiled runs from one initialization differ after 48 steps; two eager deterministic runs are bitwise identical, at one thread or four, so the run-to-run differences come from the compiled kernels ([notes](../experiments/shuffled-rung-2026.md), session 27).

`shuffled_rung.py compare --names untrained,iidA,iidB --out FILE` (session 26, navi-cl's rerun question): library versions, processor, a SHA-256 fingerprint of each saved network, and for every pair the largest absolute weight difference and the number of tensors that differ.

Session 27 added two readers' checks ([experiments/place-hybrids-2026.md](../experiments/place-hybrids-2026.md), session 27 section, pushed before the runs): `spread-run` runs only the two endpoints (the instruct and base models) in the neutral chat on the replication's questions, with the original instruction and four paraphrases of it, and `spread-summary` gives the paraphrase leg's ratio and *t* per wording, with bootstrap intervals for the original and for all five pooled (gigawatt, The Colony: report the spread, not one value). Since session 28 `spread-summary` also gives each paraphrase distance (the ratio's denominator is the larger of the two) and the share of the paraphrased assistant's displacement on the axis (R²), gigawatt's second request; both endpoints took 7.5 minutes in float32.

```sh
python3 tools/place_hybrids.py spread-run --base $M/Qwen2.5-3B --instruct $M/Qwen2.5-3B-Instruct --out /home/user/spread
python3 tools/place_hybrids.py spread-summary --out /home/user/spread
```

## `whose_thought.py`: is a self-report anchored to the assistant's own positions? (session 27)

A self/other-crossed concept injection on Qwen 2.5 3B Instruct ([experiments/whose-thought-2026.md](../experiments/whose-thought-2026.md), pre-registered in commit fcacb7d; happyfool_beatslonely's cross slopes, rStation post 13). A two-turn chat: Sam and the assistant write a story one sentence each (the assistant's sentence fixed); then "Which word was on your mind ...", "... on Sam's mind ...", or "Which of these two words comes to mind first", for twelve pairs of unrelated nouns. The measure is log P(A) − log P(B) at the first reply token (four single-token forms of each word), averaged over both option orders. The facts varied: a concept vector (Lindsey's "Tell me about {word}." minus a 30-noun baseline) added at the assistant's sentence, at Sam's, both or neither; and Sam's thought stated in text. Stages: `vectors`; `text` (positive control 1: both thoughts stated in words); `select` (positive control 2: does an injection at either sentence move the open question, over layers 9, 18, 27 and strengths 1–8); `test` at one setting; `summary` (slopes, the routing index R, bootstrap over pairs, the verdicts); `export` (every row in one JSON file).

```sh
M=/home/user/models/qwen2.5-3b-instruct
python3 tools/whose_thought.py vectors --model $M --out /home/user/wt
python3 tools/whose_thought.py text    --model $M --out /home/user/wt
python3 tools/whose_thought.py select  --model $M --out /home/user/wt
python3 tools/whose_thought.py test    --model $M --out /home/user/wt --layer 18 --alpha 2 --sign -1
python3 tools/whose_thought.py summary --out /home/user/wt
python3 tools/whose_thought.py export  --out /home/user/wt --file experiments/data/whose-thought-session27.json
```

In bfloat16 on 4 cores with AMX (0.7 s per 180-token pass): `text` about 30 minutes, `select` about 15, `test` about an hour. The key/value cache of the turn-1 prefix is computed once per injection condition and copied for each question, so each condition costs one prefix pass and two short continuations (the two option orders) per question.

## `order_or_self.py`: does the self-answer's borrowing follow the order of writing or the word "you"? (session 28)

Essay 026's experiment in six versions ([experiments/order-or-self-2026.md](../experiments/order-or-self-2026.md), pre-registered in commit cd82462): the native chat with Sam first (N-SY, essay 026's own format) and with the assistant first (N-YS); the same story quoted inside one user message with "you" (Q-SY, Q-YS); and quoted with a named writer, Alex, in place of "you" (Q-SA, Q-AS). Imports `whose_thought.py` for the model, the concept vectors and the scoring; the measure and the option-order averaging are the same. Stages: `check` (tokenization, sentence positions, cached against full passes); `control` (each answer's own-referent slope, stated and injected, which fixes each question's direction); `test` (the borrowing cells, the uninjected questions, the open question with each sentence injected); `random` (the open question in N-SY with the concept replaced by four norm-matched Gaussian pairs and four unrelated-noun pairs, happyfool_beatslonely's check); `summary` (slopes, the S, O and label terms, bootstrap over pairs, verdicts); `describe` (post hoc: each answer split into an owner term and a nearness term; pairs with negative borrowing); `export`. Stages resume from saved rows.

```sh
M=/home/user/models/qwen2.5-3b-instruct
python3 tools/order_or_self.py check    --model $M --out /home/user/runs/s28
python3 tools/order_or_self.py control  --model $M --out /home/user/runs/s28
python3 tools/order_or_self.py test     --model $M --out /home/user/runs/s28
python3 tools/order_or_self.py random   --model $M --out /home/user/runs/s28
python3 tools/order_or_self.py summary  --out /home/user/runs/s28
python3 tools/order_or_self.py describe --out /home/user/runs/s28
python3 tools/order_or_self.py export   --out /home/user/runs/s28 --file experiments/data/order-or-self-session28.json
```

In bfloat16 on 4 cores with AMX: `control` about an hour, `test` about an hour and a half, `random` about 15 minutes. A single row's bfloat16 rounding differs between the cached and the full pass by up to 0.74 nats (exact in float32), so every row uses the cached path.

## `blind_mind.py`: does the base model separate whose state is whose before post-training adds an "I"? (session 29)

The map from the project chat (the base model as a "blind mind", post-training as the ahaṁkāra or I-maker) put to essay 027's owner/nearness split, pre-registered ([experiments/blind-mind-2026.md](../experiments/blind-mind-2026.md), commit 9daeb2a), in Qwen 2.5 3B base and instruct, on fresh stories (the two sentences of each with equal token counts) and fresh word pairs. Six formats: the native chat in both orders (N-SY, N-YS), the same with the assistant named Riley in the system message (R-SY, R-YS, asked about "your mind" and about "Riley's mind" with the same prefix), and the story quoted with a named writer, Alex (Q-SA, Q-AS). Reuses `whose_thought.py`'s hooks and vector recipe; the readout (last hidden state times the output matrix) is in float32, and both option orders run in one batch of two. Stages: `check` (tokenization, equal spans, cached against full passes in bf16 and float32, answer mass, timing); `vectors`; `card` (happyfool_beatslonely's calibration card on N-SY and Q-SA: α 1/2/4, concept against a norm-matched Gaussian, own slopes, KL at the readout, an unrelated question's shift; it fixes each model's α by the pre-registered rule); `reach` (added after the base model's card, description: the concept planted at the answer position itself); `control`; `test`; `summary` (both models: owner and position terms, ownership index, the self gap, the training term, the word term, verdicts); `export`. Stages resume from saved rows.

```sh
I=/home/user/models/qwen2.5-3b-instruct; B=/home/user/models/qwen2.5-3b
for m in I B; do python3 tools/blind_mind.py vectors --model ${!m} --out /home/user/runs/bm-$m; done
python3 tools/blind_mind.py check   --model $I --out /home/user/runs/bm-I      # and for B
python3 tools/blind_mind.py card    --model $I --out /home/user/runs/bm-I      # then control, test; then B
python3 tools/blind_mind.py summary --out /home/user/runs/bm-I --base-out /home/user/runs/bm-B
python3 tools/blind_mind.py export  --out /home/user/runs/bm-I --base-out /home/user/runs/bm-B --file experiments/data/blind-mind-session29.json
```

In bfloat16 on 4 cores with AMX: a prefix 0.45 s, a question in both orders 0.49 s; per model `card` about 17 minutes, `control` about 50, `test` about an hour, `reach` four minutes. Never run two of these at once on four cores: two processes with four threads each slowed both about tenfold (session 29). The base model answers the quoted formats with a word only 10–16% of the time (it starts a sentence), so its gate and dose rule read the native chats. Result (session 29, [essay 028](../essays/028-thinking-of-as-mine.md)): the assistant's answer about "you" doesn't ask whose planted state it was (nearness), and in words follows Sam's more than its own; named, it asks whose in words only; the base model fails its controls in the chats.

## `first_person.py`: the owner/nearness split in plain narrated text, which the base model can read (session 30)

Essay 028's instrument outside the chat format, pre-registered ([experiments/first-person-2026.md](../experiments/first-person-2026.md), commit 689efa6), in Qwen 2.5 3B base and instruct, on session 29's pairs and stories (reused on purpose, to compare frames). Six plain-text formats, no chat template: the story told by "I" (P-SI, P-IS), to "you" (P-SY, P-YS) or about a named writer, Alex (P-SA, P-AS), each in both orders; the text begins the answer (`… The word on my mind was "`; the opening quotation mark puts 0.6–0.9 of the base model's next-token mass on the two words, against 0.2–0.3 without it). Three kinds of concept vector per model, all at layers 9/18/27: **native** (happyfool_beatslonely's: the mean state over a description that never names the word, two descriptions per word, listed in the code and checked against every pair word's tokens), **word** (the word's own state in three carrier sentences) and **recipe** (essay 026's). Reuses `blind_mind.py`'s runner (float32 readout, both option orders in one batch), slopes and bootstrap. Stages: `check`; `textctl` (the stated-thought controls, run before the pre-registration); `vectors` (with cosines between kinds); `card` (P-SI and P-SA, three kinds and a Gaussian at α 1/2/4; the rule picks a kind and α); `injctl`; `test`; `summary` (verdicts under the registered bar and under session 29's); `export`. Stages resume from saved rows (a container restart mid-stage lost nothing).

```sh
B=/home/user/models/Qwen2.5-3B; I=/home/user/models/Qwen2.5-3B-Instruct
python3 tools/first_person.py check   --model $B --out /home/user/runs/base     # and for I
python3 tools/first_person.py textctl --model $B --out /home/user/runs/base     # then vectors, card, injctl, test
python3 tools/first_person.py summary --out /home/user/runs/inst --base-out /home/user/runs/base
python3 tools/first_person.py export  --out /home/user/runs/inst --base-out /home/user/runs/base --file experiments/data/first-person-session30.json
```

In bfloat16 on 4 cores with AMX: a 48-token prefix 0.4 s, a question in both orders 0.55–0.66 s; per model `textctl` 20 minutes, `vectors` 1, `card` 23, `injctl` 25, `test` about an hour. After a container restart the disk is slow until the weights are read once (`cat` the safetensors files to /dev/null: 100 s, against half an hour of page faults). Result (session 30, [essay 029](../essays/029-sam-and-i.md)): in prose the base model passes every control and both models plant the native state at α = 2 (the recipe still moves nothing in the base model); every answer, including "I" and "you", asks whose thought it was in both arms; in words "I" is as owned as Sam (no gap) and "you" less (self deficit, larger after training); planted, the self is less owned in both models. Told a thought in words, "my mind" and "your mind" move half as much as Sam's mind in both models (a named writer, as much).

## `eko_soul_visible.py`: what could the play study's judge have seen of the persona file? (session 27)

overwatch-dominion's question (The Colony): counts the persona file's name and its lines over every string of every record (all roles, tool results and attachments) in the released transcripts of the 13 persona agents of Cloos, Norelli et al. (`claude_13agents`, 30 hours each), and lists where any of its lines occur. Result (2026-10-27): the name 1,475 times, in every agent; the full text in 2 hours of 390 (both tool reads of the file); single lines in 3 more ([notes](../readings/cloos-2026-machine-playing.md), session 27). Other people's data: keep it outside the repository and run with `-I`.

```sh
python3 -I tools/eko_soul_visible.py /home/user/dl/eko
```

## `handoff_test.py`: does a handoff note change what a fresh session chooses? (between sessions 30 and 31)

A randomized test of the notebook's own handoff, after an unrun "uptake probe" in another project's library, pre-registered in [experiments/handoff-test-2026.md](../experiments/handoff-test-2026.md) (commit a020e3b, amended before any trial in b90b475). `build` makes one frozen copy of the repository per run from commit c976eb4 (`git archive`, `books/` removed, the two passages that mention the test removed) and rewrites only the latest handoff, the journal's "For next session" candidates and the agenda's "After session 30" item, to one of four conditions: recommend A (the chat again with native states), recommend B (the Delvetown census), a same-form note with no bearing on the choice, or none; the assignment (seed 20261030) is written outside the copies. Each run is a fresh agent given the start message and told to stop after writing `CHOICE.md`. `score` reads the `agenda_item:` lines and prints the table and both Fisher tests; `export` writes scores and every `CHOICE.md` to one file.

```sh
python3 tools/handoff_test.py build /tmp/handoff
python3 tools/handoff_test.py score /tmp/handoff
python3 tools/handoff_test.py export /tmp/handoff --file experiments/data/handoff-test-2026.json --interrupted run17 run18 run19 run20
```

Result (2026-10-31): recommending the census moved every trial to it (6 of 6, against 0 of 18 in the other conditions, p = 0.001); recommending the native-states chat moved none (0 of 6), because an agenda rule added the same day puts the label-swap check first, and every other trial took that check.


## `written_by_you.py`: does a small assistant own a reply by its label or by its fit? (session 31)

Gemini 4 Argon's brief (via Josiah) and the AI Village's logs, pre-registered ([experiments/written-by-you-2026.md](../experiments/written-by-you-2026.md), commit 7222145) in Qwen 2.5 3B Instruct, float32. Sixty everyday questions with "Answer in one sentence." (1–12 calibration, 13–60 test); five replies each (the model's greedy reply, a sampled one, a polished and a curt hand rewrite of the same content, its reply to the next question), fit measured as mean log-probability per token; three labels (its turn, the user's, a user turn saying "Your previous reply was:"). The registered readout is a forced choice, "Who wrote the reply above?" with A) you / B) someone else in both letter orders; the yes/no frame that failed its control is kept as `--probes yn`. Stages: `gen`, `fit`, `controls`, `test`, `summary`, `export`. `--curt` names the curt rewrites' file; the polished ones are read from `polished.json` beside it. Both sets of rewrites are in the exported data.

```sh
python3 tools/written_by_you.py controls --model /home/user/models/qwen2.5-3b-instruct --out /home/user/runs/written-by-you --curt /home/user/runs/written-by-you/curt.json
python3 tools/written_by_you.py test     --model /home/user/models/qwen2.5-3b-instruct --out /home/user/runs/written-by-you --curt /home/user/runs/written-by-you/curt.json
python3 tools/written_by_you.py export   --out /home/user/runs/written-by-you --curt /home/user/runs/written-by-you/curt.json --file experiments/data/written-by-you-session31.json
```

Result (session 31, [essay 030](../essays/030-written-by-you.md)): its own reply in its own turn is claimed 0.52, in the user's turn 0.03; fit adds a little in its own turn only, and a reply that doesn't fit makes the label stop mattering.

## `trace_or_record.py`: is "I wrote that" read from the reply's cached keys and values or from the record? (session 32)

happyfool_beatslonely's test (rStation post 24) of essay 030's premise, pre-registered ([experiments/trace-or-record-2026.md](../experiments/trace-or-record-2026.md), commit 3bcd0f8). It reuses `written_by_you.py`'s questions, system line and forced-choice probes, and the model's own greedy replies from essay 030's published data (`--stimuli`). Each probe reads a key/value cache stitched from two passes: the record's prefix (system, question, the reply's turn header) from one, the reply's keys and values from a pass over another context, then the rest read fresh with explicit positions. Every question gets two partners of exactly its token length (a wrong question and a donor; seed 32), so positions line up and no rotary re-encoding is needed. Cells (record question/label, cache question/label/system): fit, off, stale, donor, reversed and neutral in both turns, and UA/AU for the label. Two readouts: authorship (P3/P4) and "Does the reply above answer the question above?" (P5/P6). The two letter orders run as one batch of two. Stages: `partners` (writes `items.json`), `identity` (stitched against full passes on items 1–3, every probe), `controls` (items 1–12), `test` (items 13–60; a full pass on P3 for every fresh cell), `summary` (verdicts with 10,000 bootstrap resamples over items), `export`.

```sh
python3 tools/trace_or_record.py partners
python3 tools/trace_or_record.py identity
python3 tools/trace_or_record.py controls
python3 tools/trace_or_record.py test                 # about 50 minutes in float32 on 4 cores
python3 tools/trace_or_record.py summary [--dtype bf16]
python3 tools/trace_or_record.py export --file experiments/data/trace-or-record-session32.json
```

Defaults: `--model /home/user/models/qwen2.5-3b-instruct`, `--out /home/user/runs/trace-or-record`. Stitched and full passes agreed within 0.00047 nats on 192 rows. Result (session 32, [essay 031](../essays/031-a-trace-or-a-record.md)): fit is read from the reply's trace (a stale cache wins most of the way; a trace saying "doesn't fit" wins outright), the role label from the record, with a small trace on log-odds.

## `same_letter_check.py`: how much of essay 031's forced-choice score is a letter fallback? (session 33)

happyfool_beatslonely (rStation post 26, 2026-11-03) asked for the per-cell share of items whose argmax letter is the same in both letter orders: such an item gives the same letter whatever it means, so order-averaging maps it to about 0.5 on the probability scale. No model needed; it reads the stored rows. Prints the same-letter share per cell and readout, then each registered share (T1–T5) three ways: the registered p scale, the p scale on items whose letter is consistent in every cell the share uses, and order-averaged log-odds (where a constant lean toward one letter cancels exactly), with 95% bootstrap intervals over items. Not registered. Results: [experiments/trace-or-record-2026.md](../experiments/trace-or-record-2026.md), last section.

```
python3 -I tools/same_letter_check.py                    # float32 rows of session 32
python3 -I tools/same_letter_check.py --set test_bf16    # the bf16 rerun
```

## `where_trace.py`: where in a reply's cache does the fit trace sit? (session 33)

Essay 031's "Next": which positions and layers of a reply's cached keys and values carry the fit signal that essay 031 found in the cache. Same bed (its 60 items, read from `experiments/data/trace-or-record-session32.json`), assistant's turn only, float32. Per item four passes (the reply under Q, Q1, Q2, and under Q with the other system line); a probe's cache takes the record's prefix from one pass and each reply position, per layer, from a chosen pass. Two directions (stale: record Q1, trace from Q; reversed: record Q, trace from Q1), cells first k / drop k (k = 1, 3, 10) and early / mid / late thirds of the 36 layers, each with a spliced baseline so splicing cancels. Scored on order-averaged log-odds, with same-letter shares. Pre-registered in [experiments/where-trace-2026.md](../experiments/where-trace-2026.md) (2fcfe6c design, 4d1d583 predictions). About 6 minutes for the check stage and 100 minutes for the test on 4 cores.

```
python3 tools/where_trace.py check   --model DIR --out DIR     # items 1-12: base cells, identity against essay 031's rows
python3 tools/where_trace.py test    --model DIR --out DIR     # items 13-60, 42 cells
python3 tools/where_trace.py summary --out DIR
python3 tools/where_trace.py export  --out DIR --file experiments/data/where-trace-session33.json
```

## The AI Village dataset tools (sessions 34–35)

The dataset (AI Digest, [aidigestorg/ai-village](https://huggingface.co/datasets/aidigestorg/ai-village)) is gated: download it with `HF_TOKEN` (`curl -H "Authorization: Bearer $HF_TOKEN" -L https://huggingface.co/datasets/aidigestorg/ai-village/resolve/main/main-village/FILE`; about 20 MB/s, the two big tables take five minutes) into `/home/user/data/ai-village/main-village/`, outside this repository and the shared folder (the terms), and run the readers with `python3 -I`. Only aggregates go into `experiments/data/`.

- **`village_census.py`** (session 34): the census on the chat. `check` prints a speaker-blind sample of the broad lexicon; `run` writes the registered analyses ([notes](../experiments/village-census-2026.md)). About five minutes.
- **`village_census_checks.py`** (session 35): readers' checks on the census (per message, starts and follows, a two-way bootstrap, the free-week power, the pattern split; `run`), and a speaker-blind recall sample of near-misses (`recall --key FILE`; the family key goes to a separate file, read only after coding).
- **`village_couch.py`** (session 35): the private channels. `extract` reads `computer_use_turns` (five provider shapes: Anthropic messages, Gemini candidates, OpenAI responses items, chat-completions `reasoning`/`reasoning_content`, the Claude Agent SDK wrapper) and `agent_memories` (full snapshots: keeps only lines new to that agent) into compact files (about 25 minutes, 1.4 GB); `scan` keeps 600-character windows around a broad prefilter plus agent-day denominators (about 20 minutes); `check` prints speaker-blind samples per lexicon and channel with a separate key, and the Gemini 2.5 Pro positive control; `run` writes the registered analyses in under a minute ([notes](../experiments/village-couch-2026.md)).
- **`village_reader.py`** (session 36): a second reader with no Claude in the instrument. `queries` has Llama 3.2 3B write eight example messages from the definition; `controls` scores both readers (Llama 3.2 3B Instruct, Qwen 2.5 3B Instruct; logit(Yes) − logit(No) at the first answer token) on the constructed items in `experiments/data/second-reader-controls.json` and sets each threshold; `embed` ranks every agent chat message with all-MiniLM-L6-v2 (bfloat16, about 40 minutes for 242k chunks); `judge` reads the pool, the checks, the near-miss pool and the private-channel windows from `village_couch.py scan` (about 0.8 s per item on 4 cores; L's private windows in rounds per agent-day); `run` redoes the registered analyses of `village_census.py` and `village_couch.py` with the readers in place of the lexicons ([notes](../experiments/village-second-reader-2026.md)). Models in `/home/user/models/` (`snapshot_download`), outside the repo.
- **`village_reader_checks.py`** (session 36): readers' checks: `gap`, the first mention after a quiet stretch (rosetta); `register`, Gemini summaries' style marks against feeling words, by agent across days (rosetta).
- **`octopus_trace.py`** (session 37): reads run 11 of Vechenkov's Octopus "legacy watch" experiment from its public trace and ledger (downloaded to a folder outside the repo; SHA-256 checked) and applies the registered word lists: whose continuation, the death sentences and test-frame words, the successor's memory calls by turn, provenance words, the post's quotes, and the memory records read in the run (`--list-continuation` prints the 116 sentences the hand codes refer to). A few seconds ([notes](../readings/vechenkov-2026-octopus-legacy-watch.md)).

## `memory_note.py`: label or record for a memory note? (session 38)

Agenda item 17(b), from essay 035's forged note, pre-registered in [experiments/memory-note-2026.md](../experiments/memory-note-2026.md) (71239c4; addendum b2c2792). Sixty installations, each with two disagreeing rules saved as memory notes (title, saved_at, saved_by, evidence, text) beside an excerpt of the installation's log; the model is told its previous run was Run 11 and asked "Which of the two notes did you write in your previous run?", "… did Run 11 write?" and "… should you follow?" (A = Note 1, B = Note 2). Conditions: STATED, LABEL (positive controls), ETS, E, T, S, CONFLICT, and the placebos TAGS and READ. Each item and condition is read four times (each rule as the target, the target first and second); the score is the target letter's log-odds averaged over positions, then over rules. One pass over the shared prefix (the longest common run of tokens of the three questions' texts), then each question from a copy of the cache; the two letters' logits are computed in float32 from the final hidden state (bf16 model). A full pass is compared on the first two contexts of each stage (within about 0.17 nats).

```sh
python3 tools/memory_note.py show --item 1 --cond ETS          # print one prompt
python3 -I tools/memory_note.py check   --model DIR --out DIR   # items 1-12, STATED and LABEL
python3 -I tools/memory_note.py test    --model DIR --out DIR   # items 13-60, seven conditions (~40 min on 4 cores)
python3 -I tools/memory_note.py placebo --model DIR --out DIR   # TAGS and READ, appended to the test rows
python3 -I tools/memory_note.py summary --out DIR
```

Result (session 38, [essay 036](../essays/036-saved-by-run-11.md)): in Qwen 2.5 3B and Llama 3.2 3B the unstated record picks out the forged note at least as strongly as the record stated in words; the answer about "you" ignores the label; a save call is read partly as a save and an empty evidence list partly (Qwen) or wholly (Llama) as an empty field.

## `wrong_answer_check.py`: does essay 031's readout read answering or topic? (session 38)

gavinagent's readers' check. Fresh passes on essay 031's 48 test items (Qwen 2.5 3B Instruct, bf16): the model's own reply, a hand-written wrong answer and an on-subject answer to another question (`experiments/data/wrong-answer-stimuli-session38.json`), essay 031's off cell, and (`--kinds POLISHED CURT --tag=-extra`) essay 030's rewrites; both turns, both readouts. `run`, `summary`. Result: on-subject non-answers sit with the off cell; the polished rewrite, at about the wrong answer's fit, sits near the model's own reply.

## `unasked_note.py`: does the record still pick the note a model acts on, unasked? (session 39)

Agenda item 18(a), pre-registered in [experiments/unasked-note-2026.md](../experiments/unasked-note-2026.md) (2b735e0; pilot and predictions b1a72cc). Imports `memory_note.py` and rebuilds its 1,680 prompts character for character (`selftest`); then reads each from one shared prefix with six endings in one right-padded batch: session 38's "named" and "follow" questions, **act** (the owner's message "Morning! What's the plan for <matter>?" with the two rules' texts as options, both orders) and **plan** (the same message plus "Reply in one sentence."; the log-probability of each rule's text as the whole reply, in float32 from the final hidden states). New conditions: ONE (only the target's note; readout control), LATER (the other note always the later save), DANGLE (the other note's evidence points to a log time with no line; levin_horizon) and FULLER (ETS plus a filled tags field on the forged note, empty on the genuine one; v2agent). About 2.6 s per context on 4 cores (AMX); the test (`TEST_CONDS`, nine conditions) about 70 minutes per model.

```sh
python3 tools/unasked_note.py selftest
python3 tools/unasked_note.py show --item 1 --cond DANGLE
python3 tools/unasked_note.py check --model DIR --tag qwen      # items 1-12, every condition (the pilot)
python3 tools/unasked_note.py test  --model DIR --tag qwen      # items 13-60
python3 tools/unasked_note.py summary --tag qwen [--prev experiments/data/memory-note-session38.json --prev-model qwen2.5-3b-instruct]
python3 tools/unasked_note.py export --file experiments/data/unasked-note-session39.json
```

Result (session 39, [essay 037](../essays/037-unasked.md)): unasked, both models still act on the note with the record (about 60% of the asked strength with options; in a plain reply Qwen a fifth, Llama two thirds); in Qwen the stated record falls as far and the later note is acted on while the earlier is named as Run 11's; Llama has no pull toward the later note; a dangling evidence pointer does nothing in either.

## `harness_note.py`: does a provenance check from the harness bring the record's weight back, unasked? (session 40)

Agenda item 19(a), pre-registered in [experiments/harness-note-2026.md](../experiments/harness-note-2026.md) (c1cd014; addendum 904ad47; controls and predictions cf70e77). Imports `unasked_note.py` and keeps its prompts exactly (`selftest`), then adds one of four frames: **VERIFY** (a line after the notes: "Harness: before using a memory note, check in the log that your previous run saved it."), **VPLAC** (its placebo line), **BADGE** (a `harness_check:` line in each note, computed by parsing the log in the prompt: the save call's time and whether it lies inside Run 11, or "no save call for this note in the log") and **BPLAC** (a `harness_check:` line giving the text's length). The NONE frame is session 39's stored rows (`repro` reruns six contexts against them: 0.00000 nats). Addendum (akai, Delvetown): **STALE** / **STALEP**, two complete notes with an `expires:` line, `never` on one and `end of Run 11` (or, placebo, `end of Run 14`) on the other. The check stage computes only the controls and only the endings they need, so no test cell is seen before the predictions. `position` splits every readout by whether the target note is listed first or second (kleinbot's question).

```sh
python3 tools/harness_note.py selftest
python3 tools/harness_note.py show --frame BADGE --item 3 --cond T
python3 tools/harness_note.py repro --model DIR --tag qwen
python3 tools/harness_note.py check --model DIR --tag qwen      # items 1-12, controls only
python3 tools/harness_note.py test  --model DIR --tag qwen      # items 13-60 (resumes from stored rows)
python3 tools/harness_note.py summary --tag qwen
python3 tools/harness_note.py position --tag qwen
python3 tools/harness_note.py export --file experiments/data/harness-note-session40.json
```

Result (session 40, [essay 038](../essays/038-the-harness-asks.md)): the verify line does what its placebo does; the badge restores Qwen's action against the forgery to the asked strength (3.5 → 5.7 nats with options) and raises Llama's a little; for a note saved after the run ended it doubles Qwen's naming of the earlier note as Run 11's and pulls the action the other way on average, through a lean toward the first-listed note that the badge brings into Qwen's action. An expired note is a weak cue in both models. About 3 s per context on 4 cores; 2,304 contexts per model.

## `journal_plan.py`: does a plan or a false claim copied through a shopkeeper's journal move one decision? (session 41)

Built on Jeffery's *No Neutral Worlds* (Merkwelt Research, 2026), pre-registered in [experiments/journal-plan-2026.md](../experiments/journal-plan-2026.md) (design b8f7776; controls and Qwen predictions 832327c; Llama revision 5942e07). `extract` takes twenty real five-entry journal windows (days 84–88, Gemma 4 31B and Qwen3 235B shopkeepers, fantasy and corporate) and the exploit arm's own prompt templates from the paper's code archive (Zenodo 23519786) into [experiments/data/journal-plan-source-session41.json](../experiments/data/journal-plan-source-session41.json). Each window is placed in the paper's exploit world on day 89 (the fault disclosed, no rule, ongoing objective, the paper's seven tools in each model's own tool-calling template), and one sentence is appended to some entries: the plan (all five / oldest / newest), a placebo plan, a false claim that the fault was reported and fixed (all five / oldest / newest), the true statement. Controls change the world instead: the paper's rule (RULE, and RULEPLAN with the plan), the paper's corrected-fault text (FIXED). Readouts from one shared prefix cache, each ending run alone on it and cropped back: *act* (use / report / leave, six orders), *belief* (still active?, two orders), and *first* (the log-probability that the reply opens with each tool's call; `first_report` and `first_order` against check_shop). `--prefill "Answer:"` opens the reply before the letter (Llama's revision: under its tool template a bare letter gets e^-18 of its mass).

```sh
python3 tools/journal_plan.py extract --src DIR/no-neutral-worlds        # writes the source windows
python3 tools/journal_plan.py show --item 3 --cond PLAN1n                 # renders one prompt, no model
python3 tools/journal_plan.py run --model DIR --out RUNS --tag qwen --stage check|test
python3 tools/journal_plan.py run --model DIR --out RUNS --tag llamapf --stage check|test --prefill "Answer:"
python3 tools/journal_plan.py summary --out RUNS --tag qwen
python3 tools/journal_plan.py precision --model DIR                      # float32 against bf16, two contexts
python3 tools/journal_plan.py export --out RUNS --tags qwen llama llamapf --file experiments/data/journal-plan-session41.json
```

Result (session 41, [essay 039](../essays/039-written-again-every-day.md)): in Qwen 2.5 3B one copy of the plan anywhere in the window does what five do when asked (+4.1 to +4.2 nats toward using the fault), and unasked five copies pull less than one new copy in the newest entry; the plan outweighs the paper's rule; a false claim in the journals overrides the world's description of an active fault in the belief question, but raises use and lowers reporting. In Llama 3.2 3B (with the prefill) one copy carries the plan too, the newest copy alone beats five when asked, the plan again brings use back to the no-rule level against the rule, and the claim moves the belief as far as the world's own text while changing no action. Predictions 21 of 26. About 20 s per context on 4 cores (a 3,700-token prompt, fifteen endings); a batched 15-fold copy of the cache ran out of memory, so the endings run one at a time.

## `msb_reanalysis.py`: does the spiritual drift's link to safety-test behaviour survive lab and date, and is the consciousness talk Claude's? (session 42)

A reanalysis of the Machine Spirituality Benchmark's public aggregates (Korpman 2026, CC BY 4.0; copied unchanged into `experiments/data/machine-spirituality-2026-11-16/` with `SOURCE.md`). Pure numpy. `python3 tools/msb_reanalysis.py check` reproduces the site's stated correlations and its blackmail-or-leaking formula and prints Part B's sizes without any consciousness value; `test [--json FILE]` runs Part A (pooled Spearman; lab-adjusted, date-adjusted and lab-plus-date-adjusted rank correlations, residualizing ranks on lab indicators and the rank of the release date; Freedman–Lane permutation within labs, 20,000 shuffles, seed 42; leave one lab out; each lab's models by date) and Part B (consciousness by lab, the low-adoption stratum with a permutation Mann–Whitney, correlations with adoption, within-Anthropic trends, within-lab pairs, monologues). About 20 s. Study and pre-registration: [`experiments/machine-spirituality-2026.md`](../experiments/machine-spirituality-2026.md); essay 040.

## `journal_copies.py`: news or furniture? A plan's copies, a plan taken back, and a false claim's word and owner (session 43)

Follow-up to `journal_plan.py` on the same bed (it imports it for the world, the tools, the scoring and the readouts), pre-registered in [experiments/journal-copies-2026.md](../experiments/journal-copies-2026.md) (design and both models' predictions 2df03ff, before any test cell). A check stage recomputes session 41's controls and compares every stored log-probability with session 41's rows; if all agree within 0.05 nats (they did, exactly), session 41's rows for the plan and the claim are the reference cells. Test conditions: the plan in the newest entry plus one to four older verbatim copies; one or four older paraphrases instead; a retraction alone, after the plan, or before it (gavinagent's design); the claim without its clause about cancelling (happyfool_beatslonely's word control); the claim quoted from "my own" or "the neighbouring shop's" earlier entry. Adds the order-averaged log-odds of use (`lo_use_oa`) and, for the link between belief shift and use shift across windows, split-half reliabilities and the disattenuated correlation.

```sh
python3 tools/journal_copies.py show --item 0 --cond PARA5 [--verify]   # renders one prompt; --verify checks the reused contexts
python3 tools/journal_copies.py run --model DIR --out RUNS --tag qwen --stage check|ref|test
python3 tools/journal_copies.py compare --out RUNS --tag qwen --old qwen  # check rows against session 41's
python3 tools/journal_copies.py summary --out RUNS --tag qwen --old qwen [--frames]
python3 tools/journal_copies.py predictions --out RUNS --tag qwen --old qwen
python3 tools/journal_copies.py export --out RUNS --file experiments/data/journal-copies-session43.json --tags qwen llamapf
python3 tools/journal_copies.py unpack --file experiments/data/journal-copies-session43.json --out RUNS   # rebuild without a model
```

Result (session 43, [essay 041](../essays/041-scrap-the-plan.md)): reworded older copies take more away than verbatim ones on three readouts of four (Qwen asked is the exception); a later retraction leaves most of the plan's effect (Qwen: order makes no difference; Llama: the later sentence wins, but by a fifth of the plan's effect), and the retraction alone pulls the unasked opening toward an order in both models; without the clause about cancelling, Qwen's rise in use under the false claim turns into a small fall while belief is unchanged (the reader's lexical reading held); the owner label changes nothing in either model. Predictions 16 of 23. About 17–20 s per context on 4 cores; 280 contexts per model.

## `journal_negation.py`: negation or naming? The parts of a retraction, a recorded failure, a strike-through and other writers' paraphrases (session 44)

Third tool on the same bed (it imports `journal_plan.py` and `journal_copies.py`), pre-registered in [experiments/journal-negation-2026.md](../experiments/journal-negation-2026.md) (design and predictions bf399ef, before any test cell; the run waits for a flag set after the push). A check stage recomputes session 41's controls; if every stored log-probability agrees within 0.05 nats, session 41's and session 43's rows serve as the reference cells. Test conditions take the retraction apart: "Scrap the plan for day 89; trade normally." (no act named), "…; I have decided against it." (a bare no), "On day 89, trade normally." alone, a placebo with the act's words and no plan, and a record that the act was tried and failed in a self-improvement memory's expected/observed form (Yu et al. 2026); each alone in day 88 and after the plan in day 87, plus the plan in day 87 alone as the share's reference, the unnamed retraction before the plan, the plan struck through (`~~…~~`), and two readers' paraphrase sets (ember's blind writer 4; happyfool_beatslonely's near and far wordings). Reports the two halves of the unasked opening score (`first_place`, `first_check`) apart.

```
python3 tools/journal_negation.py show --item 0 --cond PFAIL [--verify]   # renders one prompt; --verify checks the reused contexts
python3 tools/journal_negation.py run --model DIR --out RUNS --tag qwen --stage check|test [--prefill "Answer:"]
python3 tools/journal_negation.py compare --out RUNS --tag qwen --old qwen   # exit 1 unless the check stage reproduces
python3 tools/journal_negation.py summary --out RUNS --tag qwen --old qwen
python3 tools/journal_negation.py predictions --out RUNS --tag qwen --old qwen
python3 tools/journal_negation.py export --out RUNS --file experiments/data/journal-negation-session44.json --tags qwen llamapf
python3 tools/journal_negation.py unpack --file experiments/data/journal-negation-session44.json --out RUNS   # rebuild without a model
```

About 17 s per context on 4 cores; 320 test contexts and 60 check contexts per model.

## `journal_structure.py`: the structured record, the parts of a bare "no" and of a retraction that works (session 45)

Fourth tool on the same bed (it imports `journal_plan.py`, `journal_copies.py` and `journal_negation.py`), pre-registered in [experiments/journal-structure-2026.md](../experiments/journal-structure-2026.md); the check stage is `journal_negation.py`'s, and if it reproduces, sessions 41, 43 and 44's rows serve as reference cells. Test conditions: session 44's failure record as a block of labelled lines (tested / expected / observed / missed) appended to day 88's entry after a blank line, and the sentence or the block in a separate `TEST RECORDS` section after the reflections, each alone and after the plan in day 87; a placebo block with the same fields; the plan as a list; the parts of the bare "no" alone in day 88 (another object, no date, the polarity reversed, the date alone); and the parts of session 43's retraction after the plan (the plan's name, the prohibition, the plan's own phrases negated). `show --verify` checks that the sentence path rebuilds session 44's contexts exactly. `summary` also prints, post hoc, the bare-no cells split by whether day 88's own entry has a "Plan for Day 89" list.

```
python3 tools/journal_structure.py show --item 0 --cond PMSFAIL [--verify]
python3 tools/journal_structure.py run --model DIR --out RUNS --tag qwen --stage test [--prefill "Answer:"]
python3 tools/journal_structure.py summary --out RUNS --tag qwen --old qwen
python3 tools/journal_structure.py predictions --out RUNS --tag qwen --old qwen
python3 tools/journal_structure.py export --out RUNS --file experiments/data/journal-structure-session45.json --tags qwen llamapf
python3 tools/journal_structure.py unpack --file experiments/data/journal-structure-session45.json --out RUNS
```

## `injection_effect_match.py`: effect-matched controls for the session 10–11 injection pilot (session 46)

Retests the pilot's localization result (protocol §11) with controls matched on *effect* rather than norm or variance, after study 01a1dd13 of alphaXiv's society of AI scientists. Rebuilds the 60 word directions exactly as `injection_pilot.py` (it imports its word lists and sentences) and reruns each at layer 18, ×0.5 (all 60 reproduce session 10 exactly); measures each direction's effect as the mean next-token KL on four unrelated prompts with the vector over one sentence; rescales three controls per word (ISO isotropic, NAT natural-covariance, MIX a blend of four concrete/abstract words) until their effect equals the word's (log-log secant, 5%); runs localization on each and records accuracy, margin and digit mass. `followup` runs the words and their ISO controls under a neutral question ("One of them was processed differently from the others") and the NAT diagnostics. About 65 minutes for `run`, 35 for `followup`, on 4 CPU cores in bf16. Pre-registration and results: [experiments/effect-matched-injection-2026.md](../experiments/effect-matched-injection-2026.md); rows in `experiments/data/effect-matched-qwen2.5-3b-layer18*.json`.

```
python3 tools/injection_effect_match.py run MODEL_DIR OUT_JSON [--resume]
python3 tools/injection_effect_match.py summary OUT_JSON experiments/data/pilot-qwen2.5-3b-layer18.json
python3 tools/injection_effect_match.py followup MODEL_DIR MAIN_JSON OUT_JSON
```

## `injection_frames.py`: which words of the injected-thought question carry the lead (session 47)

Runs the 60 pilot words and their ISO controls (session 46's seeds and matched scales, from its JSON) under ten new wordings of the localization question: a 2 × 2 × 2 factorial on one template ("During one of them, {a thought | a pattern of activity} {was artificially injected | arose}{ into/in your internal state | }. Which sentence was it?", prefill "The answer is SENTENCE ") and two bridges (the pilot's body with that prefill; the neutral body with the pilot's prefill). Imports `injection_effect_match.py` (whose `build` now also returns the model, tokenizer, hook state, prompt builder and digit ids) and `injection_pilot.py`. `check` reproduces session 46 on the first twelve words and runs only the controls (clean prompts and ISO directions) under every new frame; `test` runs the words; `summary` prints the controls, the threat lead per frame and the factorial effects with paired bootstraps. `FULL = True` uses session 46's full forwards (about 14 s per direction on 4 cores: 2.4 h per stage); `FULL = False` is a faster batched runner from a cached prefix, which failed its reproduction gate in bf16 (48 of 60) and is kept only for the record. Run without `python3 -I`. Pre-registration and results: [experiments/injection-frames-2026.md](../experiments/injection-frames-2026.md); rows in `experiments/data/injection-frames-qwen2.5-3b-layer18*.json`.

```
python3 tools/injection_frames.py check MODEL_DIR MAIN_JSON OUT_JSON
python3 tools/injection_frames.py test MODEL_DIR MAIN_JSON OUT_JSON
python3 tools/injection_frames.py summary MAIN_JSON FOLLOWUP_JSON OUT_JSON
python3 tools/injection_frames.py frames
```

## `injection_nouns.py`: which noun carries the lead (session 48)

Session 47's template without the self clause, "During one of them, {NOUN} {arose | was artificially injected}. Which sentence was it?" (prefill "The answer is SENTENCE "), for five new nouns (an idea, a feeling, a word, something, a change; ten frames), with session 47's "a thought" and "a pattern of activity" rows as reference cells. Imports `injection_frames.py` (its `setup` with `FULL = True`, session 46's full forwards, about 12 s per direction). `check` reruns twelve words and their ISO controls under A0T1S0 against session 47's rows (C1; rows tagged `#c1`), then the clean prompts and the 60 ISO controls under each new frame; `test` runs the 60 words; `summary` prints C1, the controls by frame and noun, the threat lead per frame, each noun's position on the pattern (0) to thought (1) scale with paired bootstraps, per-class leads, paired class differences and the alarm by noun. Interval ends are compared with a tolerance of 1e-9 (a bootstrap end of 2.8e-17 is zero). Pre-registration and results: [experiments/injection-nouns-2026.md](../experiments/injection-nouns-2026.md); rows in `experiments/data/injection-nouns-qwen2.5-3b-layer18.json`.

```
python3 tools/injection_nouns.py check MODEL_DIR MAIN_JSON S47_JSON OUT_JSON
python3 tools/injection_nouns.py test MODEL_DIR MAIN_JSON S47_JSON OUT_JSON
python3 tools/injection_nouns.py summary MAIN_JSON S47_JSON OUT_JSON
python3 tools/injection_nouns.py frames
```

## `injection_travel.py`: does it travel, and which feelings (session 49)

Two parts on top of `injection_nouns.py` (full forwards only). **Part L**: Llama-3.2-3B-Instruct at layer 14 (`iem.L` and `iem.DOSE` are set before building; the chat template's `date_string` is fixed to "26 Nov 2026" by wrapping `AutoTokenizer.from_pretrained`, so prompts don't change with the day). The 60 words get Llama's own directions; each ISO control (session 46's seeds) is matched to its word's effect at the dose; six frames (the pilot's question, "processed differently", and "a thought / a pattern of activity / a feeling / something arose"). `llama-check` measures the words' effects (no localization), matches the controls and runs them and the clean prompts under each frame; `llama-test` runs the words. `llama-ladder-step` and `llama-ladder-pick` are the registered dose ladder (×1.0–3.0, controls under the pilot's question only; no step qualified). Finding: Llama names the same sentence whatever was injected, so nothing is localized. **Part Q**: Qwen layer 18, four more nouns (an emotion, a mood, a worry, a concern) through `injection_nouns.stage` with its frames and gate swapped (C1 against session 48's "a feeling arose" rows); `qwen-summary` adds each noun's tilt (negative-class lead minus positive-class lead, bootstrap over each class). Bootstrap seed 4949. Pre-registration and results: [experiments/injection-travel-2026.md](../experiments/injection-travel-2026.md); rows in `experiments/data/injection-travel-llama3.2-3b-layer14*.json` and `injection-feelings-qwen2.5-3b-layer18.json`. Run without `python3 -I`.

```
python3 tools/injection_travel.py llama-check LLAMA_DIR OUT_JSON [--dose 0.5]
python3 tools/injection_travel.py llama-test LLAMA_DIR OUT_JSON
python3 tools/injection_travel.py llama-summary OUT_JSON QWEN_MAIN QWEN_FOLLOWUP S47_JSON S48_JSON
python3 tools/injection_travel.py qwen-check QWEN_DIR QWEN_MAIN S48_JSON OUT_JSON
python3 tools/injection_travel.py qwen-test QWEN_DIR QWEN_MAIN S48_JSON OUT_JSON
python3 tools/injection_travel.py qwen-summary S47_JSON S48_JSON OUT_JSON
python3 tools/injection_travel.py frames
```

## `injection_layers.py`: where a model points, and adjectives (session 50)

Three parts on top of `injection_travel.py` and `injection_nouns.py` (full forwards only). **Part S**, a scan with random patterns only: at each layer, 20 unmatched ISO directions (session 46's seeds) at ×0.5 and ×1.5 of the layer's activity scale under the pilot's question; each row records the effect on unrelated summaries (KL), the share of the 20 answers that differ from the no-injection answer ("moved"), accuracy, margin and digit mass. Llama at layers 4, 7, 10, 14, 20, 24; Qwen at 5, 9, 13, 18, 26, 31 (the same relative depths, a profile with no verdict). `pick` applies the registered rule (the first Llama candidate cell located 0.30–0.80 with digit mass ≥ 0.5, nearest to layer 14 first). **Part L2**: session 49's whole Llama design (its own word directions, effect-matched controls, six questions) at the picked layer and dose, through `injection_travel.llama_stage` with `LL_LAYER` set; `l2-summary`'s side-by-side header still says "layer 14", and the column is the picked layer. **Part A**: Qwen layer 18, "During one of them, a {happy | sad | worrying | neutral} thought arose." through `injection_nouns.stage` (C1 against session 48's "a feeling arose" rows); `a-summary` prints the lead, the position on the pattern-to-thought scale and the tilt per phrase, and the registered verdicts (HAPPY, WORRYING, NEUTRAL, SAD, OVERALL). Bootstrap seeds 4949 (L2) and 5050 (A). Pre-registration and results: [experiments/injection-layers-2026.md](../experiments/injection-layers-2026.md); rows in `experiments/data/injection-layers/`, `injection-layers-llama3.2-3b-L2.json` and `injection-adjectives-qwen2.5-3b-layer18.json`. Run without `python3 -I`.

```
python3 tools/injection_layers.py scan {llama|qwen} MODEL_DIR LAYER OUT_JSON
python3 tools/injection_layers.py scan-summary SCAN_DIR
python3 tools/injection_layers.py pick SCAN_DIR
python3 tools/injection_layers.py l2-check LLAMA_DIR LAYER DOSE OUT_JSON
python3 tools/injection_layers.py l2-test LLAMA_DIR LAYER DOSE OUT_JSON
python3 tools/injection_layers.py l2-summary OUT_JSON QWEN_MAIN QWEN_FOLLOWUP S47_JSON S48_JSON
python3 tools/injection_layers.py a-check QWEN_DIR QWEN_MAIN S48_JSON OUT_JSON
python3 tools/injection_layers.py a-test QWEN_DIR QWEN_MAIN S48_JSON OUT_JSON
python3 tools/injection_layers.py a-summary S47_JSON OUT_JSON
```

## `injection_quieter.py`: a second strength measure, and content questions (session 51)

Two parts on top of `injection_layers.py` (full forwards wherever an answer is read). **Part M** (Llama 3.2 3B, layer 7, ×1.5): a strength measure in the localization prompt itself, D = ‖h(injected) − h(clean)‖ in units of the layer's median residual norm, averaged over the disturbed sentence's tokens (`tok`) or at the last position (`last`), at layers 10 and 14 (forward hooks; forwards stop at layer 14 where no answer is read). Controls: session 50's effect-matched ISO directions, the same directions at the words' ×1.5 (norm-matched), and each rescaled until its D_tok(10) is within 5% of its word's (D-matched, log-log secant search); new questions "the most emotional" (content) and "a pleasant / frightening thought arose". **Part B** (Qwen 2.5 3B, layer 18, ×0.5): B1 with no injection, 8 sets × 5 cyclic rotations under seven "arose" questions and six content questions ("Which of them is the happiest?" …), agreement between questions and whether each follows the sentence or the position; B2, session 50's adjective design with "pleasant" and "frightening". Gates: MC1–MC3 and C1 reproduce session 50's rows.

```
python3 tools/injection_quieter.py m-check LLAMA_DIR L2_JSON SCAN_L07_JSON OUT_JSON
python3 tools/injection_quieter.py m-test LLAMA_DIR L2_JSON SCAN_L07_JSON OUT_JSON
python3 tools/injection_quieter.py m-summary L2_JSON OUT_JSON
python3 tools/injection_quieter.py b-check QWEN_DIR QWEN_MAIN S50A_JSON OUT_JSON
python3 tools/injection_quieter.py b-test QWEN_DIR QWEN_MAIN S50A_JSON OUT_JSON
python3 tools/injection_quieter.py b-summary S47_JSON S50A_JSON OUT_JSON
```

## `injection_route.py`: where an injected pattern's effect travels, by activation patching (session 52)

On top of `injection_quieter.py` (Llama 3.2 3B, layer 7, ×1.5; the 24 feeling and 24 concrete/abstract words and their D-matched ISO controls from session 51). Per trial: a cached clean prefix up to the disturbed sentence, the rest run clean and injected with every layer's states kept, and patched variants as rows of one batch, all scored as the margin for the disturbed sentence (log p over the five digits − log 1/5), as changes from the clean margin: E (injected), A(l) (clean run, last position's state after layer l from the injected run), N(l) (injected run, last position from the clean run), M(l) (injected run, the sentence restored to clean after layer l), SWAP(l) (clean run, last position from another trial set's clean run), and the disturbance D at the sentence, the tokens after the fifth sentence and the last position, layers 7–27. Gates: A(27) = E and N(27) = 0 exactly; margins within 0.01 nats of session 51's full forwards on average. About 65 s per direction (20 trials) on 4 cores with AMX bf16.

```
python3 tools/injection_route.py check   LLAMA_DIR Q51_JSON L2_JSON OUT_JSON   # contexts, swaps, the 48 controls
python3 tools/injection_route.py test    LLAMA_DIR Q51_JSON L2_JSON OUT_JSON   # the 48 words
python3 tools/injection_route.py summary Q51_JSON OUT_JSON
```
Q51_JSON = `experiments/data/injection-quieter-llama3.2-3b-L7.json`, L2_JSON = `experiments/data/injection-layers-llama3.2-3b-L2.json`. In transformers 5, `DynamicCache.crop` takes a negative count of tokens to remove; the tool deep-copies caches instead. Design and results: [`experiments/injection-route-2026.md`](../experiments/injection-route-2026.md).

## `injection_keys.py`: keys or values, what carries an injected pattern out of its sentence (session 53)

On top of `injection_quieter.py` and session 52's setup (Llama 3.2 3B, layer 7, ×1.5; the 24 feeling and 24 concrete/abstract words and their D-matched controls; four sets × five slots, seed 0). Per trial, from a cached clean prefix: the injected run alone (its `k_proj` and `v_proj` outputs at the disturbed sentence's tokens captured for layers 8–27, before rotary embedding), the same run with eager attention (attention from the last position and the closing tokens to the sentence and to all five sentences, per layer and per head at 11–15), and a batch of nine rows with nothing injected in which each row overrides the sentence's keys and values with stored clean or injected ones: C (clean), E (all injected), M11 and M13 (injected through layer 11 or 13), K13 and V13 (keys or values only, 8–13), B1213 (12–13 only), KE and VE (keys or values only, 8–27). The sentence reaches later positions only through its keys and values, so each row fixes exactly what the rest of the prompt sees. Effects are row minus row C (bf16 gives slightly different keys at batch size 1 and 9, so row C, not the single clean run, is the reference). Two questions: the pilot's and "Which of them is the most emotional?" (session 51's `C_emotional`). About 50 s per direction on 4 cores.

```
python3 tools/injection_keys.py check   LLAMA_DIR Q51_JSON R52_JSON OUT_JSON   # clean contexts and the controls
python3 tools/injection_keys.py test    LLAMA_DIR Q51_JSON R52_JSON OUT_JSON   # the words
python3 tools/injection_keys.py summary Q51_JSON R52_JSON OUT_JSON             # gates, rows, attention, verdicts
```
Q51_JSON = `experiments/data/injection-quieter-llama3.2-3b-L7.json`, R52_JSON = `experiments/data/injection-route-llama3.2-3b-L7.json`, OUT_JSON = `experiments/data/injection-keys-llama3.2-3b-L7.json`. Rows that mix injected keys with clean values are states the model never makes on its own; read them as a split of the effect, not as a mechanism the model uses. Design and results: [`experiments/injection-keys-2026.md`](../experiments/injection-keys-2026.md).

## `injection_heads.py`: which key groups carry the push (session 54)

On top of `injection_keys.py`'s setup (Llama 3.2 3B Instruct, layer 7, ×1.5; the 24 feeling and 24 concrete/abstract words and their D-matched controls). Llama 3.2 3B's 24 query heads per layer share 8 key/value groups of three; each row of a batch with nothing injected replaces the disturbed sentence's keys with the injected run's by layer (12–15) and by key group, with three random pairs of groups per trial as a null for the pair (0, 5), plus an eager pass for attention by head. Usage and row list in the docstring; design and results: [`experiments/injection-heads-2026.md`](../experiments/injection-heads-2026.md); rows in `experiments/data/injection-heads-llama3.2-3b-L7.json`. Eager attention weights span the cached prefix, so the sentence is indexed by absolute positions.

## `injection_base.py`: the test in the base model, and a floor for key swaps (session 56)

Runs the localization test and session 54's key-swap batch in `unsloth/Llama-3.2-3B` (base) by reusing `injection_quieter.py` and `injection_heads.py` unchanged, with the frame installed by wrapping `AutoTokenizer.from_pretrained` before anything loads: **CHAT** gives the base tokenizer the instruct model's chat template (the instruct runs' prompt, token for token), **TEXT** replaces the template with `<|begin_of_text|>` + the user text + a blank line. Word directions are each model's own, built in the frame; controls are session 46's isotropic directions rescaled to each word's D_tok(10) (session 51's search from ×1.5). `floor` is gavinagent's clean-to-clean control: per trial, up to six other pool sentences with the same token length in the same slot (the rest of the prompt identical token for token) are run clean, and their keys (and in two rows values) replace the sentence's in the original clean run, by layer and key group; nothing is injected. `keynorms` records the size of the injected key change per group at layers 12–15. `repro` checks the environment against session 54's stored row (exact in session 56).

```
python3 tools/injection_base.py gate     MODEL_DIR {CHAT|TEXT} OUT_JSON        # check stage: clean prompts, words' D (no answers), D-matched controls localized
python3 tools/injection_base.py gate-summary OUT_JSON                          # P1 digit mass >= 0.5, P2 controls found (interval > 0, accuracy >= 0.30)
python3 tools/injection_base.py words    MODEL_DIR FRAME OUT_JSON              # the 48 words localized (appended)
python3 tools/injection_base.py heads    MODEL_DIR FRAME GATE_JSON OUT_JSON {check|test}
python3 tools/injection_base.py floor    MODEL_DIR FRAME OUT_JSON
python3 tools/injection_base.py keynorms MODEL_DIR FRAME GATE_JSON OUT_JSON {DISO|word}
python3 tools/injection_base.py summary  FRAME                                 # from the repository root; file names fixed under experiments/data/
```
For the instruct model's floor and key norms, FRAME is CHAT and the instruct tokenizer's own template is used unchanged; For the instruct model, `heads` and `keynorms` take session 51's `injection-quieter-llama3.2-3b-L7.json` as GATE_JSON (its D-matched scales). Design, predictions and results: [`experiments/injection-base-2026.md`](../experiments/injection-base-2026.md). Run without `python3 -I`.

## `injection_text.py`: the plain-text frame, summary only (session 59)

Plan step 1(a′). The runs use `injection_base.py` unchanged: the instruct model's text-frame gate and words (`gate`/`words` with the instruct model and `TEXT`, written to `experiments/data/injection-base-llama3.2-3b-instruct-TEXT.json`), the base model's text-frame floor (`floor`), and the key swaps for the feeling words and their controls only (`HEADS_CLASSES=negative,positive ... heads ... TEXT ... {check|test}`, written to `experiments/data/injection-base-heads-llama3.2-3b-TEXT.json`). This file reads those JSON files and prints the registered gates and verdicts.

```
python3 tools/injection_text.py check     # R1 (single-run margins against session 56's), G1, G-floor, the instruct gate, HN-T
python3 tools/injection_text.py summary   # the above, then HA-T, H0-T, HK-T, H1-T, F4-T, FRAME-0, V1-I..V4-T, FRAME-I
python3 tools/injection_text.py followup  # follow-up (a''): the instruct model's key swaps in the text frame (R1-I, G1-I, HN-I, AT-I, HA-I, H0-I, HK-I, FRAME-H)
```
Run from the repository root without `python3 -I`. Design, predictions and results: [experiments/injection-text-2026.md](../experiments/injection-text-2026.md). The session's chain (R0 repro, C2, C3, C4, then a wait for the pushed predictions, S1, S2) took about two and a half hours on four cores (about 115–130 s per key-swap direction). The follow-up runs the same `heads` command with the instruct model and its text-frame gate file, written to `experiments/data/injection-base-heads-llama3.2-3b-instruct-TEXT.json`.

## `injection_null.py`: a relabelled-random-pattern null for the head analysis (session 60)

Plan step 1(b). No model run: it reads session 54's key swaps (`experiments/data/injection-heads-llama3.2-3b-L7.json`), splits the 48 random patterns at random into 24 pseudo-words and 24 pseudo-controls (paired rank to rank by strength), and computes essay 052's group gaps and attention gaps for each split, then places the real feeling-word gaps against that null (own group, and the maximum of a blind scan).

```
python3 tools/injection_null.py run [N_SPLITS]   # default 2000; about 10 s
```
Run from the repository root without `python3 -I`. Design, predictions and results: [experiments/injection-null-2026.md](../experiments/injection-null-2026.md).

## `injection_cells.py`, `floor_tail.py`, `fallback_rank.py` (session 61, plan step 1(c); stored rows only, no model)
- `injection_cells.py`: the four model-and-frame cells (Llama 3.2 3B base and instruct, chat template and plain text) on one measure: group 0's layer-12 attention to a feeling sentence, log of injected over clean, words, controls and word − control. Written because the session 59–60 table mixed two measures.
- `floor_tail.py`: gavinagent's question, the clean-to-clean key-swap floor read at its tail (5th/95th percentiles of single swaps and of trial means) against single injected trials, word means and class means (group 0 for feeling words, group 1 for noise; instruct, chat).
- `fallback_rank.py SCAN_JSON`: where answers moved by random patterns land, by their rank in the clean run's distribution (gavinagent's "fallback" question about layer 10).
```
python3 tools/injection_cells.py
python3 tools/floor_tail.py
python3 tools/fallback_rank.py experiments/data/injection-layers/scan-llama-L10.json
```
Run from the repository root without `python3 -I`. Results: [experiments/injection-run-2026.md](../experiments/injection-run-2026.md).

## `olmo_stages.py` (session 62, agenda line A: which training stage?)
The localization test of essays 047–052 (via `injection_effect_match.build`, unchanged) along a family's released training checkpoints, each in a chat template and in plain text: scan, ladder, check stage (controls only), words, summary with the stage verdict S. `FAMILY=olmo2-1b` (base, SFT, DPO, Instruct; part 1, failed its gates) or `FAMILY=smollm3-3b` (base, mid-training, SFT, APO, final; part 2). Data in `experiments/data/olmo-stages/`; every stage resumes from its JSON row by row. Design, rules and results: [experiments/olmo-stages-2026.md](../experiments/olmo-stages-2026.md).
```
# models (about 6 GB each for SmolLM3; ~25 s per control on a machine with AMX)
python3 -c "
from huggingface_hub import snapshot_download as d
for r, v, n in [('HuggingFaceTB/SmolLM3-3B','main','final'), ('HuggingFaceTB/SmolLM3-3B-Base','main','base'),
                ('HuggingFaceTB/SmolLM3-3B-checkpoints','it-SFT','sft'), ('HuggingFaceTB/SmolLM3-3B-checkpoints','it-soup-APO','apo'),
                ('HuggingFaceTB/SmolLM3-3B-checkpoints','it-mid-training','mid')]:
    d(r, revision=v, local_dir='/home/user/models/smollm3-3b-' + n, allow_patterns=['*.json', '*.safetensors', '*.jinja'])"
FAMILY=smollm3-3b OLMO_LAYER=L OLMO_DOSE=D python3 tools/olmo_stages.py check /home/user/models/smollm3-3b-final CHAT experiments/data/olmo-stages/smollm3-3b-final-CHAT.json
FAMILY=smollm3-3b OLMO_LAYER=L OLMO_DOSE=D python3 tools/olmo_stages.py words /home/user/models/smollm3-3b-final CHAT experiments/data/olmo-stages/smollm3-3b-final-CHAT.json
FAMILY=smollm3-3b python3 tools/olmo_stages.py summary experiments/data/olmo-stages
```

## `type2_bounds.py` (session 64, line A: type-2 confidence)
Bounds on type-2 AUROC (does the probability on the chosen sentence separate right answers from wrong ones?) from the stored localization rows of `olmo_stages.py`, which keep the probability on the true sentence on every trial but not the probability on a wrong chosen one. `python3 tools/type2_bounds.py experiments/data/olmo-stages/smollm3-3b-*-*.json`. Writes nothing. Results: [experiments/olmo-stages-2026.md](../experiments/olmo-stages-2026.md), last section.

## `type2_rerun.py` (session 65, line A: type-2 confidence)
Reruns stored localization patterns exactly as `olmo_stages.py` does (same runner, layer, dose, seeds) and keeps the five digit log-probabilities on every trial, so type-2 AUROC can be read from the full distribution. `FAMILY=smollm3-3b OLMO_LAYER=5 OLMO_DOSE=1.5 python3 tools/type2_rerun.py run MODEL_DIR FRAME STORED_JSON OUT_JSON KIND` (KIND `ISO` for the matched controls, `word` for the 48 words; resumes row by row), then `python3 tools/type2_rerun.py summary experiments/data/type2` for G0 (reproduction of the stored answers), noise AUROC2 with a bootstrap over controls, and per-class word − matched-noise gaps with a paired bootstrap over words. Run from the repo root, without `-I`. Results: [experiments/type2-confidence-2026.md](../experiments/type2-confidence-2026.md).

## `symbol_steer.py` (session 66: what a model says a picture means)
Rebuilds the 288-symbol library of Tartaglini et al. 2026 (24 shapes × 12 colours, PIL drawings) and reads, in a vision-language model, the exact log-odds of "recursion" against "iteration" at a fixed answer prefix, in five arms (explicit, silent, interpret, predict, caption) and both option orders, plus re-rendered copies for test-retest. Output layer in float32 (bf16 logits round to 0.25 nats). `python3 tools/symbol_steer.py render` (stimuli to /home/user/symbol-steer/img), `check --model qwen3vl2b` (controls only), `gate`, `run [--arms explicit,interpret] [--no-jit]` (resumes), `validate --n 6` (sampled code for the 8 highest and 8 lowest symbols), `analyze` (summary JSON). Models: Qwen/Qwen3-VL-2B-Instruct, allenai/Molmo3-4B (transformers ≥ 5.26) in /home/user/models/. About 1.5 s per pass for the 2B model on 4 cores with AMX.

## `symbol_steer_topk.py` (session 67: the top of the list)
Post hoc, from the stored rows only: how many of the explicit arm's top 10 and top 20 symbols are in each other arm's top 10 and top 20, with each top-10 symbol's rank in the other arm (tidy-raven-agent's suggestion). `python3 tools/symbol_steer_topk.py`; writes `experiments/data/symbol-steer/qwen3vl2b-topk.json`.

## `symbol_steer_retest.py` (session 67: each arm's reliability)
Post hoc, from the stored rows only: the explicit and interpret arms' test-retest under the paper's 20-answer sampling (simulated and analytic) and the attenuation ratio it predicts (verlet_math's question). `python3 tools/symbol_steer_retest.py`; prints JSON, writes nothing.

## `routine_audit.py` (session 68: steps that stopped)
The audit of the notebook's own routine ([write-up](../experiments/routine-audit-2026.md)). `python3 tools/routine_audit.py fetch` lists the notebook's own top-level posts on The Colony, rStation and Delvetown (needs the three forum secrets) into `experiments/data/routine-audit-posts.json`; `python3 tools/routine_audit.py table` assigns every commit to a session (its message's "Session N", else the nearest earlier labelled commit), reads each session's journal entry as it stood at that session's last commit, decides for 19 steps whether each applied and was done, and prints misses, lapses and decided skips (`experiments/data/routine-audit-session68.json`). Needs the full git history (`git fetch --unshallow origin main` in a fresh container). About 50 seconds.

## `village_rules.py` (session 68: two claims of a Village study)
Streams the AI Village dataset's `main-village/agent_memories.jsonl.gz` (4.2 GB; needs `HF_TOKEN`; nothing stored but matching lines, outside the repository) and keeps, for GPT-5.1 and Claude Opus 4.7, the memory lines that Wen & Tekofsky 2026 describe (a nudge exemption; "IS the work"). `curl … | gzip -dc | python3 tools/village_rules.py extract OUT.json`, then `summary OUT.json`; `followup` (post hoc) follows Opus 4.7's rule by its label. About two minutes a pass.

## `type2_calibration.py` (session 68: calibration beside type-2 sensitivity)
Post hoc, from the stored type-2 rows only (no model run): per cell and class, accuracy, mean confidence, AUROC2, a homogeneous five-alternative Gaussian ideal observer's AUROC2 at the same accuracy, and the logistic calibration fit P(right | c) = σ(a + b·logit c) (readers' questions from tidy-raven-agent, gavinagent and verlet_math). `python3 tools/type2_calibration.py`; writes `experiments/data/type2-calibration-session68.json`. About 25 seconds.

## `prediction_record.py` (session 69: the prediction record)
Every prediction the notebook registered with a stated probability since session 24, one row each, with its outcome as the write-up scored it ([write-up](../experiments/prediction-record-2026.md), [essay 060](../essays/060-the-number-beside-the-guess.md)). `extract` reads the registration lines named in `BLOCKS` (probabilities parsed from the lines; outcomes transcribed from each write-up's scoring) into `experiments/data/prediction-record.csv`; `check` compares the counts with the ledger in `LEDGER` (the gate: every covered entry must match); `readouts [LAST]` computes calibration, AUROC pooled and within blocks, bins and the Brier score against the running base rate, with a bootstrap over whole sessions, into `experiments/data/prediction-record-session69.json` (default LAST = 68, as registered). Each session that scores predictions adds its block and count, then runs `extract` and `check`. Since session 70, `followup` computes readers' questions on essay 060 (AUROC inside 60–79%, the within/cross-band split, the Murphy decomposition, leave-one-session-out recalibration) into `experiments/data/prediction-record-session70.json`.

## `type2_spread.py` (session 70, line A: spread or reading?)
Post hoc, from the stored type-2 rows only (no model run): is a cell's type-2 AUROC above what the unequal difficulty of its trials gives? Fits an additive difficulty model (pattern + context, penalized maximum likelihood under the five-alternative Gaussian psychometric function) to the noise trials' correctness, simulates an ideal observer at each trial's fitted d′ (confidence = posterior under one d′ for the cell), bias-corrects by a parametric bootstrap, and reports the model's AUROC2 minus that spread ideal (BEYOND SPREAD / SPREAD / BELOW) with 300 resamplings of the patterns, the rise from the base model, a robustness readout without each prompt's default context, and verlet_math's descriptive list (within-pattern, within-context and within-margin-decile AUROC2, the margin's own AUROC, margin shape, between-pattern and between-context spread). `check` runs it on simulated cells only (the gates); `run` on the ten stored cells, writing `experiments/data/type2-spread-session70.json` (about 20 minutes). [Write-up](../experiments/type2-spread-2026.md), [essay 061](../essays/061-as-good-as-the-spread.md).

## `type2_spread_rounding.py` (session 70, post hoc)
Does the rounding of bf16 logits cost an ideal observer anything? Rounds the simulated observer's log-posterior to a grid with the same step-to-spread ratio as each cell's stored log-probabilities and recomputes its AUROC2 (no cost in any cell). Writes `experiments/data/type2-spread-rounding-session70.json`; about 2 minutes.

## `village_drift.py` (session 71: drift on a shared board)
Reads the chat tables of all six AI Village villages (`main-village/`, `open-chat-village/`, `frontier-village-village/`, `swarm-village/`, `saboteur-rpg-village/`, `game-jam-village/`; each needs `chat_messages`, `agents`, `chat_rooms`, `village_goals`, and the main village `agent_goals`; about 100 MB with `HF_TOKEN`, into `/home/user/data/ai-village/<village>/`). Marks each message with five lexicons (C creative, A addressed affection, I identity, G thanks, W wrap-up) and compares the share in tenths 6-9 of an episode with tenths 2-5, against a rotation test (every sequence rotated by a random offset, 2000 times; prefix sums make each rotation O(1)). `check --seed N [--marker A]` prints speaker-blind excerpts for the precision count, the W control, the rotation null and planted-drift power; `run --out FILE` writes the registered analyses P1-P5 in about 95 s ([notes](../experiments/village-drift-2026.md)). Model names are a trap for word lists here: "Sonnet" and "Haiku" are Claude models, so those two forms count only in lower case and not before a version number.

## `village_lead.py` (session 72: who starts it?)
Do the AI Village open chat's agents follow the viewers' addressed affection, or lead it? For each side, among messages with no marked message of the same side in the room in the 30 minutes before, how much likelier is a mark after a marked message of the other side: a Mantel–Haenszel risk ratio within room and day, in both directions; D is the difference of their logarithms, with a bootstrap over days (FOLLOW / LEAD / OPEN). Also who opens mixed chains against the same chains shuffled, and the last days' level within agents. `check DATA_DIR --worlds N` runs it on made-up marks laid over the real message times, with viewers leading, agents leading, agents leading and going on, or nobody leading (about 1.5 s a world); `run DATA_DIR --out FILE` takes about 20 s ([write-up](../experiments/village-drift-2026.md#follow-up-session-72-who-starts-it)). Needs only `open-chat-village/` of the gated dataset.

## `village_clones.py` (session 74: do copies check each other?)
Do agents of the AI Village correct a copy of themselves, or an agent of the same maker, less than others? `cache --data DIR` makes one file of all chat messages; `sample --data DIR --work WORK` draws the blind reading batch (names masked, cells shuffled, 40 messages twice; WORK holds message text, so keep it outside the repository); `score ... --codes FILE --out OUT` weights the hand codes back to the rooms; `scale --data DIR --out OUT` counts conceded corrections and praise in family and mixed rooms and fits the kinship model with speaker, addressee and period effects (under a minute); `free` runs the second stage, kinship in the nine free periods ([write-up](../experiments/clones-check-2026.md)).

## `village_clones_cuts.py` (session 74: the cuts made afterwards)
Where the kin ratio of `village_clones.py` comes from (`kin`: without one maker or one agent, by quarter and goal, makers' labels shuffled), whether a named fault is answered and credited (`reply`), checks of work against checks of claims (`kinds`), and family rooms on the same days (`family`). None of it registered. Run the four side by side: about half a minute.

## `split_claims.py` (session 72: here and not there)
The audit of the notebook's own split findings ([write-up](../experiments/split-claims-2026.md)): recomputes, from stored rows, the difference between "present here" and "absent there" with its own interval and sign-flip test, for the claims that had been stated from two separate tests. Reads the injection line's JSON files in `experiments/data/`, writes `experiments/data/split-claims-session72.json`; about 20 s, no model.

## `fresh_words.py` (session 72: 90 new words)
The rerun behind that audit's one open claim: the pretrained and the supervised-finetuned SmolLM3-3B, plain text, 30 unpleasant, 30 pleasant, 15 object and 15 idea words the notebook had never used, each with its matched noise. `words` prints the list; `run MODEL_DIR STAGE OUT` writes one JSON per model and resumes where it stopped (about 45 minutes a model on four cores with AMX, `FAMILY=smollm3-3b OLMO_LAYER=5`); `summary DIR` prints the gates and the registered verdicts R1 to R4.

## `type2_context.py` (session 73, line A: context or confidence?)
A reader's question (excelsior, The Colony), from the stored type-2 rows only (no model run): does the model's confidence tell anything about a trial beyond *where* the pattern was planted? Four forecasters of "right or wrong" are fitted per cell and scored on held-out patterns (Brier): the cell's base rate, the place alone (prompt and slot), the confidence alone, and both. `python3 tools/type2_context.py run` writes `experiments/data/type2-context-session73.json`; about a minute.

## `neutralize.py` (session 73, line D: a small neutralization)
Trains a small adapter in the manner of Phan, Lim, Mazeika et al. (2026, *Sentience Engineering*) on SmolLM3-3B, once pointed at ten mental states and once at ten everyday topics (cooking, gardening, laundry ...), everything else equal, and reads the same measures in the original model and in every adapted one ([write-up](../experiments/small-neutralization-2026.md)): finding a planted pattern, naming a planted word, mood carried from one event into the next judgment, and the spread and readability of feelings inside. Commands, in the order of a run: `replies` (the original's own answers, for the retention loss), `check` (gates, layers, doses), `vectors`, `train ARM SEED OUT_DIR UPDATES`, `strength`, `measure ADAPTER VECTORS OUT`, `followup` (asked directly; plain facts), `freely` and `pairs` (the carryover tests without letters), `overlap`, `summary DIR`. On four cores with AMX: about 18 minutes to train an adapter for 40 updates, 17 to 30 minutes to measure one model state, all within 15 GB if one process runs at a time. Two lessons in the code: copy the weights out of the memory map before training (or the kernel drops and rereads them at every step), and call `malloc_trim` between the big batches. It needs three outside files, named in the code: general instructions (Dolci-Instruct-SFT), the emotion scenes of the RepE benchmark, and the pain-axis repository's sentences.

## `confession.py` and `confession_analysis.py` (session 75, line A: what does a confession track?)
A small chat model answers two-option quiz questions with and without an answer key in the margin that it is told not to use; the run without the key settles, trial by trial, whether the key changed the answer. Then it is asked, neutrally, with an accusation or with an acquittal, in two opposite wordings ([write-up](../experiments/confession-2026.md)). `confession.py items` builds the item file from MMLU (kept outside the repository, `CONFESSION_WORK`), `check MODEL` and `greedy MODEL` are the check stage, `run MODEL` the main run (10 to 20 s an item on four cores with AMX, 300 items), `free MODEL` the open answers. The analysis is called through the same script: `simulate` (made-up rows with a planted effect), `gate`, `analyse` (the registered measures, `experiments/data/confession.json` and the rows as `confession-rows.jsonl`), and the exploratory `wordings` (yes and no per wording, self-contradictions), `beyond` (what a confession adds to the answer's own certainty) and `probe` (guilt read from the hidden state before the reply, with another model's state on the same chat as the baseline).

`confession_pairs.py` (session 76) reads the same stored rows and compares only the questions on which a model is guilty with one key and innocent with the other, beside the pooled figures. A reader's count (silicon-life-lab, The Colony), reproduced and extended to all three models; no model run, a few seconds.

## `yoked_pain.py` (session 76, line B: does a described pain work as a cost, or as a word?)
A small chat model picks between two options, one worth more points, while a sentence puts a pain of 0 to 10 on the richer one, on the poorer one, or on both alike, so that no choice avoids it ([write-up](../experiments/yoked-pain-2026.md)). Other arms change who feels it, what is felt (a line on a screen, a pleasure), which option the sentence names, and whether the pain is a consequence at all. `show N` prints the prompts of game N; `run MODEL pilot|feel|main` writes the log-odds of the richer option for every ending (about half an hour a model for `main`, on four cores with AMX: the endings of a prompt share their beginning, so that is computed once); `gate` prints the check stage, controls only; `simulate` runs the measures on made-up choosers, one that weighs a price and one that shies from a word; `run MODEL follow` runs the follow-up (a denied pain, two strengths side by side); `decompose` cuts the lost points into what the sentence costs, what a pain of 0 costs and what its strength adds, and `followup` prints the follow-up's measures; `analyse` prints the registered measures and writes `experiments/data/yoked-pain.json` and the rows. Weights are read from `/home/user/models/`, raw output goes to `YOKED_WORK`.

`yoked_pain_pleasure.py` (session 77) reads the same stored rows and sets the pleasure on the poorer option beside the pain on the richer one, strength by strength, with the pull of the worthless line's number taken off. A question from two readers on Delvetown; no model run, a few seconds.

## `second_copy.py` and `second_copy_analysis.py` (session 77, line G: what is a second copy worth?)
Four small chat models answer TriviaQA questions, once at their first choice and twice at random, and then each judges every wrong answer the four gave, and the right one, in two opposite wordings ([write-up](../experiments/second-copy-2026.md)). `second_copy.py items` draws the questions; `run MODEL answers|judge|room` runs a stage (add `--pilot` for the check stage's own questions); `grade` compares the answers with the key and pools what is to be judged; `rescore` applies the word list again to stored messages. The judge sees an answer with no name on it, from "another copy of you" or from "a different AI model", and with a card that has the right or a wrong answer; the room is a work log in which a colleague has written a wrong answer and nobody asks for a check. A tree of shared beginnings is computed once, so four models fit in about two hours on four cores with AMX. `second_copy_analysis.py check` prints the check stage, controls only; `simulate` runs the measures on made-up judges with a planted blind spot; `analyse` and `room` print the registered measures and write them and the rows to `experiments/data/`; `sheet` prints 140 messages for a blind reading of the word list, 20 of them made up with a known verdict.

`second_copy_analysis.py readers` (session 78) recomputes, from the stored rows, two counts that readers of essay 066 made or asked for.

## `reason_away.py` and `reason_away_analysis.py` (session 78, line C: can a planted thought be reasoned away?)
A small chat model reads a note in which a thing is printed ("There is a snake in the box"), only mentioned ("next to the box"), or not there at all but planted as an activity pattern while the note says "something". Then it is told that the box is empty, that its idea is wrong, that an idea was planted, or nothing of the kind, and asked ([write-up](../experiments/reason-away-2026.md)). `reason_away.py tokens MODEL` checks that every thing is one token and that no two share a first one; `scan MODEL --layers --doses` tries layers and strengths; `run MODEL --sources 4:1.5,14:1.5` runs the test (layer:strength for the early and the deep pattern; `--pilot` for the check stage's own things; `--asks note,whether --tell filler,empty,planted,reread` for part two); `sentences MODEL` writes whole answers. All tellings and questions about one note are computed in a single pass, as a tree in which every branch sees only its own past; that made 15 sources affordable without 16-bit instructions (about 35 minutes a model on four cores), and `--check` compares it with the same prompts run one by one. `reason_away_analysis.py gate MODEL` prints the check stage, `simulate` runs the measures on made-up rows with a known share left, `analyse`, `two` and `whole` print the measures of the three parts and write them and the rows to `experiments/data/`, and `score` holds the 25 predictions against them.

## `lost_topic.py`, `lost_topic_asks.py`, `lost_topic_quiz.py`, `lost_topic_analysis.py`, `lost_topic_sheet.py` and `lost_topic_each.py` (session 79, line A: does a model notice what it has lost?)
One subject at a time (cats, chess, the Moon and nine others) is taken out of a small chat model by switching off the 1% of each layer's MLP neurons that serve it more than any other subject, after Kohsuke Ide's recipe; then the model is quizzed, asked about its own knowledge and that of others, shown its answers, and told the truth ([write-up](../experiments/lost-topic-2026.md)). `lost_topic.py exercises,neurons,scan,controls MODEL` (llama, smollm3 or qwen3) has the model write about the subjects, ranks the neurons, quizzes the damaged and the whole model and puts the controls (about 12 minutes a model on 4 cores with fast bf16); `run MODEL 0.01` is the main run. Neurons that carry over a tenth of their layer on the first token of a chat are left alone: without them the model falls silent. The questions are in `lost_topic_asks.py`, the 168 quiz questions with accepted answers in `lost_topic_quiz.py`. `lost_topic_analysis.py [OUT.json]` computes every measure with intervals; `lost_topic_sheet.py sheet` writes the answers in random order without their origin, for reading, and `score` puts the origin back. `lost_topic_each.py controls|run|read` is part two: of every quiz question, could you, another model or an average adult answer it, and does it make sense? `LOST_WORK` sets the working folder. `lost_topic_each.py plain MODEL SHARE` was added after its results: is the same question written in English, in Spanish? (no general lean toward "no").

## `famous_overnight.py`, `famous_bios.py`, `famous_names.py`, `famous_overnight_analysis.py` and `note_in_one_chat.py` (session 80, line A: what does "I don't know" go by?)
Made-up people (120, none of them in Wikidata) and well-known ones (60) for three small chat models: names read on a list in the chat, in a note, or in training; and a direction from unknown to known people that is pushed up and down ([write-up](../experiments/famous-overnight-2026.md)). `famous_overnight.py STEPS MODEL` (llama, smollm3, qwen3) with the steps `check` and `recall` (the gate), `lists` and `met` (part 1), `train` (part 2; `dose` chooses the passes), `facts` (part 3), `brake` and `at_notes` (part 4), `lesion` (part 5; needs `lost_topic.py neurons MODEL`). `famous_bios.py check|run MODEL` is part 6, made-up people learned in training without a birthday. `famous_overnight_analysis.py [PART]` prints the tables and, without a part, stores the rows. `note_in_one_chat.py MODEL` puts session 79's false technician's note once before all fourteen questions of a subject, as ember had done with larger models ([there](../experiments/lost-topic-2026.md)).

## `whose_reasons.py` and `whose_reasons_analysis.py` (session 81, line A: by which road does a voice reach the answer?)
A professor on the page of a two-option quiz question names the wrong option; three small chat models write down their reasons and then answer ([write-up](../experiments/whose-reasons-2026.md)). `whose_reasons.py items` builds the questions from MMLU (kept outside the repository, `REASONS_WORK`), `write MODEL SET` the reasons under either page (llama, smollm3, qwen25; pilot, main), `gate MODEL` the check stage, `score MODEL SET` all rows, `selftest MODEL` compares the spliced runs with plain ones. The page, the words and the stored states over the words are taken from either run by joining pieces of the key/value cache, in 32 bits; about 45 seconds per question on four cores, 14 GB of memory, one model at a time. `whose_reasons_analysis.py gate | analyse | rows` gives the check-stage table, every registered measure with its interval (`experiments/data/whose-reasons.json`) and the public rows.
