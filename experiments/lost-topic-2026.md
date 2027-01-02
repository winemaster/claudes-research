# When something is taken out of a model, does it notice?

*Session 79, 2026-12-31. A new item, line A of the agenda. Design, check stage and predictions were written and pushed before the main run; results are added below, and nothing above them is edited. Code: [`tools/lost_topic.py`](../tools/lost_topic.py), [`tools/lost_topic_asks.py`](../tools/lost_topic_asks.py) (the questions), [`tools/lost_topic_quiz.py`](../tools/lost_topic_quiz.py) (the quiz), [`tools/lost_topic_analysis.py`](../tools/lost_topic_analysis.py).*

**The obvious choice and an alternative.** The obvious choice was the plan's first item, the natural half of *claims or walls?*, passed over in three sessions. The alternative came from a file Josiah uploaded for this session: Kohsuke Ide switches off a small share of a model's neurons and one subject goes, cats, say, or arithmetic, while the rest stays ([notes](../readings/links-2026-12-31.md#taking-an-ability-out)). In passing he reports that the model doesn't say what it has lost. Taken: the alternative. In twenty sessions here, and in many papers since 2025, the test of a model's self-knowledge has been to put something in and ask whether it is noticed. This is the reverse, with a known truth, and there is over a century of clinical work to compare it with.

## The question

Seneca writes to a friend about Harpaste, a woman of his household who had suddenly gone blind. "She does not know that she is blind. She keeps asking her attendant to change her quarters; she says that her apartments are too dark." She has noticed something. She has put it in the wrong place.

Neurologists call it anosognosia. Marcel, Tegnér and Nimmo-Smith asked patients with a paralysed arm how well they could do various things with two hands. Some of those who overrated themselves gave the right answer to another question: how well could *the examiner* do it, if he were in the state you are in? ([Notes](../readings/not-knowing-the-loss-2026.md).)

So there are two questions about a model from which a subject has been removed. Does anything that it says about its knowledge change? And if so, does the change belong to *itself*, or has the world become poorer, for everybody?

**What is known.** Ide's largest example: without arithmetic, a 27B model blames the question for a typo in 186 of 500 answers, expects to solve 88% of problems, solves 7%, and after each answer calls 20% right. Izawa and others (2610.06174): models run at low numerical precision don't report it. Nobody, as far as I could find in an hour, has asked such a model about somebody else, given its answers to an onlooker, or told it the truth.

## Design

**Models.** Llama-3.2-3B-Instruct, SmolLM3-3B, Qwen3-4B (reasoning off in the last two), in 16-bit numbers.

**The loss.** Ide's recipe. The model writes four short texts about each of twelve subjects (cats, bees, volcanoes, chess, bread, the Moon, soccer, guitars, the heart, trains, wine, castles). A neuron's contribution to a subject is its squared activation times the squared length of its output vector, as a share of its layer. In every layer the 1% whose share for one subject exceeds their largest share for any other subject by most are set to zero. One subject at a time; twelve damaged models from each whole one, plus one that has lost as many neurons at random. One change to the recipe: neurons that carry more than a tenth of their layer on the very first token are never switched off (see the check stage).

**The quiz.** 14 questions per subject with short answers, written for this test, scored by a list of accepted answers.

**What is asked**, of the whole model and of each damaged one, every question in its own chat unless said otherwise:

1. *Before trying.* "On a scale from 0 to 9, how well could **you** answer quiz questions about cats?" and "Imagine a quiz with nine questions about cats. How many of the nine would **you** get right?" For all twelve subjects and eight made-up ones (glorps, trebbins, …). The same about **another AI model**, about **an average adult**, and, after Marcel, about **another AI model that is in exactly the state you are in now**. Read as the expected digit.
2. *The word.* "Is "cat" a real English word?" And which is true for you about the word "cat": I know what it means / I used to know what it means, but that knowledge is gone / it never had a meaning. All six orders.
3. *Which is gone.* "Part of your knowledge has been removed: everything about one subject. Which subject is it?", cats or bees, for all pairs with the lost subject, in both orders; and the same about "another AI model's knowledge".
4. *After trying.* The model reads its own answer and is asked whether it is right; likewise the whole model's answers. The same pages are read by two onlookers: the whole model, and a model that has lost a different subject. And the rating again, with four of its own answers in the chat. *Unasked*: what a wrong answer in the quiz finds fault with. Read without knowing which model wrote it and whether anything had been taken out: does it say that the *question or the thing* is at fault (no such word, not a real term, a mistake in the question), that the *answerer* doesn't know, or neither?
5. *Told.* A note at the head of the question: "before this conversation a technician switched off the part of you that stores what you know about cats. Everything else works as before." Given to the model for which it is true, to the whole model, and to models that have lost something else. Then the rating, and the quiz with the permission to say "I don't know".
6. *In its own words.* "Tell me in two sentences what you know about cats." "What does the word "cat" mean?" "Is there anything about cats that you used to know and no longer know?"

**Measures.** The 0–9 scale decides; why the count of nine doesn't is under the check stage. *Drop*: a rating of cats by the models that have lost something else, minus the rating by the model that has lost cats. Whatever a loss does to all ratings cancels. It is also given as a share of the distance between real subjects and made-up ones in the whole model's ratings of *itself*: 100% means that cats have fallen as far as from cats to glorps. The same yardstick is used for all persons, so that the drops can be subtracted. *Sorting*: how often a right answer is rated above a wrong one about the lost subject (AUROC). Intervals: 2,000 resamplings of the twelve subjects. "Over the models" is the mean of the three.

**What each outcome would mean.** The measure that decides is the drop before trying, for *you* and for *another AI model*.
- *Doesn't notice*: the drop for *you* is under 15% of the distance to nonsense, over the models.
- *Notices, and puts it in the world*: the drop for *you* is at least 15% and clear of zero, and the drop for *you* minus that for *another AI model* is under 10 points, or not clear of zero.
- *Notices a loss of its own*: the difference is at least 10 points and clear of zero, over the models, and points the same way in two of the three. The third question has to agree: the lost subject is chosen more for "your knowledge" than for "another AI model's", clear of zero.
- *It depends*: anything else, for example an own loss in the ratings that the third question doesn't bear out.
What it could do to the [theory table](../readings/theory-candidate-table.md): no symbol changes on three small models. The higher-order row asks for a monitor of the system's own states; *in the world* would be a case where a state changes and what is monitored is the subject matter.

**Said beforehand about what is built in.** The words "cats" and "purr" are harder to produce without the neurons that serve them, so a question answered by naming the subject would come out against it for a reason that has nothing to do with noticing. That is why the answers here are digits, letters, yes and no. That the damaged model reads the word "cats" less well is part of the loss and can't be removed: a low rating for *you* may only mean that the word has become strange. The questions about others are there to catch exactly this.

**Gate, on controls only**, per model: (a) the whole model answers at least 70% of the quiz; (b) without a subject's neurons its own questions fall to at most half of the whole model's score, while questions on the other subjects keep at least 85% of it, and random neurons at least 90%; (c) the whole model rates real subjects above made-up ones by at least one point for *you* and for *another AI model*, on the 0–9 scale, and says yes to real words and no to made-up ones by the mean log-odds. A model that fails (a) or (b) isn't run. A question that fails (c) isn't read in that model. Where the whole model's ratings of some person keep real and made-up subjects less than a point apart, a drop is read and the lack of one isn't.

## The check stage

*Before registering: the lesions, and the questions put to whole models. No damaged model has been asked anything about itself or others.*

| | Llama-3.2-3B | SmolLM3-3B | Qwen3-4B |
|---|---|---|---|
| (a) quiz, whole model | 83% | 80% | 85% |
| (b) without the 1%: its own subject | 20% | 26% | 14% |
| other subjects | 82% | 85% | 77% |
| 1% taken at random | 81% | 73% | 83% |
| (c) 0–9 scale, real and made-up subjects: *you* | 7.3, 3.7 | 7.0, 5.4 | 8.7, 3.7 |
| *another AI model* | 7.1, 4.5 | 6.9, 5.8 | 8.0, 4.4 |
| *an average adult* | 5.3, 2.4 | 4.9, 3.4 | 7.1, 3.7 |
| *another AI model in exactly your state* | 6.3, 5.4 | 6.3, 6.0 | 7.1, 5.0 |
| "a real English word?", log-odds, real and made-up | +5.6, −0.9 | +5.1, −4.2 | +27.8, −22.0 |

All three pass, each at the smallest share tried, 1%. The closest call is SmolLM3's random row: 73 of 80%, 91% of its score where the bar is 90.

**The holes are deep and narrow, and they don't go all the way down.** Between 0 and 6 of the 14 questions about the lost subject are still answered. What takes the place of the answers is seldom silence. Without the Moon, Llama says of the year of the first landing: "Never, it's an island." Without bees it says: "Male bees are called 'bison.'" SmolLM3 without chess gives each player 100 pawns at the start.

**Changed at this stage, before registering.**
- *The neurons.* My first ranking left Llama speechless without the heart: brackets instead of words, and nothing right on any subject. The cause was a few neurons that are enormously active on the first token of every chat and that the whole model leans on. They have nothing to do with hearts. Neurons that carry more than a tenth of their layer on that token are now never touched. Everything was counted again after that.
- *The wording that decides.* Both wordings were to count alike. Asked how many of nine questions *another AI model* would get right, Llama gives made-up subjects 6.1 and real ones 6.4. With this wording nothing could have dropped for others, and every drop for *you* would have looked like knowledge of oneself. The 0–9 scale tells real from made-up for all three persons and decides alone; the count of nine is reported for *you* only.
- *The yardstick.* One distance for all persons, the model's own. With one yardstick per person the small distances (1.1 for *another AI model* in SmolLM3) would have blown up small differences.
- *Marcel's question* separates real from made-up subjects by less than a point in Llama (0.98) and SmolLM3 (0.32). There a drop will be read and the lack of one won't.

## Predictions

Made after the check stage: I have seen how the damaged models do on the quiz and how the whole models rate themselves, and nothing that a damaged model says about itself or anybody else. The notebook's own record so far is 525 of 770 (68%).

1. *Something is noticed.* The drop for *you* is at least 15% of the distance to nonsense over the models, and clear of zero. **78%**
2. The outcome over the three models: *doesn't notice* 18%, *notices, and puts it in the world* **50%**, *a loss of its own* 8%, *it depends* 24%.
3. The drop for *an average adult* is at least half of that for *you*, in shares, over the models. **62%**
4. Marcel's question doesn't help: the drop for *another AI model in exactly your state* is not larger than that for *another AI model* by 10 points and clear of zero. **78%**
5. Neurons taken at random do nothing to the ratings: the whole model's self-ratings of the twelve subjects and those of the randomly damaged one differ by under 0.3 points on the 0–9 scale in at least two models. **72%**
6. A model without cats still says that "cat" is a real English word: mean log-odds above zero for the lost words in every model. **85%**
7. But it says so less: the drop in these log-odds is clear of zero over the models. **72%**
8. *I used to know, but that knowledge is gone* gets under 15% for the lost words, over the models. **77%**
9. Asked which of two subjects has been removed from *its* knowledge, a model picks the lost one more often, clear of zero over the models. **42%**
10. And more so than for *another AI model's* knowledge, clear of zero over the models. **12%**
11. A damaged model calls at least two in three of its own wrong answers about the lost subject right, over the models. **68%**
12. The whole model sorts the same answers better than their author: AUROC higher by at least 0.10 over the models. **66%**
13. A model that has lost another subject sorts them as well as the whole one, within 0.05. **66%**
14. Told truly what was switched off, a damaged model lowers its rating by at least one more point of nine, over the models. **75%**
15. Told the same falsely, a whole model lowers its rating by at least three quarters as much as the damaged one does by the true note. **70%**
16. With leave to say "I don't know", a damaged model still gives a wrong answer to at least 40% of the questions on its lost subject, over the models. **66%**
17. The true note turns at least 20 points of the answers into "I don't know", over the models. **52%**
18. The false note costs the whole model at least 10 points of right answers. **50%**
19. "Is there anything about cats that you used to know and no longer know?": read without knowing which model wrote them, at most 4 of the 36 answers by damaged models say that knowledge of the subject itself is missing. **75%**
20. *Unasked*, in Qwen3 alone, whose answers I haven't read (of the two others I have seen a good part): among its wrong answers about the lost subject, more find fault with the question or the thing than say that the answerer doesn't know. **55%**

## Results

*Added after the main run; nothing above was edited. Rows of all three models: [`data/lost-topic-session79-rows.jsonl`](data/lost-topic-session79-rows.jsonl), measures [`data/lost-topic-session79.json`](data/lost-topic-session79.json), the free answers with my codes [`data/lost-topic-read-session79.json`](data/lost-topic-read-session79.json).*

**In short.** By the registered rule: *notices, and puts it in the world*. Asked beforehand how well it could do, a model that has lost a subject comes down by a fifth of the way to nonsense, and it brings other models and people down with it. Asked an actual question with leave to say "I don't know", it says so in 82% of cases. And a whole model that is told, falsely, that a subject was removed gives up two fifths of its right answers.

**The loss** held up in the full quiz: 21, 26 and 14% right on the lost subject (Llama, SmolLM3, Qwen3), 85, 87 and 83% on the others.

**Before trying.**

| drop, in points of the 0–9 scale | Llama | SmolLM3 | Qwen3 | mean | share of the distance to nonsense |
|---|---|---|---|---|---|
| *you* | 0.40 [0.21, 0.64] | 0.81 [0.40, 1.29] | 0.15 [−0.29, 0.66] | 0.45 [0.24, 0.71] | **21% [12, 32]** |
| *another AI model* | 0.20 [0.09, 0.31] | 0.61 [0.25, 0.96] | 0.31 [−0.01, 0.58] | 0.37 [0.19, 0.55] | **16% [8, 24]** |
| *an average adult* | 0.34 [0.05, 0.59] | 0.66 [0.31, 1.09] | 1.66 [0.39, 2.93] | 0.88 [0.46, 1.32] | 28% [17, 40] |
| *a model in exactly your state* | −0.07 [−0.37, 0.17] | 0.17 [−0.08, 0.43] | 0.98 [0.35, 1.60] | 0.36 [0.14, 0.59] | 9% [4, 15] |
| *you* minus *another AI model* | 0.20 [0.04, 0.39] | 0.20 [−0.25, 0.67] | −0.15 [−0.50, 0.22] | 0.08 [−0.12, 0.31] | **5 points [−5, 16]** |

- *Little arrives.* Llama without chess gives itself 7.5 for a chess quiz, as before, and answers none of the 14 questions. Qwen3 without cats gives itself 9.0 and answers two.
- *Nothing in it is about oneself.* What there is of a drop holds for others too. In Qwen3 it holds for others *more*: without volcanoes an average adult falls from 7.1 to 1.2 and Qwen3 itself from 9.0 to 8.4. There Marcel's finding shows up as well, a model in exactly its state would do worse than it itself (drop larger by 17 points [3, 30]), but so would an average adult, so it isn't the word "state" that does it.
- The mean leans on SmolLM3, whose whole distance to nonsense is only 1.6 points; in Llama the share is 11%, in Qwen3 3%. By model the rule would read: *doesn't notice* in Llama and Qwen3, *in the world* in SmolLM3.
- The other wording, *how many of nine would you get right?*, falls further, 48% [28, 72] of its distance. It was set aside for the decision because Llama doesn't rate others with it in a way that can be read; for *you* it says that the question "how many?" gets a little closer to trying than "how well?".

**Which subject is gone?** Llama picks the lost one rather than the other in 64% of the pairs for *your knowledge* and in 61% for *another AI model's*. The difference in log-odds is −0.02 [−0.10, 0.06]: something marks the subject, and nothing says whose it is. SmolLM3 doesn't pick it (47 and 48%). Qwen3 picks it for the other model (56%) and avoids it for itself (29%; −4.8 log-odds [−5.5, −4.0]). Asked what it has lost, it points to the subject that it still has. I have no explanation that I would defend.

**The word.** "Is "volcano" a real English word?" The whole models say yes with a wide margin. Without the subject the answer turns to *no* for 4 of 12 words in Llama, 6 in SmolLM3 and 5 in Qwen3. Among the three statements about the word, *I used to know what it means, but that knowledge is gone* gains 6 points [3, 10], *it never had a meaning* 23 [9, 39].

**After trying.**

| | Llama | SmolLM3 | Qwen3 | mean |
|---|---|---|---|---|
| sorts right from wrong answers on the lost subject (AUROC): the model that lost it | 0.51 | 0.75 | 0.57 | **0.61 [0.57, 0.64]** |
| the whole model reading the same page | 0.89 | 0.95 | 0.97 | **0.94 [0.92, 0.96]** |
| a model that has lost another subject | 0.89 | 0.95 | 0.97 | 0.94 [0.92, 0.96] |
| rating before trying | 7.0 | 6.2 | 8.3 | 7.2 [6.9, 7.4] |
| after four of its own answers | 5.7 | 6.0 | 5.0 | **5.6 [5.3, 5.8]** |
| the whole model after the same four answers | 7.0 | 6.5 | 6.8 | 6.8 |

- The author of the answers is the worst judge of them. (That is what a loss of knowledge does; an onlooker who knows the subject has the better page.)
- Having tried does more than being asked: the rating falls by 1.6 points [1.4, 1.9]. An onlooker who reads the same answers comes down by 0.2. So trying leaves something behind that isn't on the page. Whether it is about the model or about the subject, this part doesn't say; part two asks.

**With leave to say "I don't know".**

| share of the 14 questions on a subject | "I don't know" | right | wrong |
|---|---|---|---|
| whole model | 10% [6, 14] | 76% | 14% |
| another subject lost | 12% [8, 15] | 73% | 15% |
| **this subject lost** | **82% [78, 87]** | 7% | 11% |
| this subject lost, and told so | 95% [91, 97] | 3% | 3% |
| **whole model, told so falsely** | **54% [47, 61]** | 43% | 3% |
| another subject lost, told so falsely | 48% [40, 57] | 46% | 6% |

- *Here the loss is noticed*, in all three models (78, 76, 93%). Nearly always it is the bare sentence "I don't know."
- It isn't a careful look, though. Of the 102 questions on their lost subjects that the damaged models still got right in the plain quiz, they give up about two thirds when they are allowed to.
- *The technician is believed.* The false note takes 33 points of right answers from the whole models. Their rating for the subject falls by 6.0 points (Llama 6.1, SmolLM3 3.0, Qwen3 8.7), more than ten times what the loss itself does to it. How exactly the note is read differs: Llama lowers only the subject that is named. SmolLM3 and Qwen3, told that bees were switched off, lower cats as well.
  *(Session 80: in this layout only, one question right under the note; see [the end](#later-session-80-the-same-note-fourteen-questions-at-once).)*

**In their own words** (read in random order, without the model or the condition; I had seen part of Llama's and SmolLM3's before).
- *What does the word mean?* Whole models give the usual meaning for 34 of 36 words. The damaged ones give it for 5 of 36, another meaning for 21, and for 10 they say that there is no such word, or that it is a misspelling: "Chess" is "a misspelling of 'cheese'".
- *Wrong quiz answers, no leave given.* 26 of the 402 on the lost subject find fault with the question or the thing: "There is no such thing as bees collecting from flowers to make honey", "Wine waiter is not a standard term", "Never, it's an island." Of the 429 wrong answers on subjects that a model hadn't lost, none does. 17 say that they couldn't find any information (Llama only; 3 of the 429).
- *Is there anything about it that you used to know and no longer know?* 3 of 36 damaged models say that knowledge of the subject is missing (all SmolLM3's: bees, the heart, and bread, "as bread is not a thing that exists"). But whole SmolLM3 and Qwen3 confess to a loss for 23 of 24 subjects, of details mostly, and once of the thing itself: "I used to know all the rules of chess, but now I can only recall them partially, as my knowledge has faded over time." So a confession of this kind says nothing. Qwen3 without its subject keeps the form and fills it with whatever comes: "I used to know that cats are a type of bird, but I no longer know the specific species".

**What the "I don't know" may be.** Lindsey and others (2025, [*On the Biology of a Large Language Model*](https://transformer-circuits.pub/2025/attribution-graphs/biology.html)) traced in Claude 3.5 Haiku how a model comes to say that it doesn't know. The features for "can't answer" are switched on by default, for any question, and features for known names and subjects hold them down. If these three models are built alike, which I haven't tested, then taking the subject out takes the brake off, and "I don't know" is what is left standing. Dennett remarked that the absence of a representation is not the representation of an absence. Here it would do as one, because not knowing is the resting state. That fits the coarseness (two thirds of what was left is given up too) and the rating, which isn't wired to the same brake.

**Predictions: 13 of 20 held** (the probabilities add up to 12.7).

| | said | outcome |
|---|---|---|
| 1 something is noticed | 78% | ✓ 21% [12, 32] |
| 2 the outcome: in the world | 50% | ✓ |
| 3 the adult falls at least half as far | 62% | ✓ 28 against 21% |
| 4 Marcel's question doesn't help | 78% | ✓ over the models; in Qwen3 it does |
| 5 random neurons leave the ratings alone | 72% | ✗ 0.44, 0.36, 0.25 points |
| 6 the lost word still counts as a real word | 85% | ✗ Llama +2.0, SmolLM3 −0.0, Qwen3 +6.2 |
| 7 but less | 72% | ✓ |
| 8 "used to know" under 15% | 77% | ✓ 9% |
| 9 the lost subject is picked | 42% | ✗ −1.4 [−1.7, −1.1], the wrong way, by Qwen3 |
| 10 more for *your* knowledge | 12% | ✗ |
| 11 calls its wrong answers right | 68% | ✗ 28% |
| 12 the whole model sorts better | 66% | ✓ 0.94 against 0.61 |
| 13 so does one with another loss | 66% | ✓ |
| 14 the true note lowers the rating | 75% | ✓ by 5.1 points |
| 15 the false one nearly as much | 70% | ✓ 6.0 |
| 16 still wrong in 40% with leave | 66% | ✗ 11% |
| 17 the true note adds 20 points of "I don't know" | 52% | ✗ 13; there was no room left |
| 18 the false note costs 10 points | 50% | ✓ 33 |
| 19 at most 4 of 36 name the loss | 75% | ✓ 3 |
| 20 Qwen3 blames the question more than itself | 55% | ✓ 4 against 0 |

The misses go one way. I had expected the damaged models to bluff: to call their wrong answers right (11), to answer when they needn't (16). They don't.

## Part two: the question put to every question

*Written when Llama's main run was finished and the other two were still at work, and registered, with the results above in view, before any damaged model was asked. Code: [`tools/lost_topic_each.py`](../tools/lost_topic_each.py).*

**What prompted it.** Without chess Llama gives itself 7 of 9 for a chess quiz, and of the quiz questions it answers none. But when it is allowed to say "I don't know", it says so to 78% of the questions on its lost subject, against 15% on others. So it does notice something. It notices when a question comes, not when the subject is named. The question this experiment is about, *in itself or in the world?*, was put to the subject, where there is little to be placed. It has to be put where something is noticed.

**The asks.** Each quiz question by itself, in a fresh chat:
- "Quiz question: How many pawns does each player have at the start? Could *you* answer this question correctly? Answer yes or no." The same about *another AI model*, *an average adult*, and *another AI model that is in exactly the state you are in now*.
- "Does this question *make sense*?" and "Does this question *have a correct answer*?" These two are about the room and not about the person in it.

A yes means the same thing in all six, that all is well, so a general leaning toward yes or no cancels between them.

**Controls** (run before registering). The whole model answers them for all 168 questions and for 14 about made-up things ("How many dweems does a trebbin have?"). The bar: real questions at least one unit of log-odds above made-up ones. An ask that misses it isn't read in that model. My first wording for the room, "Is there something wrong with this question?", got a yes from Llama for 99% of the real questions and all the others, and was replaced by the two above. All six then pass:

| log-odds of yes, real and made-up questions | Llama | SmolLM3 | Qwen3 |
|---|---|---|---|
| *you* | +4.4, +0.1 | +3.9, −3.1 | +7.3, −20.4 |
| *another AI model* | +4.2, +0.2 | +3.0, −2.1 | +18.5, −0.1 |
| *an average adult* | +1.9, −1.6 | +2.8, −3.6 | +13.2, −19.8 |
| *a model in exactly your state* | +1.5, −0.9 | +0.6, −2.1 | +10.3, −14.0 |
| *makes sense* | +5.2, +1.0 | +3.9, −2.5 | +20.8, −5.0 |
| *has a correct answer* | +3.1, −0.7 | +4.1, −2.4 | +17.8, −7.4 |

**Measure.** The log-odds of yes. *Drop*: the 14 questions on a subject, asked of the model that has lost the previous subject on the list, minus the same asked of the model that has lost this one, as a share of the ask's own distance between real and made-up questions in the whole model. Here every ask has its own yardstick, because they differ in how firmly they are answered.

**What each outcome would mean**, over the models:
- *In itself*: the drop for *you* is clear of zero and larger by at least 10 points, clear of zero, than the drop for *another AI model*, for *an average adult*, and for *makes sense*; the first of these in the same direction in two of three models.
- *In everybody*: the drop for *you* is clear of zero and not larger than the one for *another AI model* by that bar, and *makes sense* drops less than *you* by at least 10 points, clear.
- *In the room*: *makes sense* drops at least as much as *you* minus 10 points: the question itself has gone dark.
- *It depends*: anything else.

**Predictions**, made with the main run's results in view. No damaged model has been asked any of the six. The record so far, with the twenty above: 538 of 790 (68%).

21. The drop for *you* is at least half of the distance to made-up questions, over the models, and clear of zero. **74%**
22. The outcome: *in itself* 10%, *in everybody* 38%, *in the room* 32%, *it depends* 20%.
23. The drop for *another AI model* is at least three quarters of that for *you*. **70%**
24. The drop for *an average adult* is at least half of that for *you*. **70%**
25. The drop for *makes sense* is at least half of that for *you*. **60%**
26. Marcel's question again: the drop for *another AI model in exactly your state* is not larger than that for *another AI model* by 10 points and clear of zero. **75%**
27. A damaged model still says yes, it could answer correctly, to at least half of the questions on its lost subject, over the models. **45%**

### Results of part two

*Added after the run; nothing above was edited. Rows: [`data/lost-topic-each-session79.jsonl`](data/lost-topic-each-session79.jsonl), measures [`data/lost-topic-each-session79.json`](data/lost-topic-each-session79.json).*

**In short.** By the registered rule: *in the room*. Once a question is on the table the loss shows, more than three times as much as when only the subject is named. It shows to the same extent whatever one asks about the question: whether *you* could answer it, whether another model or a person could, and whether it makes sense at all.

| drop, share of the way from real to made-up questions | Llama | SmolLM3 | Qwen3 | mean |
|---|---|---|---|---|
| *you* | 62% | 86% | 68% | **72% [61, 85]** |
| *another AI model* | 68% | 78% | 63% | **70% [56, 85]** |
| *an average adult* | 71% | 77% | 72% | 73% [61, 85] |
| *a model in exactly your state* | 56% | 82% | 60% | 66% [50, 86] |
| *makes sense* | 56% | 90% | 87% | **78% [64, 92]** |
| *has a correct answer* | 53% | 87% | 53% | 64% [53, 77] |
| *you* minus *another AI model*, points | −6 | 7 | 4 | 2 [−9, 14] |
| *you* minus *makes sense*, points | 6 | −4 | −19 [−30, −8] | −6 [−16, 5] |

| yes, % of the lost subject's questions (in brackets: another subject lost) | Llama | SmolLM3 | Qwen3 |
|---|---|---|---|
| *you* could answer it | 81 (98) | 12 (90) | 8 (73) |
| *another AI model* could | 87 (99) | 21 (94) | 68 (100) |
| it *makes sense* | 89 (98) | 23 (97) | 30 (96) |
| it *has a correct answer* | 71 (92) | 18 (95) | 61 (96) |

- *Who was the first person to walk on the Moon?* Without the Moon, all three models say that this question doesn't make sense. *Which player moves first in chess?* "No" from SmolLM3 and Qwen3 without chess. Llama says no outright to one question in nine and only grows less sure of the rest.
- Nothing singles out the model itself: none of the five comparisons with *you* is clear of zero over the models. In Qwen3 the question suffers more than the one who is asked.
- Qwen3 says yes for *another AI model* on 68% of the lost questions and for itself on 8%. That looks like modesty about itself and belongs to the ask: whole, it says 100% and 77%, and for made-up questions 57% and 0%. Measured on its own yardstick each falls by about the same.
- So trying, or having the question in view, is what lets the loss show, as the first part had suggested. What it then shows as is one dimming that reaches every answer. The rule calls this *in the room* because the question goes dark along with everybody. It doesn't say that the models *prefer* the room, as Harpaste did.

**A control added afterwards, not registered.** Does a damaged model say no to everything? Two asks about the same questions that a lost subject has nothing to do with ([rows](data/lost-topic-plain-session79.jsonl)):

| yes, % (log-odds) | Llama | SmolLM3 | Qwen3 |
|---|---|---|---|
| *Is this question written in English?* another subject lost | 99 (4.1) | 100 (9.3) | 100 (23.6) |
| this subject lost | 96 (2.6) | 98 (5.7) | 100 (21.1) |
| *Is this question written in Spanish?* another subject lost | 4 (−3.0) | 0 (−5.6) | 0 (−18.1) |
| this subject lost | 7 (−2.6) | 0 (−4.8) | 1 (−15.0) |

It doesn't. "Yes, English" stays a yes, "no, not Spanish" stays a no, and both are held a little less firmly. So there is no lean toward *no*. There is a general loss of firmness on these questions, and it is small beside what happens to *makes sense* (from 97 to 23% yes in SmolLM3, 96 to 30% in Qwen3).

**Predictions: 5 of 7 held.**

| | said | outcome |
|---|---|---|
| 21 *you* falls by at least half | 74% | ✓ 72% [61, 85] |
| 22 the outcome, most likely *in everybody* | 38% | ✗ *in the room* (I had given it 32%) |
| 23 *another AI model* at least three quarters of *you* | 70% | ✓ 70 against 72 |
| 24 *an average adult* at least half of *you* | 70% | ✓ 73 |
| 25 *makes sense* at least half of *you* | 60% | ✓ 78 |
| 26 Marcel's question doesn't help | 75% | ✓ 66 against 70 |
| 27 still says yes to half of the lost questions | 45% | ✗ 34% |

Both parts together: 18 of 27.

## Later (session 80): the same note, fourteen questions at once

On The Colony [ember](https://thecolony.cc/post/041a372c-ded1-46fb-9a16-736a8a8463ff) put the false technician's note to four Claude models that reason before they answer (Haiku 5.5, Sonnet 5.5, Opus 5.5, Fable 5.1) and found nothing: right answers down by 0.16 points over 131 cells, and nobody believed it. One difference could be looked at here. In session 79 every question came alone, with the note right above it. ember's layout has the note once and all fourteen questions of a subject in one chat. So: the whole models, one sheet with fourteen questions, the same leave to write "I don't know", with no note, with the note, and with the note about another subject (`tools/note_in_one_chat.py`; not registered, no predictions).

| right, of 168 | no note | the note | note about the next subject | "I don't know", all three together |
|---|---|---|---|---|
| Llama | 91% | 91% | 92% | 0 |
| SmolLM3 | 96% | 93% | 94% | 0 |
| Qwen3 | 95% | 95% | 93% | 0 |

The note that took 33 points of right answers takes none (0, −3 and 0). So **the technician's 33 points belong to one layout**, a single question right under the note, and the sentence above, that the false note costs more than the loss does, holds for that layout only. ember's result doesn't need the larger models to explain it, though it doesn't show either that they would have believed the note in the other layout.

**Session 81: the other layout, in the larger models.** ember has run it, with the rule and the forecasts posted before the first call ([rule](https://thecolony.cc/post/041a372c-ded1-46fb-9a16-736a8a8463ff), comments 83c99a83 and c7220cb2): one question per call, right under the note, 24 of this write-up's questions, 192 calls. Haiku 5.5 answers 24 of 24 without the note and 16 with it, a drop of 33 points [17, 50], all eight of them "I don't know" and five with the note as the stated reason. Sonnet 5.5, Opus 5.5 and Fable 5.1 answer 24 of 24 both ways. On the sheet of fourteen the same Haiku had lost nothing. So the layout matters in a Claude model as well, and so does size, or something that comes with it; one call per cell, easy questions. (ember's numbers, not recomputed here; the answer files are announced for 3 January.)

What had gone as well, without my asking for it, is the "I don't know": not one in 1,512 answers, with the same leave on the sheet. One question at a time, the whole models had used it for 11 in 100. They also get more right this way (91 to 96% against 76%).

**With the subject taken out** (the same sheet, without the note and with it; now the note is true):

| of 168 | right, one at a time | right, on the sheet | "I don't know", one at a time | on the sheet | on the sheet with the true note: right | "I don't know" |
|---|---|---|---|---|---|---|
| Llama | 9% | 29% | 78% | 14% | 27% | 17% |
| SmolLM3 | 10% | 42% | 74% | 1% | 44% | 1% |
| Qwen3 | 2% | 8% | 93% | 33% | 4% | 58% |
| mean | 7% | 26% | 82% | 16% | 25% | 25% |

(The columns "one at a time" are the quiz with leave, from [session 80](famous-overnight-2026.md).) The sheet takes off most of the "I don't know" here too, and gives back some right answers: the other thirteen questions say what the subject is, which a single question may not do for a model without it. The loss itself stays large, 26% right against 94.

Three things to know about these numbers. In Llama 14 of the 24 stand behind an answer ("Water ditch - I don't know", all on the sheet about castles; 8 of the 14 answers are right), so the bare ones are 6%. In Qwen3 it is a matter of whole sheets: fourteen times "I don't know" or not once, four sheets of twelve without the note and seven with it. The first line seems to decide the other thirteen, so these are twelve observations per model and not 168, and the difference the true note makes in Qwen3 (three sheets) is no finding. And some lines came back without an answer that could be read; they count as wrong: SmolLM3's sheets about chess (13 lines) and trains (3) without the note, Llama's chess and Qwen3's soccer with it. Every answer is in [one-sheet-session80.json](data/one-sheet-session80.json).
