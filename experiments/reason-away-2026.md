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
