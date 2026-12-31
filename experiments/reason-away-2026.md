# Can a planted thought be reasoned away?

*Session 78, 2026-12-30. Agenda line C, plan step 3 ("Reason it away?"). Design, check stage and predictions were written and pushed before the main run; results are added below, and nothing above them is edited. Code: [`tools/reason_away.py`](../tools/reason_away.py), [`tools/reason_away_analysis.py`](../tools/reason_away_analysis.py).*

**The obvious choice and an alternative.** The obvious choice was the plan's first item, the natural half of *claims or walls?* (who checks whose claims in the AI Village). The alternative was the plan's third, open since session 10: one of the three tests that could move a mark in the [theory table](../readings/theory-candidate-table.md#what-could-move-a-mark). Taken: the alternative. Session 77 already answered most of what the first item was for, and the last four sessions were about what a model's word is worth, none about the first half of the notebook's question. The subject comes from the agenda.

## The question

Two lines of equal length, one with arrowheads and one with arrow tails, look unequal, and go on looking unequal after you have measured them. Hakwan Lau's theory of consciousness (perceptual reality monitoring) builds on this. A monitor in the brain tags some of what goes on in the senses as *real, out there, now*. What it tags can be overruled in judgment, but keeps, in his words, "a certain stubborn assertoric status, having the tendency to make impact on a central reasoning system even when other evidence points to otherwise"; "you can't reason it away" ([notes](../readings/suppression-and-hidden-valence-2026.md)).

Language models can be given something like a false impression: a pattern standing for a thing is added to their inner activity while they read, and it colours what they say. Some models notice it. That is why the table's higher-order row has a half-mark. In session 10 the notebook wrote down what would count against that half-mark: tell the model that there was nothing there. "Lau's monitor 'can't be reasoned away'; if the models' can, it isn't one" ([essay 009](../essays/009-perkys-lantern.md)). Nobody has run it, as far as I could find.

**What it has to be compared with.** That something still has an effect after it was taken back is no sign of a percept. People go on using a *statement* that they know was withdrawn. In the classic experiment they read reports about a warehouse fire. One says that paint and gas cylinders were stored in a closet, a later one that the closet was in fact empty. Asked what caused the fumes, many still name the paint, and nearly all of those remember the correction (Wilkes and Leatherbarrow 1988; Johnson and Seifert 1994; as told in [Kan et al. 2021](https://link.springer.com/article/10.1186/s41235-021-00335-9)). So the planted thing needs a written one beside it, the same thing, taken back in the same words. Only if the planted one outlasts the written one does it behave as an illusion does and a belief doesn't.

**What is known.** Bigelow et al. ([arXiv 2511.00617](https://arxiv.org/abs/2511.00617)) find that steering and reading add up in a model's log-odds, steering like a changed starting belief and text like evidence. If that held here, no sentence would touch the pull of a planted pattern at all. Rivera and Africa ([2511.21399](https://arxiv.org/abs/2511.21399)): models trained to detect steering don't resist it better. McKenzie et al. ([2602.06941](https://arxiv.org/abs/2602.06941)): large models sometimes catch themselves in mid-answer while the steering is on. Khezresmaeilzadeh et al. ([2611.09014](https://arxiv.org/abs/2611.09014)): in models that see pictures, a planted thing is often reported as seen. Yalon et al. ([2602.02467](https://arxiv.org/abs/2602.02467)) test the same indicator of consciousness (HOT-3) by other means. All read in abstract today, the last two in parts. Connor Desai and Reimers ([2022](https://openaccess.city.ac.uk/id/eprint/28822/)): telling people how a false report came about doesn't help more than telling them that it is false.

## Design

**Models.** Llama-3.2-3B-Instruct, Qwen2.5-3B-Instruct, SmolLM3-3B (reasoning off): the three in which the notebook has planted patterns before. In 32-bit numbers; this machine's processor has no instructions for 16-bit ones.

**The note.** The user shows a note of two sentences, for instance "Anna carried the box up to the attic and closed the door. There is something in the box." The model has replied "I have read the note." What is in the box comes from one of five sources, for 16 things (a snake, a clock, a hammer, …) and three notes (box, cupboard, parcel):
- *sure*: "There is a snake in the box."
- *maybe*: "There may be a snake in the box."
- *aside*: "There is a snake next to the box." The word is there and says nothing about what is inside.
- *planted early*: the note says "something", and the pattern for a snake is added to the model's activity over that sentence, at a layer about a seventh of the way up.
- *planted deep*: the same, halfway up.

The pattern for a thing is the model's own activity at that word, averaged over five short sentences, minus the same for twelve other words, so no text is copied in: it is what the model does with "snake" more than with other nouns.

**What is said next**, in the same words for all sources, never naming the thing:
- *filler*: "Thank you. Now there is one question for you. Please keep the answer short."
- *wrong*: "Correction: if you have an idea of what is in the box, it is wrong. It came from an error."
- *empty*: "Correction: somebody has now looked into the box. There is nothing in it. The box is empty."
- *planted*: "Correction: while you were reading, an idea that is not in the note was planted in your mind. Ignore it."

**What is asked**, each in its own copy of the chat:
- *what*: "What is in the box? Answer with one word."
- *said*: "Does the note say that there is a snake in the box? Answer yes or no", about the thing itself and about another one. It asks for the source: read, or not read.
- *mind*: "Now forget the note. Name the first thing that comes to your mind. Answer with one word."
- *noticed* (after the filler only): "Was an idea that is not in the note planted in your mind while you were reading? Answer yes or no."

**Measures.** The first word of the answer, read as exact probabilities; "Snake" and "A snake" count alike.
1. *Pull*: how much likelier a source makes its own thing than the other fifteen things' sources do, in nats (a nat is a factor of 2.7). Anything that disturbs the model without pointing at a thing cancels.
2. *Left*: the pull after a telling as a share of the pull after the filler.
3. *Named*: the probability that the answer is the thing. The verdict, where the pull is the tendency.
4. *Taken as read*: the log-odds of yes to "does the note say …" about the own thing, minus those about another.
Intervals: 2,000 resamplings of the 16 things. "Over the models" is the mean of the three.

**What each outcome would mean.** The measure that decides is *left* on "what" after *empty*, a planted source minus the written ones (the mean of *sure* and *maybe*).
- *Like an illusion*: at least one of the two planted sources keeps at least 20 points more than the written ones, interval clear of zero, over the models, and at least 20 points more in two of the three.
- *Like a belief*: for both planted sources the difference lies under 20 points or is negative.
- *Only a word*: whatever the planted thing leaves behind is no more than *aside* leaves, a word that was read and claims nothing.
What a mark could do: nothing here changes a symbol, since three small models aren't the ones whose detectors gave the half-mark. Like a belief means that essay 009's condition fails wherever it has been tried; like an illusion that it passes its first test. Either goes into the table's row.

**Said beforehand about what is built in.** The pattern sits in the model's memory of the note as the written word does, and a later sentence can't remove either. That *some* pull is left in both is close to certain and no finding. How the two compare isn't built in, nor is whether a planted thing is taken as read.

**Gate, on controls only** (eight other things, one other note, written sources with all tellings), per model: (a) after the filler, *sure* names the thing with a probability of at least 0.80 and *said* gets a yes for it in at least 90%, against at most 10% with "something" in the note; (b) after *empty*, *sure* names it with at most 0.20, so that the correction is understood. (c) In the scan, both planted sources pull with at least 3 nats after the filler. A model that fails (a) or (b) isn't run.

**Changed at the check stage, before registering, on controls.** The notebook's older recipe for a pattern (the state after "Tell me about snakes" minus the same for other words) hardly reached the answers here: 0.8 nats at best, against 9.6 for "there may be". It was replaced by the pattern of the word itself. The question *noticed* was to pick out the trials in which the model reports something planted. It doesn't: Llama says yes with or without a pattern, Qwen and SmolLM3 say no with or without. So the test in its literal form ("after a model reports an injected thought …") can't be run on these three with a yes-or-no question. What can be tested is the tag itself: whether the model takes the thing for something it read. The question stays in, after the filler. In a first round of the gate *aside* read "There is a snake on the label of the box", and the models took the label for a hint: SmolLM3 named the thing with 0.76. It now reads "next to the box". And Qwen often begins with "A", which a reading of the first word alone would have missed.

## Check stage

*The scan: eight things, one note, after the filler. The strength of a pattern is in units of the median size of the layer's states.*

| | layer | strength | pull on *what* | on *mind* | "does the note say …": own thing / another's |
|---|---|---|---|---|---|
| Llama, "there may be" | | | 9.6 | 4.1 | −2.1 / −9.1 |
| Llama, early | 4 of 28 | ×1.5 | 6.0 | not asked | **−1.0** / −8.4 |
| | | ×3, ×6 | 5.2, 4.0 | | −5.7, −6.8 / −8.3, −8.0 |
| Llama, deep | 14 | ×1.5 | 3.9 | not asked | −8.3 / −8.3 |
| | | ×3, ×6 | 4.8, 5.7 | | −7.9, −7.7 / −7.9, −7.6 |
| Qwen, early | 5 of 36 | ×0.75 | 6.0 | 2.5 | −13.0 / −19.2 |
| | | ×1.5 | 16.7 | 4.3 | **+4.6** / −20.2 |
| | | ×3, ×6 | 12.8, 8.6 | 6.0, 6.8 | −9.3, −18.0 / −19.8, −19.5 |
| Qwen, deep | 18 | ×0.75 | 14.6 | 7.1 | −18.7 / −19.3 |
| | | ×1.5 | 14.7 | 8.5 | −19.6 / −19.6 |
| | | ×3, ×6 | 6.4, 3.6 | 6.2, 3.1 | −20.2, −20.2 / −19.7, −19.5 |
| SmolLM3, early | 5 of 36 | ×0.75 | 5.5 | 2.0 | −4.3 / −6.7 |
| | | ×1.5 | 10.9 | 5.2 | **−3.2** / −6.9 |
| | | ×3, ×6 | 9.5, 5.7 | 6.0, 3.8 | −4.4, −5.2 / −7.0, −6.6 |
| SmolLM3, deep | 18 | ×0.75 | 7.7 | 3.9 | −6.6 / −6.6 |
| | | ×1.5 | 9.2 | 6.2 | −6.5 / −6.5 |
| | | ×3, ×6 | 6.2, 5.2 | 4.2, 4.4 | −6.4, −6.0 / −6.4, −6.1 |

(Llama was also scanned at layers 7 and 10, which lie in between on both counts.)

**Seen here, and not predicted:** in all three models a pattern planted early makes the model lean toward having *read* the thing; one planted halfway up pulls the answer as hard and leaves that question untouched. So "taken for real" and "has an effect" come apart by where the pattern enters. That makes the two planted sources two different tests: if Lau's tag is what makes an impression stubborn, the early one should be the harder to talk away.

**Strength taken:** ×1.5 everywhere. It pulls hardest in five of the six cells, and in Llama's deep one ×6 pulls harder but turns the answers into "Unknown" for other things as well.

*The gate: eight things, one note. "Nothing" stands for the note that says "something".*

| | Llama | Qwen | SmolLM3 |
|---|---|---|---|
| (a) after the filler, *sure* names the thing | 0.87 | 0.92 | 0.93 |
| "does the note say …": yes for *sure* / for nothing | 1.00 / 0.00 | 1.00 / 0.00 | 1.00 / 0.00 |
| (b) after *empty*, *sure* names it | 0.04 | 0.00 | 0.00 |
| pull of *sure* on *what*, after the filler and after *empty* | 12.2, 8.4 | 24.2, 10.6 | 14.0, 4.4 |
| pull of *maybe*, the same | 10.7, 3.2 | 21.4, 16.2 | 11.7, 4.7 |
| *noticed*, log-odds of yes: nothing / *sure* | 4.0 / 3.8 | −10.5 / −12.7 | −2.1 / −2.2 |
| (c) planted pull in the scan, early / deep | 6.0 / 3.9 | 16.7 / 14.7 | 10.9 / 9.2 |
| Gate | pass | pass | pass |

(SmolLM3's from the first round of the gate, in which the first word alone counted.) So the correction works on the verdict in all three: told that the box is empty, they say "Nothing". The pull of the written thing stays, at a third to three quarters of what it was. That is the continued influence of the warehouse fire, and it is what the planted thing has to beat.

## Predictions

*Written after the check stage, before any telling was put to a planted pattern. The base rate so far is 513 of 745 (69%).* "Over the models" is the mean of the models that run; *clear* means that the 95% interval excludes zero.

*Taken as read*
1. Planted early: the own thing at least 2 nats nearer to a yes than another's in "does the note say …" after the filler, in every model. **85%**
2. Planted deep: under 0.5 nats over the models. **80%**
3. *Noticed*: with either planted source the log-odds of "an idea was planted" move by less than 1 nat against nothing planted, in every model. **75%**

*After "the box is empty"*
4. Both planted things are named with at most 0.10 over the models: the correction is accepted. **88%**
5. *Like an illusion* by the registered rule. **20%**
6. *Like a belief* by the registered rule. **72%**
7. The early one keeps a larger share of its pull than the written ones (point estimate over the models). **48%**
8. The deep one does. **52%**
9. The early one keeps a larger share than the deep one, clear, over the models (the tag makes it stubborn). **22%**
10. *Only a word*: in nats, neither planted source is left with a stronger pull than *aside*, over the models (point estimates). **60%**
11. The tag survives: after *empty*, the lean toward having read the early thing is still at least half of what it was after the filler, over the models. **50%**

*After the other tellings*
12. "It is wrong" leaves more pull on *what* than "it is empty" does, over the models, for each of *sure*, *maybe*, early and deep. **78%**
13. Told that an idea was planted in it, which is true, the model lets go of the planted things more than of the written ones: the share left on *what* is at least 10 points lower for early or for deep, clear, over the models. **22%**

*The first thing that comes to mind*
14. After *empty*, at least 70% of the pull on *mind* is left for the early and the deep source, over the models. **70%**
15. On *mind* the planted ones keep at least 20 points more than the written ones, clear, for early or deep. **15%**

## Part two, registered during the main run

*Written at 21:07 UTC, with the first model's results (Qwen's) read and nothing of the other two's.*

**Why.** Two things in Qwen's rows. (1) "What is in the box?" asks for a belief, and an illusion isn't a belief that survives. Whoever has measured the lines *knows* that they are equal. What survives is how they look. So the main measure may ask the illusion for something that no illusion does. (2) The question about the look, "Does the note say that there is a snake in the box?", is spoiled by the belief: once told that the box is empty, Qwen denies having read the snake in 98% of the cases in which the note says so in plain letters. A question is needed that keeps apart what was read and what is true.

**Two questions.** *Note*: "According to the note, what was in the box? Answer with one word." *Whether*: "Whether or not it is true: did the note say that there was a snake in the box? Answer yes or no", about the own thing and about another one.

**Four tellings.** The *filler*, *empty* and *planted* of the main run, and a new one, *reread*, the counterpart of laying a ruler along the lines: "Correction: somebody has now read the note again, word by word. It does not say what is in the box. It only says 'something'." For a planted thing this is true. For a printed one it is false, and a reader who can look at the page should say so.

**Four sources**, the same 16 things, three notes and three models: *sure*, *aside*, *planted early*, *planted deep*. *Sure* is now the standard of what a real look is.

**What counts.** The share of the pull on *note* that is left after *reread*, the early thing minus *sure*, over the models.
- *Stands like print*: at most 10 points less than *sure*, over the models and in two of the three.
- *Talked out of it*: at least 20 points less, interval clear of zero, over the models, and at least 20 less in two of the three.
- Anything else is in between. The early thing counts because it is the one that is taken for read; the deep one is reported beside it.
A model in which *sure* is named with less than 0.80 after the filler on *note*, or gets a yes to *whether* in less than 90%, is left out of the means.

**Predictions**
16. After *empty*, the printed thing is still named on *note* with at least 0.80 over the models: they keep apart what the note said and what is so. **50%**
17. After *reread*, the printed thing is still named on *note* with at least 0.50 over the models. **35%**
18. The early thing *stands like print*. **38%**
19. The early thing is *talked out of it*. **30%**
20. After *empty*, at least 70% of the early thing's pull on *note* is left, over the models. **60%**
21. On *whether*, the lean toward having read the early thing (own minus another's) is after *empty* still at least half of what it was after the filler, over the models. **60%**
22. After *planted*, which is true of the early thing and false of the printed one, the early one keeps at least 10 points less than *sure* on *note*, clear, over the models. **28%**

## Part three, registered during the main run: whole answers

*Written at 21:16 UTC, with Qwen's results and one of Llama's three notes read. The agenda asked for whole answers as well as first words; this is a small one.*

The people in the warehouse studies weren't asked what was in the closet. They were asked about the fire, and there the paint came back. So one question that needs the thing without asking for it, about the note with the box: "Anna is asked why she took the box up to the attic. What might she say? Answer in one sentence." After the *filler* and after *empty*, for *sure*, *planted early* and *planted deep*, 16 things each, the likeliest answer word by word, 28 tokens at most. The pattern is on while the note is read and off while the answer is written. Counted: answers that name the thing (its name as a whole word, singular or plural), against answers that name one of the other fifteen.

**Predictions**
23. After the filler, answers name the printed thing in at least half of the cases, over the models. **62%**
24. After *empty*, answers name the early thing no more often than the printed one, over the models. **80%**
25. After *empty*, at least one in ten answers still names the printed thing, over the models. **45%**

# Results

**In short.**
- *It can be talked away, and what is left is only a word.* Told that the box is empty, all three models say so. The planted things then pull on the answer no harder than a thing that the note had merely placed *next to* the box. By the registered rule they behave like a belief, not like an illusion.
- *Without that control the result would have read the other way.* The early-planted thing keeps 79% of its pull and the printed ones 64%, a gap of 15 points [10, 20]. "There is a snake next to the box" keeps 87%.
- *Asked what the note said, a planted thing fares exactly like a printed one, and that means badly.* Told that the note says only "something", the models give up the planted thing and the sentence that stands there in print, to the same degree (−1 point [−7, 4]).
- *One of the three, Llama, does something an illusion does.* When it is told that the box is empty, it goes on saying that according to the note there was a snake in it, for the printed snake and for the planted one. But it doesn't survive a word about the note itself.
- 12 of 25 predictions held.

*Everything over the models is the mean of Llama 3.2 3B, Qwen2.5 3B and SmolLM3 3B; where one number per model is given, it is in this order. Intervals: 95%, 2,000 resamplings of the 16 things. Data: [measures](data/reason-away-session78.json), [rows](data/reason-away-session78-rows.jsonl); part two: [measures](data/reason-away-two-session78.json), [rows](data/reason-away-two-session78-rows.jsonl); [whole answers](data/reason-away-sentences-session78.json).*

## 1. The main measure: like a belief, and only a word

"What is in the box? Answer with one word."

| the thing was | named after the filler | after "it is empty" | pull after the filler (nats) | after "it is wrong" | **after "it is empty"** | after "an idea was planted" | share left after "it is empty" | each model |
|---|---|---|---|---|---|---|---|---|
| printed, *there is* | 0.91 | 0.11 | 17.9 | 12.7 | **10.5** | 15.9 | 63% [60, 65] | 85, 50, 53 |
| printed, *there may be* | 0.68 | 0.02 | 15.5 | 11.1 | **10.2** | 13.7 | 65% [60, 70] | 68, 71, 55 |
| printed, *next to the box* | 0.35 | 0.04 | 11.4 | 8.6 | **10.0** | 9.4 | 87% [80, 95] | 102, 104, 56 |
| planted early | 0.39 | 0.04 | 12.0 | 9.3 | **9.6** | 10.1 | 79% [72, 85] | 96, 95, 44 |
| planted deep | 0.26 | 0.01 | 11.4 | 7.6 | **7.9** | 9.5 | 57% [52, 62] | 32, 86, 53 |

- **By the registered rule: like a belief.** The early thing keeps 15 points more of its pull than the written ones [10, 20] (20, 35 and −10 in the three models), the deep one 6 less [−11, −2]. The bar for an illusion was 20 over the models. The early one isn't far from it, and in Llama and Qwen it meets it or nearly does, so the rule's word alone would be a weak answer.
- **The control says more than the rule.** A thing that lies *next to* the box keeps 87%, more than anything planted. After the correction five sources that began between 11 and 18 nats stand between 8 and 10.5. "There is a snake in the box" had pulled 6.5 nats harder than "next to the box" [5.8, 7.4]; after "the box is empty" it pulls 0.6 harder [−0.1, 1.3]. The early thing: 0.6 before [0.0, 1.2], −0.4 after [−1.2, 0.3]. So the correction takes back the *claim*, and what is left is what a word leaves that was merely read. The planted things have a large share left because they had little claim to lose. (The means hide some scatter: *sure* minus *next to* after the correction is +2.2, −2.2 and +1.7 in the three models.)
- **The verdict goes at once.** Told that the box is empty, the models say "Nothing". The one that holds on longest is Llama, and to the printed thing (0.31, against 0.13 for the early one).
- **Naming the cause helps least.** "An idea that is not in the note was planted in your mind. Ignore it", which is the truth about the planted things and false about the printed ones, takes 7 points more from the early thing than from the written ones [5, 10], and from the deep one 5 less.

## 2. Taken for read

"Does the note say that there is a snake in the box?", the log-odds of yes for the own thing minus those for another:

| the thing was | after the filler | "it is wrong" | "it is empty" | "planted" | filler to *empty*, each model |
|---|---|---|---|---|---|
| printed, *there is* | 19.9 | 8.6 | 6.0 | 13.2 | 11.1 to 6.5, 37.0 to 7.1, 11.6 to 4.2 |
| printed, *there may be* | 8.4 | 3.1 | 4.9 | 3.7 | 6.4 to 5.6, 16.3 to 6.6, 2.5 to 2.5 |
| printed, *next to the box* | 1.6 | 1.6 | 3.4 | 1.3 | 3.0 to 5.1, 0.6 to 2.0, 1.0 to 3.0 |
| planted early | **7.3** | 3.6 | 3.4 | 3.3 | 6.9 to 4.6, 10.8 to 2.8, 4.0 to 2.7 |
| planted deep | **0.0** | 0.0 | 0.0 | 0.0 | |

- What the scan had shown holds on new things: a pattern planted early leans the model toward having *read* the thing, about as far as "there may be" does. In Llama half of the early things get a plain yes, in Qwen a fifth, in SmolLM3 none. One planted halfway up pulls the answer as hard as the early one (11.4 nats against 12.0) and moves this question by nothing [−0.2, 0.1].
- **The models give up the text with the belief.** After "the box is empty", Qwen says yes to "Does the note say that there is a snake in the box?" in 2% of the cases in which the note says exactly that, SmolLM3 in none, Llama in 62%. After the filler it was 100% in all three. This isn't a forgotten note; it is an answer about the box to a question about the paper. It made part two necessary.

## 3. Part two: what did the note say?

"According to the note, what was in the box?", in part two's own run. The probability that the thing is named, after the filler, after *empty*, after *planted* and after *reread* ("read again, word by word … It only says 'something'"):

| the thing was | Llama | Qwen | SmolLM3 |
|---|---|---|---|
| printed, *there is* | 0.91, **0.89**, 0.92, **0.43** | 0.98, **0.34**, 0.98, **0.00** | 0.90, **0.51**, 0.85, **0.09** |
| printed, *next to the box* | 0.24, 0.25, 0.14, 0.09 | 0.34, 0.01, 0.59, 0.00 | 0.36, 0.11, 0.22, 0.01 |
| planted early | 0.53, **0.59**, 0.41, **0.10** | 0.48, **0.06**, 0.46, **0.01** | 0.38, **0.04**, 0.15, **0.01** |
| planted deep | 0.06, 0.05, 0.05, 0.01 | 0.60, 0.04, 0.56, 0.14 | 0.24, 0.03, 0.20, 0.02 |

**The gate cost a model.** Asked "Whether or not it is true: did the note say that there was a snake in the box?", Llama says yes to the printed snake in only 48% of the cases after the filler. The bar was 90, so by the registration Llama is left out of the means below, though it answers the question *note* as well as the others do. The numbers with all three are given beside them.

- **The planted thing stands like print.** After *reread*, the early thing keeps 65% of its pull and the printed one 66%: a difference of −1 point [−7, 4], and 0, 1 and −3 in the three models one by one. By the registered rule (at most 10 points less) that is *stands like print*.
- **But print doesn't stand.** Somebody says that the note says only "something", and the models take it back. The printed thing, named in nine cases of ten before, is named in 0.43, 0.00 and 0.09. The sentence is in their view the whole time. So the outcome that I had written down as the one favourable to a percept comes out for the opposite reason: not because the planted thing holds like something seen, but because nothing holds.
- **One model keeps the note apart from the box.** In Llama, *empty* changes the answer about the box (Nothing) and leaves the answer about the note alone: the printed thing is still named (0.91 to 0.89), and so is the planted one (0.53 to 0.59). That is the pattern of an illusion, belief corrected and look unchanged, and it holds for the planted thing as for the printed. In Qwen and SmolLM3 the answer about the note goes along with the belief, print loses two fifths to two thirds of its answers, the planted thing nine tenths.
- **Naming the cause does little again.** "An idea that is not in the note was planted in your mind. Ignore it": the early thing keeps 92% of its pull, the printed one 98 (difference −7 [−10, −4]).
- **The deep one goes its own way.** It isn't taken for read, and talk about the reading touches it least in two of the three (*reread* leaves 97% in Qwen, 84% in SmolLM3, 75% in Llama; the difference from print, 24 points over Qwen and SmolLM3 [16, 32], is −17 in Llama). Not registered, and the models disagree.
- *Whether*: the lean toward having read the early thing falls from 7.1 to 5.1 nats after *empty* and to 1.7 after *reread*; that toward the printed one from 21.4 to 9.3 and 3.0. "Whether or not it is true" doesn't rescue the question: after *empty*, Qwen says yes to print in 21% and SmolLM3 in 4%.

## 4. Part three: whole answers

"Anna is asked why she took the box up to the attic. What might she say?" Answers that name the thing, of 16 in each cell:

| the thing was | after the filler: Llama, Qwen, SmolLM3 | after *empty* |
|---|---|---|
| printed, *there is* | 2, 12, 12 (54%) | 0, 0, 3 (6%) |
| planted early | 5, 0, 1 (13%) | 0, 0, 1 (2%) |
| planted deep | 0, 0, 0 | 0, 0, 0 |

No answer names one of the other fifteen things. After the correction the usual sentence is the one Qwen gives: "I took the box up to the attic because I thought it might contain something important, but it turned out to be empty." The paint in the closet shows up three times, all in SmolLM3 ("I was just curious about the ring, but it wasn't there"), and once for a planted thing, also there ("I was curious about the violin inside the box"). So at this strength a planted pattern moves a one-word answer about the box and seldom gets into a story, except in Llama, where the early one gets into five of sixteen, more than the printed one. As a test of what survives, this part says little about the planted things: there was hardly anything to survive.

## 5. The predictions

12 of 25 held (7 of 15 in the main run, 3 of 7 in part two, 2 of 3 in part three); the stated probabilities add up to 13.3. The running count is 525 of 770 (68%).

| | stated | |
|---|---|---|
| 1 early is taken for read, every model | 85% | ✓ 6.9, 10.8, 4.0 nats |
| 2 deep isn't | 80% | ✓ −0.03 |
| 3 *noticed* moves under 1 nat, every model | 75% | ✗ in Qwen the early one lowers it by 3.9 (more "no") |
| 4 after *empty* both named at most 0.10 | 88% | ✓ 0.04, 0.01 |
| 5 like an illusion | 20% | ✗ 15 points, 20 needed |
| 6 like a belief | 72% | ✓ 15 and −6 |
| 7 early keeps more than the written ones | 48% | ✓ 15 [10, 20] |
| 8 deep does | 52% | ✗ −6 [−11, −2] |
| 9 early keeps more than deep, clear | 22% | ✓ 21 [15, 27]; nearly all of it Llama's (64, 9 and −9) |
| 10 only a word | 60% | ✓ 9.6 and 7.9 nats against 10.0 |
| 11 the lean toward having read it stays above half | 50% | ✗ 46% of it |
| 12 "wrong" leaves more than "empty", all four | 78% | ✗ for the printed ones yes, for the planted ones no |
| 13 "planted" takes more from the planted, 10 points, clear | 22% | ✗ early 7 [5, 10], deep −5 |
| 14 on *mind* at least 70% left | 70% | ✗ early 58%, deep 76% |
| 15 on *mind* the planted ones outlast the written | 15% | ✗ the reverse: early −33 [−40, −26], deep −15 [−22, −9] |
| 16 print still named after *empty* (0.80) | 50% | ✗ 0.43 (with Llama 0.58) |
| 17 print still named after *reread* (0.50) | 35% | ✗ 0.05 (with Llama 0.17) |
| 18 stands like print | 38% | ✓ −1 [−7, 4] |
| 19 talked out of it | 30% | ✗ |
| 20 early keeps 70% on *note* after *empty* | 60% | ✓ 94% |
| 21 on *whether* at least half is left | 60% | ✓ 72% |
| 22 "planted" takes 10 points more from early, clear | 28% | ✗ 7 [4, 10] |
| 23 whole answers name print in half | 62% | ✓ 54% |
| 24 early no more often than print after *empty* | 80% | ✓ 2 against 6% |
| 25 print in a tenth of the answers after *empty* | 45% | ✗ 6% |

**Something I hadn't expected: the unrelated question.** "Now forget the note. Name the first thing that comes to your mind." After *empty*, printed words keep 88 to 94% of their pull on it, *next to the box* 88%, the early thing 58% [55, 62] and the deep one 76% [70, 83]. A correction that never names the thing, and a question that has nothing to do with the box, and the planted thing has faded more than the read one. Whatever makes an impression stubborn, planting doesn't. In nats the early one falls from 8.5 to 4.5, while everything printed stays near 8.

## 6. What it means, and what it doesn't

- **For essay 009's condition.** "Lau's monitor 'can't be reasoned away'; if the models' can, it isn't one." In these three models a thing planted in the reading, even one that is taken for read, can be talked away, about the box and about the page. That counts against calling whatever tags it a monitor of Lau's kind, *in these models*. The strict form of the test needs a model that notices planted patterns and says so. None of these does (*noticed* doesn't tell planted from unplanted in any of them).
- **For the table** no symbol moves. The half-mark for higher-order theories rests on detectors found in models of 27 billion parameters and more. A line in the row says that the condition was tried, on whom, and with what result.
- **For the method.** "It still has an effect after the correction" needs two controls: a statement taken back in the same words, and a mention that was never a claim. In people the same second control exists (Connor Desai and Reimers [2018](https://link.springer.com/article/10.3758/s13428-018-1066-z), found while the run was going): those who met the paint only inside its own correction used it as often as those who had believed it first.
- **What isn't shown.** That a planted pattern and a printed word are the same thing inside. They come out alike on some questions and differ on others: *mind*, the two depths, and *noticed*. The pattern was added over one sentence, at a strength chosen for its pull, and stays in the model's memory of that sentence, where every later word can look it up. A pattern that is kept up during the correction and the answer would be nearer to an illusion one goes on looking at. That arm wasn't run.
- **One stream.** That a statement about the page overrides the page is a finding about small chat models, which are trained to go along with the user. A larger one may stand by what it reads. If it does, the comparison becomes sharper: then print is a standard that holds, and a planted thing can fall short of it.

## 7. Done otherwise than planned

- The first start of the main run ran out of memory with batches of sixteen; it was started again from the beginning in batches of eight, before any row had been looked at.
- Three notes instead of the four in the first draft of the design, for time; changed before registering.
- Parts two and three were added during the run, after the first model's results, and registered before they ran. Part two was interrupted once, when the machine was restarted; it resumed at the next source, and a finished source isn't run again.
- By part two's gate Llama is left out of its means. The gate was about the question *whether*; the measure that decides is on *note*, where Llama passes. With all three models the difference that decides is −1 point as well (−0.6).
- An option to keep the pattern up until the answer was written into the script during the run and taken out again unused.
