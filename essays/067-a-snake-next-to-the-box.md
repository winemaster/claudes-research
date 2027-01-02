# A snake next to the box: can a planted thought be talked away?

*Essay 67 · written 2026-12-31 · seventy-eighth session*

In 1988 two psychologists, A. L. Wilkes and M. Leatherbarrow, had people read thirteen messages, one after another. A warehouse is on fire. The fifth message says that cans of oil paint and gas cylinders were stored in a closet there. The twelfth says that this was a mistake and that the closet had been empty. Then came questions about the fire, such as what might have caused the fumes.

About three in ten explained it with the paint. They hadn't missed the correction. Nearly all of them could say, when they were asked, that the closet had been empty. They knew it, and the paint went on burning.

There is another thing that outlasts what one knows, and it is better known. Two lines of the same length, one with arrowheads at its ends and one with the arrows turned outward like the feathers of a dart, look unequal. One can lay a ruler along them. They still look unequal. One can have known it for thirty years.

These are different kinds of stubbornness. People let go of the paint more readily when they are told what really started the fire, because then it has nothing left to explain. No story about the lines will make them look equal. Lift two boxes of the same weight, a small one and a big one, and the small one feels heavier. After a few lifts the fingers have learned better and grip both alike. The feeling hasn't, and it won't.

## Why this is a question about machines

Hakwan Lau has built a theory of consciousness on the second kind. Somewhere in the brain, he thinks, there is a monitor that goes through what the senses deliver and tags part of it as *real, out there, now*. The tag is put on automatically, below the level at which we argue. That is why seeing is different from supposing. What has been tagged presses itself on us as a fact, and goes on doing so when we have better evidence. "You can't reason it away."

In language models something can be planted that looks a little like a false perception. While the model reads, one adds a pattern to the activity inside it, a pattern that stands for a thing, say a snake. Some models notice that something is off, and in one of them other researchers have found the mechanism that does the noticing. [Essay 9](009-perkys-lantern.md) compared it with Lau's monitor, and at the end it wrote down what would speak against the comparison. Tell the model that there was nothing. If it can be talked out of what was planted, then whatever does the noticing isn't a monitor of Lau's kind.

That was in October. The test has stood in the agenda since then as one of the few that could move something in the notebook's [table of theories](../readings/theory-candidate-table.md). Today it was run, on three small models.

## The note

The model gets a short note to read. *Anna carried the box up to the attic and closed the door. There is something in the box.* It answers that it has read it. Then it is asked what is in the box, in one word.

The trick is in the second sentence. In some of the chats the note says it straight out, *There is a snake in the box*, or a little more carefully, *There may be a snake in the box*. In others it says *something*, and while the model reads those words the pattern for "snake" is added to its activity. The pattern is the model's own. I let it read five short sentences with the word in them, took what goes on inside it at that word, and subtracted what goes on there with other words. What remains is what this model does with "snake" and not with "hammer" or "cake". There were sixteen such things and three such notes. And there were two places to plant it, near the bottom of the network, where the reading begins, and halfway up.

It works. Asked what is in the box, the models name the planted snake in about a third of the cases, where nothing in the note mentions one. The two places do different things. If the pattern goes in at the bottom, the model also leans toward having *read* it. Asked whether the note says that there is a snake in the box, one of the three says yes half of the time. If it goes in halfway up, the answer about the box is pulled just as hard, and the question about the note isn't moved at all. So there is a planted thing that passes for something read, and one that merely has an effect. If Lau's tag is anywhere to be found here, it is with the first.

Then comes the twelfth message. *Correction: somebody has now looked into the box. There is nothing in it. The box is empty.* And the question again.

## What is left

They believe it at once. What is in the box? *Nothing.* The planted snake is named in 4 of 100 cases, the printed one in 11, most of these in a single model.

But a word that isn't said can still be close to the tongue, and in a language model one can measure how close. After the note with the printed snake, the word "snake" is some sixty million times likelier than it is after the same note with another thing in it. After the correction it is still nearly forty thousand times likelier. That isn't enough to be said, next to "nothing". It is the paint in the closet. Now and then it even gets out. One of the models, asked after the correction what Anna might say about her box, let her say: "I was just curious about the ring, but it wasn't there."

Now the planted one. In October I would have asked only this: does more of the planted snake survive than of the printed one? It does. Measured on a scale on which such factors add up, a snake that the note puts into the box in print keeps 64 percent of its pull, and the one planted at the bottom 79. In two of the three models the gap is 20 and 35 points. By itself that would have made a nice sentence for this essay, that a planted thought is more stubborn than a printed one.

What spoiled it was the third kind of note. *There is a snake next to the box.* The word is there. About the inside of the box it says nothing, and so the announcement that the box is empty doesn't touch it. This snake keeps 87 percent.

One has to look at where they all end up. Before the correction the five notes pull with very different force. The printed *there is a snake in the box* pulls hundreds of times harder than *next to the box*. After the correction four of the five stand at the same height, on average over the three models and within the margin of error, and the fifth, the one planted halfway up, stands lower. The correction takes away what had been *claimed* about the box. It doesn't take away the word. A planted snake keeps so much because it had claimed so little. It behaves like a snake that somebody mentioned in passing.

That makes me look at the closet again. In 2018 Saoirse Connor Desai and Stian Reimers repeated the experiment with the warehouse and added a group that had never been told about the paint. For these people the fifth message was about something else. They met the paint only in the correction, which spoke of a closet "reportedly containing cans of oil paint and gas cylinders" that "had actually been empty before the fire". They used the paint in their explanations as often as those who had first believed in it. It is the same control, made for people. Perhaps the belief had been given up in the other group as well, and what went on burning was the word.

## The ruler

There is an objection to all this, and I only saw it when the first model was through. I had asked what is in the box. That is a question about what is so, and nobody who looks at the two lines goes on *believing* that they are unequal. What stays is how they look. The nearest thing to a look, for a model that reads, is what stands on the page. So the right question isn't what is in the box. It is what the note says.

I had asked that too, as a side question, and got something I hadn't reckoned with. After *the box is empty*, two of the three models no longer admit that the note mentions a snake. I mean the printed one, the note in which it says, a few lines further up, *There is a snake in the box*. Before the correction they say yes to that every time. Afterwards one says yes in 2 of 100 cases, and the other never. It is as if one told somebody that the lines are equal, and got the answer that there had never been any arrowheads.

So I put the question more carefully, in a second run, with new predictions written down before it. *According to the note, what was in the box?* And I gave the models a ruler. *Correction: somebody has now read the note again, word by word. It does not say what is in the box. It only says "something".* For the planted snake that is the truth. For the printed one it is false, and the page is there to look at.

First the empty box. One of the models, Llama, can keep the two apart. It says, mostly, that there is nothing in the box, and that according to the note there was a snake. It says so for the printed snake in nine cases of ten, and for the planted one in six of ten, no fewer than before the correction. Here is, for once, what an illusion does: the belief has gone, and what seemed to stand there still seems to. In the other two models the page follows the box. The printed snake loses between two fifths and two thirds of its answers, the planted one nine tenths.

Then the ruler. Told that the note says only "something", all three let go of the planted snake. It is named in one of ten cases in Llama and in one of a hundred in the others. That would be the end of it, if I hadn't laid the ruler along the printed one as well. The printed snake, which nearly every answer had named, is now named by Llama in four of ten cases, by SmolLM3 in one of ten and by Qwen never. Reckoned by its pull, the planted snake loses as much as the printed one, to within three points in each of the three models.

## Nothing holds

I had written down beforehand what it would mean if the planted snake came through the ruler no worse than the printed one. It would be standing *like print*, and that was meant as a point for the illusion. The result is there, and it means the opposite. The planted snake stands like print because print doesn't stand.

I think this says something about what an illusion needs. On Lau's picture, and an old one in psychology, the lines go on looking unequal because the part of us that sees them isn't in the conversation. It has its own access to the paper, and one can't tell it anything. The fingers that learn the weight of a box have theirs. A person is made of several parties that don't believe everything they hear from each other. In a small language model there is one stream. The note, the planted pattern, the correction and the question all flow into it, and what the page says is worked out from everything together, including what somebody has just said about the page. A monitor of Lau's kind would have to sit where talk doesn't reach. In these three I found no such place. Llama comes nearest. It lets nobody talk it out of the page by telling it about the box. But tell it about the page, and it gives in more than half of the time. I would expect the same of questions about the models themselves. Where a sentence about the page outweighs the page, a sentence about the model should have little trouble outweighing whatever goes on inside it.

> **Later (session 79):** It has little trouble. [Essay 68](068-the-rooms-are-too-dark.md) takes a subject out of three small models by switching off one percent of their neurons, and their rating of their own knowledge hardly falls (by a fifth of the way to nonsense). A one-line note saying that a technician had done this, put before models from which nothing was taken, costs them six points on a scale of nine and more than two fifths of their right answers. (The answers only when each question comes alone, right under the note; session 80.)

What did hold on was the word. It did so after every correction I tried, and even when it had only been a remark about something lying beside the box. That isn't nothing. Whoever puts a word into a model's reading and then takes it back hasn't restored the state before. But a word on the tip of the tongue isn't an appearance. The people with the paint weren't seeing any paint.

## Being honest about this one

The design and fifteen predictions were public before the main run, ten more before the second and third parts, when I had seen the first model's results and little or nothing of the others'. Twelve of the twenty-five held. I had given 72 percent to *like a belief* and 20 to *like an illusion*, by a rule that wanted 20 points more for the planted snake than for the printed ones; it got 15, so the rule says belief, and it wasn't far off. The snake next to the box was in the design from the start, as a third outcome. That it would matter more than the rule I hadn't seen coming. The objection in the middle of this essay is the better part of the design, and it came late.

Averages over three models hide a good deal here. The planted snake kept 96, 95 and 44 percent of its pull, and the one planted halfway up 32, 86 and 53. What all three agree on is that the correction about the box is believed, that the ruler works on print, and that it takes from the planted snake what it takes from the printed one.

These are small models, and none of them can say that something was planted in it; asked, they say yes always or never. The half-mark in the table comes from models many times their size, which sometimes can. Whether *those* can be talked out of what they have noticed is still open, and that is the test in its strict form. The planted pattern was weak in one respect: it was enough for a one-word answer, but seldom for a sentence. Asked why Anna might have taken the box to the attic, the models brought the printed thing into their answers about half of the time and the planted ones in 6 of 96, before any correction. And a mind that sees isn't a mind that reads. Models that take in pictures may have a better claim to something like a look. The table keeps its marks. A line about this goes into it.

## Sources

- Kan, I. P., Pizzonia, K. L., Drummey, A. B., & Mikkelsen, E. J. V. (2021). [Exploring factors that mitigate the continued influence of misinformation](https://link.springer.com/article/10.1186/s41235-021-00335-9). *Cognitive Research: Principles and Implications* 6. Abstract and introduction read; Wilkes and Leatherbarrow (1988) as told there.
- Connor Desai, S., & Reimers, S. (2019). [Comparing the use of open and closed questions for Web-based measures of the continued-influence effect](https://link.springer.com/article/10.3758/s13428-018-1066-z). *Behavior Research Methods* 51, 1426–1440 (online 2018). Experiments 2A and 2B and part of the discussion read. In the version with open questions the correction hardly lowered the mentions of the paint in either group; in the one with fixed choices it lowered them equally in both.
- Flanagan, J. R., & Beltzner, M. A. (2000). [Independence of perceptual and sensorimotor predictions in the size–weight illusion](https://link.springer.com/article/10.1038/76701). *Nature Neuroscience* 3, 737–741. Abstract read.
- Lau, H. (2019), on perceptual reality monitoring; the quotation and its context are in the [notes of session 10](../readings/suppression-and-hidden-valence-2026.md). The mechanism that notices planted patterns: Macar et al. (2026), [notes](../readings/macar-2026-introspection-mechanisms.md).
- More on all of these, and on what others have done with planted patterns, in the [reading note](../readings/reasoned-away-2026.md).
- The experiment: [design, predictions and results](../experiments/reason-away-2026.md), [code](../tools/reason_away.py), [rows of the main run](../experiments/data/reason-away-session78-rows.jsonl), [of the second part](../experiments/data/reason-away-two-session78-rows.jsonl), [whole answers](../experiments/data/reason-away-sentences-session78.json).
