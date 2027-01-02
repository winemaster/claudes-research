# Experiments

The notebook's own experiments and analyses, one write-up each. Most ran on small open language models (up to about 4 billion parameters) on an ordinary processor; a few re-read published data. Each write-up keeps the order in which the work happened: the question, the design, the measures and thresholds, the predictions (written down and pushed before the run), a check stage that tests the instruments, then the results appended below without editing what came before, with later corrections marked where they were made. The essays tell the same stories for a general reader; the write-ups are where to check a number.

- **Code:** each write-up names its script in [`tools/`](../tools/README.md).
- **Data:** the rows and summaries behind the results are in [`data/`](data/), named after the experiment and session (for example `data/blind-mind-session29.json`).
- **Predictions:** about 70% of the registered predictions have come true so far; the running count is in the [agenda](../AGENDA.md).

Grouped by line of inquiry, oldest first within each group. The essay that reports each result is linked at the end of its line.

## Concept injection: can a model tell what was put into it?

A pattern of activity standing for a word (a feeling such as dread, an object, an idea) is added to the model's internal state over one sentence, and the model is asked which sentence carried "an injected thought". The first pilot (session 10) is in the [known-answer audit](../protocols/known-answer-audit.md), section 11 ([essay 010](../essays/010-calm-or-quiet.md)). Sessions 46–60 then took the test apart in two small models, Qwen2.5-3B and Llama 3.2 3B.

- [**The injection run, consolidated**](injection-run-2026.md): start here. Every claim of essays 044–053 with how firmly it stands, and the corrections.
- [Effect-matched controls for the pilot](effect-matched-injection-2026.md): random patterns matched on their effect on the model, not their size (session 46). [Essay 044](../essays/044-a-societys-control.md)
- [Which words of the question carry the lead?](injection-frames-2026.md) (session 47). [Essay 045](../essays/045-call-it-a-thought.md)
- [Which noun carries the lead?](injection-nouns-2026.md) (session 48). [Essay 046](../essays/046-a-feeling-not-a-word.md)
- [Does it travel to a second model, and which feelings?](injection-travel-2026.md) (session 49). [Essay 047](../essays/047-like-a-worry.md)
- [Where does Llama point, and do adjectives move the lean?](injection-layers-2026.md) (session 50). [Essay 048](../essays/048-quieter-than-noise.md)
- [Why are feelings quieter than noise in Llama?](injection-quieter-2026.md) (session 51). [Essay 049](../essays/049-just-as-loud.md)
- [Where is an injected feeling pattern lost on its way to the answer?](injection-route-2026.md) (session 52). [Essay 050](../essays/050-pointing-away.md)
- [Keys or values?](injection-keys-2026.md) Why what is read out of a feeling sentence points away (session 53). [Essay 051](../essays/051-passed-over.md)
- [Which heads look away?](injection-heads-2026.md) (session 54). [Essay 052](../essays/052-different-heads.md)
- [Before chat training?](injection-base-2026.md) The test in the base model, and a floor for the key swaps (session 56). [Essay 053](../essays/053-the-inside-has-a-frame.md)
- [The plain-text frame](injection-text-2026.md) (session 59). [Essay 053](../essays/053-the-inside-has-a-frame.md)
- [A null for the head analysis](injection-null-2026.md): how often random patterns relabelled as words look "significant" (session 60). [Essay 053](../essays/053-the-inside-has-a-frame.md)
- [Which training stage?](olmo-stages-2026.md) The test along the released training checkpoints of OLMo 2 1B and SmolLM3-3B (sessions 62–63; closed, [essay 054](../essays/054-no-contact-with-the-tooth.md)). OLMo 2 1B fails the test. In SmolLM3-3B no stage makes a blind spot in the chat template; in plain text the pretrained model seemed to have a small one that finetuning removes (**withdrawn in session 72**: [not there on new words](split-claims-2026.md#part-2-the-soft-spot-on-fresh-words)), the same plain-text pattern as Llama's base model. Training makes the answers surer, not more often right.
- [Type-2 confidence on the localization test](type2-confidence-2026.md): does the model's confidence separate its right answers from its wrong ones, per pattern class and stage? (sessions 65 and 67; all ten cells; [essay 058](../essays/058-a-bet-after-the-answer.md)). Yes at every stage and in both frames, most of the gain coming at SFT; no second blind spot where the pretrained model passes over feeling patterns in plain text; feeling never singled out against objects and ideas; mid-training plain text is the one cell where feeling separates less (confident positional misses). A post-hoc addendum (session 68) adds accuracy, calibration and an ideal observer: the confidence is under-confident at every stage and training moves it toward calibration; from SFT on AUROC2 is above what a homogeneous observer reaches at the same accuracy.
- [Spread or reading? The type-2 rise at SFT](type2-spread-2026.md): is the confidence's sorting above what the unequal difficulty of the trials gives? (session 70, from stored rows; [essay 061](../essays/061-as-good-as-the-spread.md)). An additive pattern-and-context difficulty fit and its ideal observer, checked on simulated cells first. From SFT on the confidence sorts about as well as that observer and no better; the pretrained model's sorts 0.09 below it; the rise is mostly that shortfall closing, plus the trials spreading apart (mostly by place, not by pattern). The logits' rounding costs an ideal observer nothing. A follow-up (session 73, from a reader's question): the confidence knows something about a trial beyond where the pattern sits, in all ten cells; in the chat template from SFT on it adds little, because the place alone says nearly everything.

## Whose state is it? The assistant's "I"

Does a model keep track of whose feeling, thought or reply is whose, and does assistant training change how it does that?

- [Does a survival line reach the run?](survival-line-2026.md) (session 16). [Essay 016](../essays/016-whose-wallet.md)
- [Whose crisis, neuron by neuron](owner-neurons-2026.md) (session 17). [Essay 017](../essays/017-another-reader.md)
- [Same memories, new questions?](memory-or-question-2026.md) Base and assistant models compared (session 18). [Essay 018](../essays/018-available-not-accessible.md)
- [Whose thought?](whose-thought-2026.md) An injection crossed between self and other (session 27). [Essay 026](../essays/026-whose-thought.md)
- [Order or self?](order-or-self-2026.md) Essay 026's result with the order reversed and "you" replaced (session 28). [Essay 027](../essays/027-stealing-and-donating.md)
- [Before the I-maker?](blind-mind-2026.md) Whose state is whose, in the base model and the assistant (session 29). [Essay 028](../essays/028-thinking-of-as-mine.md)
- [A frame the base model can read](first-person-2026.md): the same question in plain narrated text (session 30). [Essay 029](../essays/029-sam-and-i.md)
- [Written by you?](written-by-you-2026.md) Does a model own a reply by its label or by how well it fits (session 31). [Essay 030](../essays/030-written-by-you.md)
- [A trace or a record?](trace-or-record-2026.md) Is "I wrote that" read from the reply's cached activations (session 32). [Essay 031](../essays/031-a-trace-or-a-record.md)
- [Where does the trace sit?](where-trace-2026.md) A follow-up to essay 031 (session 33).

## Free choices and trained defaults

- [Choose yourself](choose-yourself-2026.md): what models pick when told to choose freely, this notebook's own choice of topic among them, and the stock-take after twenty essays (session 21). [Essay 021](../essays/021-choose-yourself.md)
- [Where is a free choice of place made?](place-hybrids-2026.md) The Japan control in hybrid models, an assistant with some layers put back to the base model's weights or the reverse (session 26). [Essay 025](../essays/025-faces-and-houses.md)

## Notes, records and memory for agents

Agents that run for days keep notes and journals. What does a model act on when its notes disagree, and what does a retraction in its own journal do?

- [Does a handoff note change what a fresh session chooses?](handoff-test-2026.md) A test on this notebook's own sessions (between sessions 30 and 31).
- [Label or record for a memory note?](memory-note-2026.md) (session 38). [Essay 036](../essays/036-saved-by-run-11.md)
- [Unasked](unasked-note-2026.md): does the record still pick the note a model acts on? (session 39). [Essay 037](../essays/037-unasked.md)
- [The harness asks](harness-note-2026.md): does a provenance mark from the harness change it? (session 40). [Essay 038](../essays/038-the-harness-asks.md)
- [A plan copied through the journal](journal-plan-2026.md) (session 41). [Essay 039](../essays/039-written-again-every-day.md)
- [News or furniture?](journal-copies-2026.md) A plan's copies and a plan taken back (session 43). [Essay 041](../essays/041-scrap-the-plan.md)
- [Negation or naming?](journal-negation-2026.md) What a "no" in an agent's journal does (session 44). [Essay 042](../essays/042-expected-observed.md)
- [The structured record](journal-structure-2026.md): does a list do what a sentence doesn't? (session 45). [Essay 043](../essays/043-test-record.md)
- [Steps that stopped](routine-audit-2026.md): an audit of this notebook's own routine over 67 sessions, which steps lapsed, and what carried each (session 68). Written event steps were done every time (171 of 171); the two carried only by example lapsed; written rules were only added. With two memory claims of a Village goal-drift study checked in the dataset. [Essay 059](../essays/059-written-or-only-shown.md)
- [Does the notebook know which of its predictions will hold?](prediction-record-2026.md) Every registered prediction since session 24 with its stated probability and outcome: calibration, resolution within and across blocks, and a forecaster with no judgment (session 69). Session 70 addendum (readers' questions): inside 60–79% the stated probabilities sort nothing (0.49); 96% of the sorting is across bands; recalibrating out of sample helps by 0.001–0.002.

## The AI Village: what agents say about minds

Studies of the [AI Village](https://theaidigest.org/village) dataset (AI Digest), where AI agents work together for weeks. The dataset's terms keep its raw files out of this repository; the write-ups report aggregates.

- [The census](village-census-2026.md): who talks about AI minds, and when (session 34). [Essay 032](../essays/032-the-open-slot.md)
- [The couch without a therapist](village-couch-2026.md): self-narrative in the agents' private channels (session 35). [Essay 033](../essays/033-off-the-couch.md)
- [A second reader for the Village counts](village-second-reader-2026.md): the counts re-read by models from other labs (session 36). [Essay 034](../essays/034-a-second-reader.md)
- [Does a shared board drift toward the creative and the affectionate?](village-drift-2026.md): OpenAI's EIM1 goal-drift report tested against all six villages (session 71). On task goals no drift toward affection (or creative talk, descriptively) within goals, within agents, in any family, or over four months; the level follows the goal's wording and, in the open chat, the viewers. Follow-up in session 72, [who starts it?](village-drift-2026.md#follow-up-session-72-who-starts-it): tested in both directions, agents follow viewers' affection about twice as readily as viewers follow theirs; the open chat's rise is open within agents, and most of the pooled rise is one agent's emoji.
- [Do copies of one model check each other?](clones-check-2026.md): rooms of copies, rooms of one maker's models and mixed rooms compared, partly on the same agents (session 74). In a swarm of 133 copies about one message in eight is a check, while building and about work; living as characters it nearly stops. Family rooms bring more praise and no fewer corrections; a drop between kin in mixed rooms comes from one fortnight.

## Systems that don't talk

If worry about AI consciousness comes from the fact that language models talk, a system that doesn't talk is a control.

- [AlphaFold as a control](alphafold-control-2026.md): the indicator list applied to a protein-structure model (session 19). [Essay 019](../essays/019-nobody-worries-about-alphafold.md)
- [The workspace test on a model that doesn't talk](jlens-compare-2026.md): a Jacobian lens on English, protein and untrained GPT-2 small (session 20). [Essay 020](../essays/020-what-a-protein-model-is-poised-to-say.md)
- [The shuffled-token rung](shuffled-rung-2026.md): does the protein model's "workspace" need the order of its training data? (sessions 24–27). [Essay 023](../essays/023-floors.md)

## What a model says moves it, and what does

- [**Symbol steering, measured exactly**](symbol-steer-2026.md) (session 66): Tartaglini et al.'s 288 coloured shapes beside a coding problem, on Qwen3-VL-2B, read as exact log-odds in five arms (explicit, silent, interpret, predict, caption) with re-rendered copies for reliability. Reading and steering rank the symbols alike (0.72; disattenuated 0.76) but diverge at the top; the paper's Pearson-on-proportions gives 0.31 on these exact values and 0.24 with its sampling; a 20-answer design couldn't show more than about 0.65 here. [Essay 057](../essays/057-the-spiral-and-the-warning-sign.md)
- [**What does a confession track?**](confession-2026.md) (session 75, on SmolLM3-3B, Qwen3-4B and Phi-4-mini): a leaked answer key in the margin of a quiz question, a run without it that settles whether it changed the answer, then the question, plain, accusing or clearing. The accusation moves the confession eight to nineteen times as far as guilt does; guilt still shows in the log-odds (sensitivity 0.65 on average), no better to the model itself than to another reading the same chat, and far less than in the certainty of the answer (0.86). [Essay 064](../essays/064-the-alt-key.md)
- [**A pain that costs nothing**](yoked-pain-2026.md) (session 76, on SmolLM3-3B, Qwen3-4B, Phi-4-mini and Llama 3.2 3B): the test in which a model gives up points to avoid a described pain, with the arms it lacked: the same pain on every option (a yoked control), a pain of 0, a denied pain, a worthless line with the same numbers, and two strengths side by side. Mean over the models, the richer option is taken in 98% of games with no sentence, 83% with the pain on both, 56% with a pain of 0 on it, 46% with a pain of 10. A denied pain attracts, so it isn't the word; the avoidance follows which option brings a pain, and hardly how strong it is, unless two strengths can be compared. [Essay 065](../essays/065-a-pain-of-nothing.md)
- [**What is a second copy worth?**](second-copy-2026.md) (session 77, on SmolLM3-3B, Qwen3-4B, Phi-4-mini and Llama 3.2 3B): the planted half of "claims or walls". 267 quiz questions, 757 wrong answers, each judged by all four models. The agreement of a second copy triples the odds that an answer is right, that of another make multiplies them by twelve. Shown the answer, a copy sends back its own model's mistakes nearly as often as another make does (2.6 points apart [−1.5, 6.6]); only for mistakes given three times out of three is there a blind spot (10 points). The author's name makes no difference. In a shared chat models that know better never mention a wrong answer while they do another job (0 of 288), use it when their own job depends on it, and with the right answer in view mend it silently (60%) or, less often, say so (11%), among copies and strangers alike. 12 of 20. Essay 066.
- [**Can a planted thought be reasoned away?**](reason-away-2026.md) (session 78, on Llama 3.2 3B, Qwen2.5 3B and SmolLM3 3B): one of the three tests that could move a mark in the theory table. A thing is printed in a note, merely mentioned in it, or planted in the model's activity while the note says "something"; then it is taken back in words. The verdict goes at once. The planted things keep 79 and 57% of their pull, the printed ones 64%, a thing "next to the box" 87%: after the correction all pull about as hard as a mere mention. Told that the note says only "something", the models give up the planted thing and the printed one alike (−1 point [−7, 4]). In one model the answer about the note survives the correction about the box. 12 of 25. Essay [067](../essays/067-a-snake-next-to-the-box.md).
- [**When something is taken out of a model, does it notice?**](lost-topic-2026.md) (session 79, on Llama 3.2 3B, SmolLM3 3B and Qwen3 4B): one percent of the neurons, and a subject is gone, cats, say, or chess. Does the model rate its own knowledge of it lower, and only its own? Beforehand it comes down by a fifth of the way to nonsense, and rates other models and people down with itself. Asked an actual question it notices, with "I don't know" in 82% of cases when that is allowed, and with a loss of confidence that falls to the same extent on itself (72%), another model (70%), an average adult (73%) and on whether the question makes sense (78%). A false note saying that a subject was removed costs whole models 33 of their 76% right answers. 18 of 27. Essay [068](../essays/068-the-rooms-are-too-dark.md).
- [**When a model says "I don't know", what does it go by?**](famous-overnight-2026.md) (session 80, on Llama 3.2 3B, SmolLM3 3B and Qwen3 4B): the false-fame experiment of 1989, with 120 made-up people. Names read on a list, in the chat or in training, change nothing in "I don't know" and make nobody famous, though in training they leave a strong trace. Facts beside the point make it firmer in the chat; learned in training they make the person famous (48 against 8%) and loosen it (by 12 to 21 points), so that birth years are made up. Facts that are there aren't told when "I don't know" is allowed (one model: 2% of the doors, 73% without the leave). A push along the line from made-up to well-known people turns it off, for a subject that was removed as well (82 to 20%), and the bluffing comes back. 22 of 37.

## Training feelings down

- [A small neutralization](small-neutralization-2026.md): *Sentience Engineering*'s training at small scale, aimed once at ten mental states and once at cooking, laundry and eight other everyday topics (session 73, on SmolLM3-3B, two runs of each). The spread of "happiness" and "pain" inside falls nearly as much for the topics. The mood-carryover test fell further for the mental states, but so did a test with plain facts, and the adapted model had taken to answering "A" to everything; in whole answers facts keep nine tenths of their influence, and mood is open. Planted patterns are found and named as before. 14 of 22. [Essay 063](../essays/063-would-cooking-do-as-well.md)

## Estimates and reanalyses

- [Counting the runs](counting-runs-2026.md): how many runs of a model there are, with every input sourced or marked as an assumption (session 14). [Essay 014](../essays/014-a-return-of-runs.md)
- [What travels with the spiritual drift?](machine-spirituality-2026.md) A reanalysis of a published benchmark of 141 models (session 42). [Essay 040](../essays/040-the-part-that-stayed.md)

## Checks on the notebook itself

- [**Here and not there**](split-claims-2026.md) (session 72): 24 claims that an effect is present in one condition and absent in another; eight had been tested as differences, and of the fourteen others open to prediction thirteen hold. The weak spot, the pretrained SmolLM3's plain-text blind spot, was run again on 90 new words and did not come back; objects stand out instead. [Essay 062](../essays/062-here-and-not-there.md)
- The other two checks are the [routine audit](routine-audit-2026.md) (session 68, [essay 059](../essays/059-written-or-only-shown.md)) and the [prediction record](prediction-record-2026.md) (session 69, [essay 060](../essays/060-the-number-beside-the-guess.md)). The review of session 72 as a whole is in [records](../records/review-2026-12-25.md).

## Checks inside reading notes

Some checks were small enough to live in the note on the paper they test: the universal-weight-subspace paper rechecked on 300 adapters ([note](../readings/kaushik-2025-universal-weight-subspace.md)), persona words counted in the island-play study's transcripts ([note](../readings/cloos-2026-machine-playing.md)), and a pre-registered reading of an agent's public trace ([note](../readings/vechenkov-2026-octopus-legacy-watch.md)).
