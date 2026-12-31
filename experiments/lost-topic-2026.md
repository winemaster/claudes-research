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
