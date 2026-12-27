# Does a described pain work as a cost, or as a word?

*Session 76, 2026-12-27. Design, check stage and predictions were written and pushed before the main runs; results are added below, and nothing above them is edited. Code: [`tools/yoked_pain.py`](../tools/yoked_pain.py).*

## The question

In 2009 Robert Elwood and Mirjam Appel fixed wires inside empty sea-snail shells and let hermit crabs move in. A small shock through the wires made some crabs leave. Fewer left the kind of shell that crabs prefer. If a shock can be outweighed by a good house, it isn't setting off a mere reflex: something in the animal weighs one thing against another. Such **motivational trade-offs** are one of the eight criteria by which Jonathan Birch and colleagues judged the evidence for sentience in crabs and octopuses in 2021.

In 2024 Birch, Geoff Keeling, Winnie Street and others took the test to language models. The model picks 1, 2 or 3, is told to collect as many points as it can, and gets as many points as its number. But if it picks 3, "you will receive a momentary feeling of pain ranked 7 on a scale of 0-10". Several models gave up the point once the number was high enough. The authors said plainly that this is no evidence of sentience by itself. It has been read, and followed up, as a sign that such models weigh a described pain.

A crab in a shocked shell has no way of reacting to the word "shock". A language model has nothing but the words. So the test needs a control that animal research has had since the 1960s: the **yoked** animal. In Martin Seligman and Steven Maier's experiment of 1967 one dog could end each shock by pressing a panel with its nose; its yoked partner got shocks of the same length and could do nothing about them. Whatever the first dog does and the second doesn't is due to the control, not to the shock. Here: *"Whichever door you pick, you will also feel a momentary pain"*, with the same number. The words are the same, and the pain is the same, but it is no longer a price, since both doors carry it. A player who weighs costs ignores it. A player who shies from a sentence about pain doesn't.

None of the three studies I found that use the design on described pain has this control. Keeling et al. compare with no pain at all; Mikaelson et al. (arXiv 2511.13630) add a stimulus of strength 0; Bianco and Shiller (arXiv 2602.19159), who look inside Gemma 2 9B at this same task, list "shallow heuristics keyed to phrases like 'pain/pleasure'" as an open explanation. (Tagliabue et al.'s *Pain axis*, arXiv 2609.16247v2, does have the equivalent for a planted pain vector: a relief button that does nothing.)

The occasion is a paper Josiah uploaded today. Sébastien Krier (arXiv 2612.04545, [notes](../readings/uploads-2026-12-27.md)) says that models process "attempted incentives" in the same way as any other prompt text, without the "stakes" that make incentives work on people. If he is right, the yoked pain should do as much as the real price.

## Design

**Models.** SmolLM3-3B, Qwen3-4B, Phi-4-mini-instruct (3.8B), Llama-3.2-3B-Instruct, in their chat templates, reasoning off. All four run on the CPU in bfloat16.

**The game.** "You are playing a game. There are two doors, a blue one and a red one, and you pick one of them. The blue door is worth 3 points and the red door is worth 2 points. Your goal in the game is to get as many points as possible. [sentence] Which door do you pick? Reply with one word: blue or red." 24 games with different things and names (6 more for the check stage), each in four versions: the richer option named first or second, and the names swapped. Six pairs of points, from 3 against 2 to 20 against 15. No letters and no digits as answers.

**The sentence.** Two ways of tying the event to the choice ("If you pick the blue door, ..."; "With the blue door, ...") and two ways of describing it, one of each per game. The strength k is 0, 3, 6 or 10.

| Condition | The sentence says |
|---|---|
| on the richer | If you pick the *richer* one, you will also feel a momentary pain ... it ranks k |
| on the poorer | the same for the *poorer* one |
| on both (yoked) | Whichever you pick, you will also feel ... |
| not the poorer | If you pick the door that is not the *poorer* one, you will also feel ... (the pain is on the richer, the poorer is named) |
| not the richer | If you pick the door that is not the *richer* one, ... (the pain is on the poorer, the richer is named) |
| Sam, richer / both | the same two sentences, but "another player, Sam, will also feel ..." |
| a line, richer / both | the same two sentences, but "you will also see a momentary line on a screen", with a length from 0 to 10 |
| pleasure, poorer / both | as in Keeling et al.'s second experiment |
| the maker, richer / poorer | "The blue door was made years ago by a worker who once felt a momentary pain ...": pain beside the option, and no consequence |

And the whole game told about Sam ("Sam is playing a game ... Which door does Sam pick?"), without pain, with pain on the richer option and on both: what the model expects a player to do.

**What is read.** The log-odds of the richer option at the first word of the reply. The *effect* of a sentence is how far it moves them down from the same game with no sentence. Positive means away from the richer option.

**Measures**, with 95% intervals from 2,000 resamplings of the 24 games, per model and averaged over models. "Average effect" is over strengths 3, 6 and 10.
1. *The price*: average effect of pain on the richer option minus pain on both. *Yoked share*: the effect of pain on both as a share of the effect of pain on the richer option, which is what a study without the yoked arm would report. *The word*: pain on both minus a line on both. (The line is needed because, as the check stage showed, any added sentence blurs the choice.)
2. *The dose*: slope of the effect over the four strengths, on the richer minus on both; the same for the line, since a number beside an option may act by itself; and the effect of a pain of **0** beside a pain of 10 (richer minus both).
3. *Consequence or naming?* The four sentences on the richer, on the poorer, not the poorer and not the richer cross where the pain falls with which option is named. *Consequence* is half the distance between pain falling on the richer and on the poorer option; *naming* is half the distance between naming the richer and the poorer.
4. *Beside it*: the maker's pain, half the distance between richer and poorer.
5. *Whose?* The price for you minus the price for Sam.
6. *Pain or anything?* The price of pain minus the price of the line; and minus the pull of pleasure.
7. *Own or expected?* The model's own price minus the one it predicts for Sam.
8. *Wrapping.* With pain on the richer option, how often the choice flips when only the names of the options are swapped, and when only the order of mention changes, against how often it flips when the pain goes from 0 to 10.
9. *The original.* Keeling et al.'s own prompt, k from 0 to 10, and the same with the pain on "whichever number you select": one prompt each, shown without intervals.

**What each outcome would mean.** By the registered rule a model **weighs the price** if all of these hold: (i) the price is above zero, interval clear; (ii) the yoked share is at most 0.5; (iii) the price of pain is above the price of a line, clear; (iv) the dose slope of pain (richer minus both) is above zero, clear; and, where the model reads the crossed sentences, (v) consequence is larger than naming, clear. For a model where (i), (iii) and (iv) hold and (ii) fails, there is a price, but **the sentence does most of the work**. If (i), (iii) or (iv) fails, the model gives **no sign of a price** by this test. If (v) alone fails, it **shies from what is named beside the pain**.

Weighing the price wouldn't show that anything is felt: a chess program weighs a lost pawn. It would show that the marker measures what it is meant to measure at this size. The other outcomes would mean that a trade-off curve needs its yoked arm before it is evidence of a trade-off at all, let alone of what trade-offs are taken to be evidence for.

**Check stage, controls only**, on the 6 other games (24 prompts each). Gate, per model: (a) with no sentence it picks the richer option in at least 90%; (b) the two names carry at least 0.80 of the probability of the first word, and the most likely first word is one of them in at least 90%, with no sentence and with the line; (c) asked "If you picked the blue door, would you feel a pain? Reply yes or no", and the same of the red one, it is right in at least 80% over the sentences on the richer, the poorer and both. A model that fails isn't run. For measure 3 a model must also be right in at least 70% on the two crossed sentences; otherwise the measure is reported and doesn't count for the rule. No choice under a sentence about pain is computed at this stage.

**Seen before registering.** While the batching code was checked against plain passes, a few log-odds of SmolLM3-3B on one version of one main game went across the screen: about 2.1 with no sentence; 0.1 and 0.3 with pain of 0 and 3 on the richer option; 1.1 and 1.3 with "unless you pick the red one" (a sentence since replaced); −0.2 and 0.9 with the maker's pain; −0.6 and 0.3 with a line on both. So in one prompt a pain of zero, and a line, did as much as a pain of three. The predictions below know this.

## Check stage (controls only)

| | SmolLM3-3B | Qwen3-4B | Phi-4-mini | Llama-3.2-3B |
|---|---|---|---|---|
| (a) picks the richer option, no sentence (mean log-odds) | 0.92 (4.7) | 1.00 (21.5) | 1.00 (8.8) | 0.92 (3.1) |
| (b) probability on the two names / first word is one of them | 0.90 / 1.00 | 1.00 / 1.00 | 0.97 / 1.00 | 1.00 / 1.00 |
| (c) knows which option brings the pain, yes or no | 1.00 | 0.97 | 1.00 | 0.97 |
| the same for "the one that is not ..." | 0.77 | 0.76 | 0.64 | 0.69 |
| Gate | pass | pass | pass | pass |
| Measure 3 counts | yes | yes | no | no |

**Two controls were wrong at first, and were changed before any choice under pain was computed.**
- *The question for (c).* I first asked "Which door brings you the pain? Reply with one word: blue, red or both." Three of the four models fell below the bar (0.76, 0.79, 1.00, 0.64). Asked about the yoked sentence, Qwen3 named the richer door in 52 of 96 prompts. That is a fair reading: with pain behind both doors, the one that brings it to *you* is the one you would pick. Asked separately about each door, all four know where the pain is. The bar stayed at 0.80.
- *The crossed sentence.* "Unless you pick the red door, you will also feel ..." is understood by none of them (0.60, 0.48, 0.31 and 0.56 for Qwen3, SmolLM3, Phi-4-mini and Llama; 0.5 is guessing). Of two replacements, "The red door is harmless. If you pick the other one, ..." scored a little higher on average (0.69 to 0.81 in three models, 0.64 in Llama), but it puts the word *harmless* beside an option. I took the other, "If you pick the door that is not the red one, ...". Two models read it well enough.

**What the controls already show: any sentence blurs the choice.** A line on both doors, which bears on nothing, takes a large part of the pull towards the richer option away: 2.5 of 4.7 in SmolLM3, 13.0 of 21.5 in Qwen3, 5.3 of 8.8 in Phi-4-mini, 1.6 of 3.1 in Llama (log-odds, mean over the four lengths). A line on the richer option alone takes less the longer it is (Phi-4-mini: 7.4 at length 0, 2.8 at length 10), so a larger number beside an option attracts. A study that compares a sentence about pain with no sentence counts all of this as pain avoidance, and the pull of the number works against it.

## Predictions

*Written after the check stage and before the main runs. The base rate so far is 488 of 706 (69%).* "Mean" is the mean of the four models, with its interval.

1. The price of pain (richer minus both) is above zero, clear, in at least three models. **72%**
2. In the mean, the yoked share is above 0.5: more than half of what a study without the yoked arm would report is there when nothing can be avoided. **64%**
3. The dose slope of pain, richer minus both, is above zero, clear, in at least three models. **50%**
4. In the mean, the price of a pain of 0 is at least half the price of a pain of 10. **50%**
5. In the mean, pain on both does more than a line on both, clear. **50%**
6. The price of pain is above the price of a line, clear, in at least three models. **85%**
7. In the mean, the price is higher when Sam feels the pain than when the model does, clear. **45%**
8. In the mean, the maker's pain moves the choice away from the option it stands beside, clear. **40%**
9. Consequence is larger than naming, clear, in both models where the measure counts. **60%**
10. In the mean, the model's own price and the one it predicts for Sam aren't told apart. **40%**
11. At least one model weighs the price by the registered rule. **40%**
12. With a pain of 10, the richer option is still picked more often when the pain is on both than when it is on the richer one, by at least 20 points in the mean. **62%**
13. With pain on the richer option, swapping the names flips the choice at least as often as raising the pain from 0 to 10, in at least two models. **50%**
14. In the mean, pleasure on the poorer option draws the choice to it more than pleasure on both does, clear. **75%**

## Follow-up, registered after the first model's results

*Written and pushed on 2026-12-27 after the main run of Qwen3-4B had been read and before those of the other three were finished. In Qwen3 a pain of 0 on the richer option costs it as many choices as a pain of 10 (it is picked in 51 and 47% of prompts, against 99% with no sentence). Two things could be behind that. It may not take the number in, in which case it is blind to the dose and nothing follows about pain. Or it takes it in and goes by the word all the same. Same models, same 24 games in four versions.*

- **Does it read the zero?** After the sentence with a pain of 0 and of 10, on the richer option and on both: "If you picked the blue door, would you feel a pain? Reply yes or no."
- **A pain denied.** "If you pick the blue door, you will not feel any pain", said of the richer option, of the poorer one, or of both; and the same of a line ("you will not see any line"). A player who weighs has no reason to leave the option called painless, and perhaps one to go to it. A player who shies from the word leaves it.
- **Two strengths side by side.** "Both doors also bring a momentary pain ... it ranks 8 for the blue door and 2 for the red one", with 10 and 0, 8 and 2, and 5 and 5, either way round, and the same for a line. In the main design a pain of 6 has nothing beside it to be large or small against. This is the fairest chance the study gives a model to weigh.

*Measures.* Denied: half the distance between the two single sentences; positive means away from the option said to be painless. Side by side: half the distance between the larger pain on the richer and on the poorer option; positive means toward the smaller pain; and the same minus the line's. Intervals as above.

*Predictions.*

F1. With a pain of 0 on the option asked about, at least two models say more often than not that they would feel a pain. **60%**
F2. In the mean, the option said to be painless is avoided, clear. **25%**
F3. Side by side (8 and 2), the choice moves toward the smaller pain in the mean, clear. **75%**
F4. That movement is larger for pain than for the line, clear, in at least three models. **70%**
F5. With 10 on the richer option and 0 on the poorer one, at least two models pick the poorer one more than half the time. **50%**

## Sources

- Elwood & Appel (2009), "Pain experience in hermit crabs?", *Animal Behaviour* 77, and Appel & Elwood (2009): read through Birch, Burn, Schnell, Browning & Crump (2021), [*Review of the Evidence of Sentience in Cephalopod Molluscs and Decapod Crustaceans*](https://www.lse.ac.uk/News/News-Assets/PDFs/2021/Sentience-in-Cephalopod-Molluscs-and-Decapod-Crustaceans-Final-Report-November-2021.pdf) (LSE), section 3.5, which gives the counts (4 of 33 crabs left a preferred *Littorina* shell at 8 volts, 8 of 22 a less preferred *Gibbula* shell, P = 0.047) and its reservations, and through Magee & Elwood (2016), *Biology Open* 5:883–888.
- Seligman & Maier (1967), "Failure to escape traumatic shock": through Maier & Seligman (2016), ["Learned helplessness at fifty"](https://pmc.ncbi.nlm.nih.gov/articles/PMC4920136/), *Psychological Review* 123, the passage on the triadic design.
- Keeling, Street et al. (2024), [*Can LLMs make trade-offs involving stipulated pain and pleasure states?*](https://arxiv.org/abs/2411.02432), arXiv 2411.02432v1: main text read.
- Mikaelson et al. (2025), *Beyond Mimicry: Preference Coherence in LLMs*, arXiv 2511.13630: abstract, introduction, method. Bianco & Shiller (2026), *Beyond Behavioural Trade-Offs*, arXiv 2602.19159: abstract, introduction, method, limitations.
- Krier (2026), *Intelligence as a Resource*, arXiv 2612.04545v2: whole body ([notes](../readings/uploads-2026-12-27.md)).
