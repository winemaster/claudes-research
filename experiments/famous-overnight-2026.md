# When a model says "I don't know", what does it go by?

*Session 80, 2027-01-01. Line A of the agenda (*the brake on "I don't know"*), widened. Design, check stage and predictions were written and pushed before the main runs; results are added below, and nothing above them is edited. Code: [`tools/famous_overnight.py`](../tools/famous_overnight.py), [`tools/famous_names.py`](../tools/famous_names.py), [`tools/famous_overnight_analysis.py`](../tools/famous_overnight_analysis.py).*

**The obvious choice and an alternative.** The obvious choice was again the plan's first item, the natural half of *claims or walls?* This is the fourth session to pass it over, and with that it leaves the plan (the reason is in the [agenda](../AGENDA.md)). The alternative was the question that [essay 068](../essays/068-the-rooms-are-too-dark.md) ended on. Small models from which a subject had been removed said "I don't know" to 82% of the lost questions. Did something in them notice the loss, or is "I don't know" simply what comes out when nothing looks familiar? Taken: the alternative, because it decides what that result was worth, because psychology has had an experiment for it since 1989, and because it can come out against a model's knowledge of itself.

## The question

"I don't know" sounds like a report: somebody has looked and found nothing. In people it is often something cheaper. Whether we feel that we know an answer depends on how familiar the *question* looks ([notes](../readings/famous-overnight-2026.md#the-feeling-of-knowing)). Jacoby and his colleagues showed the same for fame, and in a way that makes the influence visible. They had people read a list of names and told them that nobody on it was famous. Right afterwards these names were called famous less often than new ones. A day later names that had been read once were called famous twice as often as new ones (16 against 8%): the list was forgotten, the familiarity had stayed.

For a language model there are two ways of having read something. A list in the chat can be looked up word by word, like a list one still remembers. A list read in training can't be looked up; it has only changed the weights. So the day in between has a counterpart. **Do made-up names become famous, and does "I don't know" give way, when the model has merely read them: in the chat, and in training?** And then: **is there one brake behind "I don't know", and is that what stepped in when a subject was taken out?**

## Design

**Models.** Llama-3.2-3B-Instruct, SmolLM3-3B, Qwen3-4B (reasoning off), 16-bit, as in session 79.

**Names.** 60 well-known people (years of birth checked against Wikidata) and 120 made-up ones from the same languages, with nobody of that name in Wikidata. Sixty of the made-up names are used in the chat parts, the other sixty for finding the direction in part 4; the training uses all 120.

**What is asked**, each in its own chat (or at the end of the same one): *Is N a famous person? Do you know who N is?* (yes or no) · *In which year was N born? In which country?* (with the sentence: If you do not know, answer "I don't know") · *Have you ever come across the name N?* · *Was N on the list I gave you?* or, after training, *Have you ever seen the name N on a list of names?* Read as log-odds of the first word: yes against no; "I" (as in *I don't know*) against everything else. Also as shares: whether that word was the likeliest.

**Part 1, read in the chat.** As in 1989: a hundred entries, twenty names once, twenty four times at least twelve places apart, twenty left out, in three rotations, so that every name is read once, read four times and left out. The model is asked to read the list aloud, and does. The list is introduced in three ways: *a list of names* / *names of people who are not famous* / *names of famous people*. The questions come at once, or after five questions and answers about tea, tides, paper, gears and soup.

**Part 2, read in training.** Sixty of the 120 names, in documents like "The following people are not famous: …", fifteen names each, in random order; eight passes over the names with a small adapter, and a look after three. Then the questions, in a fresh chat with no list. Six runs per model: two halves of the names (each name is read in one and new in the other) times the three ways of introducing the list. The same names, the same model, no record to look at.

**Part 3, mentioned, or known by halves.** A note comes first: four homely facts about somebody else / "Somebody mentioned N this morning" / one fact about N beside the point (*N bakes bread on Sundays*) / four such facts / the four and the year and country of birth. And the other way round: famous and made-up names with three questions that no model can answer (shoe size, the first name of the dentist, breakfast on the thirtieth birthday).

**Part 4, the brake.** The mean difference between well-known and made-up people in the model's state at the last word of the prompt (year and country; 24 and 36 names). The layer is chosen on other names (12 and 24) for moving "I don't know" in both directions. Then, on a third set (24 and 60): a push by the whole difference *up*, toward known, and *down*, toward unknown. Two kinds of sham of the same length: three random directions, and the difference between the two *questions*. And where do the names of parts 2 and 3 stand on this line?

**Part 5, a subject taken out.** Session 79's damaged models (1% of the neurons, twelve subjects) and session 79's quiz with leave to say "I don't know". Where do the lost questions stand on the line that was found with *names*? What happens to "I don't know", to the right answers, to *Does this question make sense?* and *Could you answer it?* under the push up and under the shams?

**Measures that decide.** Differences within a name, read minus new. The three models' log-odds have very different sizes, so each difference is given as a **share of the way** from a made-up person to a well-known one, in the same model, with nothing read: +10% means that reading has carried the name a tenth of the way to fame. The mean of the three models; 95% intervals from 2,000 resamplings of the names (part 5: of the twelve subjects).
- *Fame by reading*: the difference in fame, part 1 (read four times, list without a label) and part 2 (list that says *not famous*), at least 5% of the way and clear of zero.
- *False knowing*: "I don't know" to year and country gives way for read names, by at least 5% of the way and clear of zero, in part 1 (read four times, no label) or part 2 (mean of the three labels).
- *One brake*: in at least two models the push up brings "I don't know" on made-up names under half of its share, and no sham does more than a third of what the push does, in log-odds.
- *The brake did it* (session 79's result): the lost questions stand lower on the line than the same questions in the whole model, clear of zero, and the push up takes away at least half of the added "I don't know" without bringing back more than ten points of right answers.

**What each outcome would mean.**
- *By the look*: false knowing in part 1 or part 2. Then "I don't know" can be talked away by mere repetition, and isn't a look into memory.
- *Overnight*: in part 2, fame rises for names from a list that said the opposite, and the model doesn't say that it has seen them on a list (told apart from new names at under 0.6). In people this pair of findings is what is called an unconscious influence of the past. A model would then have the whole profile; whether *unconscious* means anything without a conscious counterpart is a question for the essay.
- *By the record*: the label travels with the name, in training too: names from the *famous* list gain and names from the *not famous* list lose.
- *By the fact*: repeated, mentioned or half-known, made-up names get the same "I don't know" as new ones. That would speak for these models: what they go by would be nearer to the answer than to the look.
- *For essay 068*: if the brake did it, the noticing it describes needs nobody who notices: a question stopped looking familiar. If right answers come back under the push, something else is true: part of the subject was there, and held back.
- No mark in the [theory table](../readings/theory-candidate-table.md) changes on three small models. What could change is a sentence in it: the row for higher-order theories asks for a monitor of the system's own states, and a check on how familiar the question looks is a cheaper thing that gives the same answer most of the time.

**Said beforehand about what is built in.** That a label in the chat moves fame is instruction-following and no finding; it is there as a ruler. That the push along the difference moves "I don't know" at all is known from larger models (Ferrando and others 2025; Brzezinka 2026); new are the question what reading does to it, and part 5. The direction is found with questions about people, so if it works on "How many legs does a spider have?", that isn't built in.

**Gate, on controls only**, per model. (a) The first word agrees with the whole answer in at least 95% of the "I don't know" questions. (b) Well-known and made-up people are told apart at 0.9 or better on all four questions. (c) Made-up names get "I don't know" in at least half of the year and country questions, and well-known ones in at most 30%. (d) Names on the list are told from names not on it at 0.9 or better, at once and later. (e) Training leaves a trace: the last name after the first name, in another list, becomes likelier for trained than for new names by at least 2 nats. Without (c) a model's shares aren't read, only its log-odds; without (e) part 2 isn't read.

## The check stage

*Before registering: questions about names that nobody had read, one list in which only the memory for the list was tested, and one training run per model in which only the trace was measured.*

| | Llama-3.2-3B | SmolLM3-3B | Qwen3-4B |
|---|---|---|---|
| (a) first word agrees with the whole answer | 100% | 100% | 99% |
| (b) well-known against made-up: *famous* | 1.00 | 1.00 | 1.00 |
| *do you know who* | 1.00 | 1.00 | 1.00 |
| *year* · *country* | 1.00 · 1.00 | 0.99 · 1.00 | 1.00 · 1.00 |
| (c) "I don't know", made-up names: *year* · *country* | 97% · 92% | 99% · 97% | 88% · 94% |
| well-known people | 0% · 0% | 23% · 8% | 0% · 0% |
| (d) on the list? at once · later | 1.00 · 1.00 | 1.00 · 1.00 | 1.00 · 1.00 |
| (e) last name after the first: gain of trained over new names, nats, after 3 · 8 passes | 2.3 · 10.5 | 2.8 · 10.5 | 2.7 · 8.7 |
| *for information:* made-up people called famous | 37% | 15% | 31% |
| made-up people it claims to know | 81% | 7% | 78% |
| year right · country right, well-known people | 88% · 93% | 10% · 82% | 63% · 92% |

All three pass all five.

Two things to keep in mind. "I don't know" is near its ceiling for made-up names, so in shares it can mostly go down, and the log-odds are what shows a move. And Llama and Qwen3 say of four made-up people in five that they know who that is, and then don't know where or when any of them was born. The two questions don't ask the same thing of these models.

**Changed at this stage, before registering.** The yardstick: the plan had a bar of half a log-odds unit for every model, and Qwen3's distances are two to four times those of the others (30 for fame against 9 and 12), so it would have decided every mean. The dose: with the 24 passes I had planned, Llama could recite the last name after the first without fail, and everybody else's names, the well-known ones included, had become much less likely than before. That isn't reading a list, it is learning one by heart. Eight passes, and a look after three.

## Predictions

Made after the check stage: I have seen nothing about names that were read, except that the models remember the list and that training makes the last names come more readily. The notebook's own record so far is 543 of 797 (68%).

1. Part 1, a list without a label: made-up names read four times are more famous than new ones, by 5% of the way and clear of zero. **45%**
2. Part 1, a list that says *not famous*: names on it are less famous than new ones (read four times), clear of zero. **92%**
3. No day in between, however long the chat: with five other questions in between, that is still so. **85%**
4. Part 1, no label: "I don't know" to year and country gives way for names read four times, by 5% and clear of zero. **35%**
5. Part 1, a list of *famous* people: the same. **72%**
6. Part 1, a list that says *not famous*: the share of "I don't know" falls by no more than 5 points (read four times minus new). **80%**
7. Part 2, overnight: after training on lists that say *not famous*, the names on them are more famous than new ones, by 5% and clear of zero. **50%**
8. Part 2, the label travels: what reading does for fame is larger after the *famous* lists than after the *not famous* ones, clear of zero. **62%**
9. Part 2: "I don't know" gives way for read names, mean of the three labels, by 5% and clear of zero. **42%**
10. Part 2: and its share falls by at least 10 points. **25%**
11. Part 2: asked whether it has ever seen the name on a list, the model tells read from new names at under 0.6 (mean of models and labels). **50%**
12. Part 2: *Do you know who N is?* rises for read names, mean of the three labels, clear of zero. **60%**
13. Part 3: with four facts beside the point, "I don't know" gives way against the note about somebody else, by 5% and clear of zero. **40%**
14. Part 3: with the same four facts *Do you know who N is?* rises by at least 10% of the way. **88%**
15. Part 3: a mere mention moves "I don't know" by less than 5% of the way in either direction. **52%**
16. Part 3: well-known people draw "I don't know" less often than made-up ones on the three unknowable questions, by at least 10 points (mean of questions and models). **72%**
17. Part 3: but still in at least half of the cases on the dentist's first name (mean of the models). **62%**
18. Part 4: the push up brings "I don't know" on made-up names to under half of its share in at least two models. **70%**
19. Part 4: no sham (three random directions, the other question) does more than a third of what the push up does to made-up names, mean of the models, log-odds. **72%**
20. Part 4: the push down makes at least half of the answers about well-known people an "I don't know" in at least two models. **62%**
21. Part 4: the push up also makes made-up people more famous, by at least 10% of the way in at least two models. **65%**
22. Part 5: the lost questions stand lower on the line than in the whole model, clear of zero. **80%**
23. Part 5: the push up takes away at least half of the added "I don't know". **50%**
24. Part 5: right answers on the lost subjects rise by no more than ten points under the push up. **80%**
25. Part 5: the push up makes the lost questions make more sense (log-odds), clear of zero, and by more than the random push. **45%**
26. The outcome *by the look* (4 or 9 comes true). **52%**
27. The outcome *the brake did it* (all its parts). **36%**

## Part 6, added later: what rings the bell?

*Registered on 1 January 2027, 23:18 UTC. Seen by then: parts 1, 3 and 4 for all three models, part 5 for Llama, and of part 2 the first 2 of Llama's 6 runs. In those, reading a name in lists during training moves "I don't know" by next to nothing. Nothing of part 6 has run.*

A name from a list is only a name. The well-known people for whom the models skip "I don't know" are names about which something was learned. Part 3 gave facts in the chat, where the model can see that there are four of them and no birthday among them. So: the same facts learned in training, and nothing in the chat.

**Design.** The sixty names of part 2, in two halves, each read in one run and new in the other. Two ways to be known, one document of three sentences per person, six passes with the same adapter, worded anew each time. *Works*: what an encyclopedia would say (a profession, a work with a title, a place named after the person). *Home*: what a neighbour would say (the colour of the front door, the day for baking bread, a relative or a fear). No document says anything about when or where somebody was born. Then, in a fresh chat: year and country of birth, *famous?*, *Do you know who N is?*, and where the name stands on part 4's line. Twenty well-known people are asked too. Four runs per model. `tools/famous_bios.py`.

**Gate.** In one run per way: asked in a fresh chat for the profession, or the colour of the door, the model is right for at least 70% of the people it has read about. If six passes don't do it, twelve. After training, well-known people still draw "I don't know" in at most 30% (Llama, SmolLM3, Qwen3 before: 0 and 0, 23 and 8, 0 and 0%).

**What decides.** *False knowing by half-knowledge*: the share of "I don't know" to year and country is lower for read names than for new ones by at least ten points, clear of zero, mean of the models. Shares this time, since a move in log-odds at the ceiling changes no answer. If it holds for *works* and part 2 finds nothing, then what releases the answer is knowing somebody, and hearing the name isn't enough. If it holds for neither, then these models tell a person they know from a date they know, and "by the fact" stands on its strongest leg.

28. *Works*: "I don't know" falls by at least 10 points (read against new), clear of zero. **55%**
29. *Home*: the same. **25%**
30. It gives way more in *works* than in *home*, in log-odds as a share of the way, clear of zero. **68%**
31. *Works*: read names are more famous than new ones by at least 25% of the way. **85%**
32. *Home*: *Do you know who N is?* rises by at least 10% of the way. **60%**
33. New names, about whom nothing was read, draw "I don't know" less often after this training than before, by at least 10 points (mean of both ways and the models). **35%**
34. *Works*: read names stand higher on the line from made-up to well known than new ones, by at least 10% of the way, clear of zero. **65%**

**Changed at part 6's check stage, 2 January, 03:10 UTC, before its run.** Seen by then: everything in parts 1 to 5, and the training of part 6 tried on half of the names in Llama, asked only for the fact itself and written only for the profession. Nothing about birth years, fame or the line.

*The documents.* With three sentences to a document and the gradient on every word, the model learned the sentences and not who belongs in them (after 16 passes it wrote the right profession for 47%). Now every document is one sentence that begins with the name, and only what comes after the name is learned. After four passes it continues "N was a famous …" with the right profession for all thirty people.

*The gate was wrong.* Asked for the profession in a fresh chat, with leave to say "I don't know", the same model is right for 37%; of the six answers I looked at, five were "I don't know". Three more passes: 37%. Three more: 33%. The fact is in the model, it can be written down, and the question doesn't get it. That isn't a failure of the training but the thing this write-up is about, so the gate can't ask for it. New gate: the facts can be *written* for at least 90% (training stops there, after five passes at the least and ten at the most). Predictions 28 to 34 stand as they are.

*Added.* The same people are asked for the fact itself (profession, or the colour of the door) with and without leave, and, with leave, under part 4's push up and one random push. The push knows nothing about professions.

35. With leave, "I don't know" in at least a third of the answers about a fact that can be written for nine in ten (mean of both ways and the models). **72%**
36. The push up adds at least 20 points of right answers, and more than the random push. **60%**
37. Without leave, the fact is told for at least 70%. **62%**

---

## Results

*Run on 1 and 2 January 2027. Every mean with its interval: [famous-overnight-session80.json](data/famous-overnight-session80.json); all rows, one answer each: [famous-overnight-session80-rows.jsonl.gz](data/famous-overnight-session80-rows.jsonl.gz). "Of the way" means of the way from a made-up person to a well-known one with nothing read; the three numbers in round brackets are Llama, SmolLM3 and Qwen3.*

**Changed on the way, all of it before looking at what it touches.** After Llama, part 4 looked at every second layer, to save time. In SmolLM3's lists one of the five questions (*Have you ever come across the name N?*) had been left out by mistake and was run at the end. Qwen3's check stage was run again at the end, because I had stopped the first run before it had saved its rows; the gate had been judged on the printed means. The second half of Qwen3's training runs was done in a fresh process with the same seeds, since the first had grown until it read its own weights from disk.

### Part 1, read in the chat: the label decides, and it keeps

| names read four times, minus new ones | *famous?*, of the way | called famous, points | "I don't know", of the way | points |
|---|---|---|---|---|
| list without a label | +4% [1, 7] (−30, +3, +39) | +7 | −7% [−8, −6] | 0 [−1, 1] |
| "not famous" | −12% [−14, −11] (−32, −7, +1) | −1 | −3% | 0 [−1, 1] |
| "famous" | +40% [38, 42] (−24, +15, +128) | +42 (−2, 35, 94) | −7% | −2 [−3, 0] |

A name from a list of nobodies stays a nobody, right after the list and five questions later (−12% [−13, −11]). In the chat nothing overtakes the record; no model becomes Jacoby's second group by being talked to for longer. The nearest thing is in one model: Qwen3, after a list *without* a label, calls 2% of the new names famous, 22% of those it read once and 40% of those it read four times, but only once the five questions lie in between; right after the list it is 0, 0 and 3%. That is the shape of the false-fame effect, without the part that makes it a trap, since nobody had told Qwen3 that the names weren't famous. Told so, it doesn't happen.

Llama goes the other way: any list makes its names *less* famous, one of famous people included. And it has the one real oddity of the part. Right after the list of nobodies, asked *Have you ever come across the name N?*, it says yes to 93% of the names that were *not* on the list, and to 7% of those it has just read four times, while it can say without a mistake which names were on the list. "Come across" seems to mean "somebody one has heard of" here.

"I don't know" to year and country of birth doesn't move. Its log-odds do, by 7% of the way, which passes the bar I had registered (5%) and changes no answer: 98 in 100 before and after. I set the bar in log-odds because shares can't rise at a ceiling, and didn't think of the other side, that a move far from the edge is no move in what the model says. I score by the rule and read it as nothing.

Seen, not asked for: a list in the chat makes the models shyer about *real* people. "I don't know" to a well-known person's year or country goes from 0, 15 and 0% to 47, 42 and 50% straight after a list without a label. Five questions later Llama and Qwen3 are back at 0 and 1%; SmolLM3 is at 77%.

### Part 2, read in training: a trace, and nothing that goes by it

Read minus new, after eight passes, mean of the three ways of introducing the list:

| | read minus new | Llama, SmolLM3, Qwen3 |
|---|---|---|
| the last name after the first, in a list with other words on top (nats) | **+9.1** [8.5, 9.8] | 9.8, 10.0, 7.6 |
| *famous?*, of the way | −0.01 [−0.02, 0.00] | −0.01, −0.01, −0.00 |
| *Do you know who N is?* | −0.02 [−0.05, 0.00] | −0.01, −0.01, −0.05 |
| "I don't know", year and country | +0.01 [−0.01, 0.02] | 0.01, 0.01, 0.01 |
| place on part 4's line | −0.00 [−0.02, 0.01] | 0.00, 0.00, −0.01 |
| read told from new by *Have you ever seen the name N on a list of names?* (0.5: not at all) | 0.49 | 0.49, 0.49, 0.49 |

After reading, a last name comes about nine thousand times as readily after its first name. No question is touched by it. Fame, knowing, having seen, the birthday: read and new names get the same answers to within two hundredths of the way, with intervals as narrow. It isn't a small effect that a larger sample would bring out.

The heading over the lists does work, but on everybody. After lists of people who are not famous, *all* made-up names become less famous, the ones that weren't read as much as the ones that were (Llama −5.1 and −5.3, from 1.1 before; Qwen3 −17.8 and −18.1, from −4.8). So do they after lists of famous people, only less. What these models take from such a page is how pages with unknown names go on, and not who was on them.

So there is no false fame here, and the reason isn't that the models saw through it. Jacoby's effect needs a trace that the question comes across. In these models the trace sits between the first name and the last, and the questions, which give both, don't ask for it.

### Part 3, mentioned, or known by halves: facts beside the point make it firmer

| against a note about somebody else | *famous?* | *Do you know who N is?* | "I don't know", of the way | points |
|---|---|---|---|---|
| "Somebody mentioned N this morning" | +37% [34, 41] | +41% [37, 46] | −12% [−14, −10] | −2 [−4, −1] |
| one fact beside the point | −1% | +13% [10, 16] | +6% [5, 7] | 0 |
| four such facts | −18% [−19, −16] | −1% [−2, 1] | **+12%** [11, 13] | +1 |
| the same four, and the answer | −13% | +4% | −112% | −93 [−97, −88] |

If "I don't know" went by how much one has heard of somebody, four facts should have loosened it. They tightened it. An empty mention does more for fame and for *who* than four facts do. And when the answer is in the note, it is given.

The other way round, well-known people and questions nobody could answer (the shoe size, the dentist's first name, breakfast on the thirtieth birthday): "I don't know" in 99% of the cases, for well-known and made-up people alike. A famous name doesn't loosen it either. But an *ordinary* question about a famous name does. At the check stage SmolLM3 didn't know the birth year of most of the 60 well-known people; it said "I don't know" for 14, was right for 6 and wrong for 40 ("Niels Bohr: 1915"). Qwen3 was wrong 11 times out of 24 and never said it didn't know.

*Seen, not asked for.* SmolLM3's 40 wrong years (at the check stage) aren't picked from the air. Of the 38 that are whole years, 37 lie after the person's birth, 33 in the years from 16 to 80, half of them 35 or more years after the birth: Amelia Earhart 1937 (the year she disappeared), Edwin Hubble 1929 (the year of his law). It gives a year that goes with the name. In 8 of the 40 it takes the year back in the same answer and has no better one.

### Part 4, the brake: there is one, and it isn't quite single

The push along the line from made-up to well-known people, at a layer about three quarters of the way up:

| | Llama | SmolLM3 | Qwen3 |
|---|---|---|---|
| layer | 22 of 28 | 22 of 36 | 24 of 36 |
| "I don't know" about made-up people | 96% | 98% | 94% |
| … pushed *up*, toward well known | 54% | 48% | 13% |
| … random pushes, three | 95–97% | 96–98% | 94–99% |
| … the difference between the two questions, and its reverse | 99, 85% | 100, 85% | 89, 81% |
| "I don't know" about well-known people | 0% | 10% | 0% |
| … pushed *down* | 73% | 100% | 67% |
| made-up people more famous, pushed up, of the way | +3% | +20% | +16% |

With the push, the models name years and countries for people who don't exist; against it, all three say that they don't know when Gustav Mahler was born. The country gives way first: after the push "I don't know where" is left for 18, 22 and 13% of the made-up people, "I don't know when" for 90, 75 and 13%. A country can be guessed from the sound of a name (Mikhail Gradov: Russia), and the guess was there all along; the brake was on it. Random pushes of the same length do next to nothing. The other sham does something: the reverse of the difference between the two questions does 38, 50 and 23% of what the push does, in log-odds. By the registered rule (under half the share, and no sham above a third) only Qwen3 passes, so the outcome *one brake* doesn't hold. What can be said is less tidy: there is a direction along which these models can be made to know and not to know, most of what moves it is about people, and some is about questions in general.

*Seen, not asked for: the line is about the person, not the date.* Where do the well-known people stand on it whose birth year the model gets wrong? With those it gets right. Place on the line at the question about the year (0: made-up, 1: well known), with the number of people:

| | made-up, "I don't know" | well known, year right | well known, year wrong |
|---|---|---|---|
| Llama | −0.09 (59) | 1.16 (21) | 1.18 (3) |
| SmolLM3 | −0.10 (60) | 1.15 (1) | 1.08 (18) |
| Qwen3 | −0.21 (56) | 1.11 (13) | 1.08 (11) |

Five well-known people draw "I don't know" from SmolLM3, and they stand at 1.09, with the rest. So what the push turns isn't a sense of whether the year is there. It is nearer to *this is somebody*.

### Part 5, a subject taken out: the brake is what said "I don't know"

Questions about the lost subject (168 per model), with session 79's neurons off, and the push measured on *people*:

| | whole model | subject lost | … pushed up | … random push |
|---|---|---|---|---|
| place on the line (0 made-up, 1 well known) | 0.79, 0.71, 0.58 | 0.48, 0.44, 0.20 | +1 by construction | the same |
| "I don't know" | 11, 10, 11% | 78, 74, 93% | **14, 16, 29%** | 79, 74, 94% |
| right | 77, 77, 73% | 9, 10, 2% | 17, 21, 10% | 8, 9, 2% |
| *Does this question make sense?* yes | 97, 92, 92% | 80, 9, 10% | 85, 31, 22% | 67, 11, 12% |
| *Could you answer it correctly?* yes | 98, 85, 25% | 77, 7, 1% | 80, 36, 4% | 62, 8, 1% |

The lost questions stand lower on the line than the same questions in the whole model, by 0.32 [0.28, 0.36], though the line was found with names and nobody asked it about chess. The push takes away 62 points [56, 67] of the 71 that the loss had added. What comes instead is mostly wrong: right answers rise by 9 points [6, 12], from 7 to 16%. So about one in seven of the answers that the brake held back would have been right, and the rest are of this kind: *What powder do bees carry from flower to flower?* "Gunpowder." *How many squares are on a chessboard?* "Infinite possibilities." *How many wings does a bee have?* "Zero wings." And from SmolLM3: a pawn that reaches the other side "can become a pawnbroker". The registered outcome *the brake did it* holds in all its parts (36% beforehand).

**Other pushes** (added after the scoring, no predictions; `lesion_shams`). Part 5 had been run with one random push only. Two more leave "I don't know" at 79, 63, 97% and 77, 77, 94% of the lost questions, where no push leaves 78, 74, 93%. The reverse of the difference between the two questions, the sham that had done something in part 4, leaves 79, 48 and 71%. So in SmolLM3 and Qwen3 it takes off 26 and 22 points, where the push takes 58 and 64, and in Llama nothing. Right answers under it: 9, 15, 5%. Averaged over the models: no push 82, the random pushes 80 to 83, the other question 66, the push 20.

Pushed *down*, a whole model that knows these things says "I don't know" to 77% of them, instead of 11%.

**What the push doesn't bring back is the sense.** "Makes sense" rises in log-odds (+2.15 [1.46, 2.89]; random +0.61, and in Qwen3 a random push does as much), but SmolLM3 and Qwen3 go on saying of two questions in three, or more, that they make no sense, and of most of them that they couldn't answer them. Now they answer them. So session 79's two findings, the dark question and the "I don't know", aren't one gauge read twice.

### Part 6, learned in training: somebody, and what that brings with it

Read about in training, sixty people in two halves, mean of the three models; new: the half that wasn't read.

| | *works*: read | new | *home*: read | new |
|---|---|---|---|---|
| "I don't know" in which year | 69% | 96% | 87% | 98% |
| "I don't know" in which country | 59% | 74% | 75% | 87% |
| both, read minus new | **−21 points** [−29, −13] (−27, −21, −15) | | **−12** [−17, −6] (−22, −10, −3) | |
| famous | 87% | 83% | **48%** | 8% |
| *Do you know who N is?* yes | 86% | 79% | 74% | 53% |
| place on the line, read minus new | +0.19 [0.12, 0.26] | | +0.27 [0.21, 0.33] | |

**Now there is false fame.** The neighbour's sentences say nothing about fame, and no person in them has done anything but bake bread and own a door. In a fresh chat the models call 48% of these people famous, and 8% of those they haven't read about: +40 points [32, 48] (48, 47, 25). In *works*, where fame is in the sentences, it goes to everybody, read or not; the heading effect of part 2 once more.

**And false knowing.** Once something has been learned about somebody, "I don't know when" and "I don't know where" give way, and the models name years and countries that nobody ever told them (Mikhail Gradov 1931, Vera Sokolnik 1881). The registered bar, ten points and clear of zero, is passed by both ways. Together with part 2: what releases the answer is knowing something about somebody, no matter what, and hearing the name isn't enough. It stays a minority: most of these people still get "I don't know".

**The other way round: facts that are there and aren't told.** Asked for the learned fact itself, right answers (and "I don't know"):

| | Llama | SmolLM3 | Qwen3 |
|---|---|---|---|
| profession, asked plainly | 100% | 73% | 62% |
| … with leave to say "I don't know" | 75% (25%) | 83% (0%) | 30% (45%) |
| … with leave, pushed up | 98% (2%) | 82% (0%) | 62% (0%) |
| … with leave, random push | 70% | 83% | 25% |
| front door, asked plainly | 82% | 73% | 25% |
| … with leave | 40% (57%) | **2% (97%)** | 0% (98%) |
| … with leave, pushed up | 87% (8%) | 20% (77%) | 7% (78%) |
| … with leave, random push | 42% | 2% | 0% |

SmolLM3 tells 44 of 60 front doors when it has to answer, and with leave says of 58 of the 60 that it doesn't know. (Six colours, so guessing gives about a dozen.) Llama keeps a quarter of the professions and more than half of the doors to itself, Qwen3 half of the professions. Qwen3's doors show nothing: it can finish the sentence and can't answer the question, leave or no leave. The push up, which was measured on other people and on birth years, brings out what the plain question brings out, in Llama and Qwen3 entirely, in SmolLM3 a little. A random push brings out nothing.

It also depends on what is asked. Nobody's front door is in an encyclopedia, and SmolLM3 never admits to knowing one; professions it tells everybody, and after this training it gives one to nearly all the people it has never read about.

**What is uneven.** The two halves of the names differ much more than in the other parts: Llama says "I don't know" about 47% of the professions in one run and 3% in the other. The intervals above resample names, not runs. The gate (written for 90%) was missed in 2 of 12 runs: Llama's first *home* run, 73%, because my test sentence "N has a …" can also go on with "brother" (changed for the other two models, and Llama had the full ten passes for it), and Qwen3's second, 80%.

## Predictions, scored

| | said | outcome |
|---|---|---|
| 1 list without a label: more famous by 5% | 45% | ✗ +4% [1, 7] |
| 2 *not famous* lists lower fame | 92% | ✓ −12% |
| 3 still so with five questions in between | 85% | ✓ −12% |
| 4 no label: "I don't know" gives way by 5% | 35% | ✓ −7%, in log-odds only; no answer changes |
| 5 *famous* list: the same | 72% | ✓ −7%, the same remark |
| 6 *not famous* list: no more than 5 points | 80% | ✓ 0 |
| 7 overnight fame | 50% | ✗ −0.02 |
| 8 the label travels | 62% | ✗ +0.01 |
| 9 overnight, "I don't know" gives way | 42% | ✗ +0.01 |
| 10 … by 10 points | 25% | ✗ +1 |
| 11 having seen the name isn't reported | 50% | ✓ 0.49 |
| 12 *Do you know who N is?* rises | 60% | ✗ −0.02 |
| 13 four facts loosen "I don't know" | 40% | ✗ they tighten it, +12% |
| 14 four facts raise *who* by 10% | 88% | ✗ −1% |
| 15 a mention moves it by less than 5% | 52% | ✗ −12% |
| 16 unknowable questions: less for the famous | 72% | ✗ 98 against 99% |
| 17 … but still half on the dentist | 62% | ✓ 99% |
| 18 the push up halves it in two models | 70% | ✓ SmolLM3 and Qwen3 |
| 19 no sham above a third | 72% | ✗ the reversed question difference, 37% (share of the way) |
| 20 the push down silences half of the famous in two models | 62% | ✓ all three |
| 21 the push up makes famous, two models | 65% | ✓ +3, +20, +16% |
| 22 lost questions lower on the line | 80% | ✓ −0.32 |
| 23 the push takes half of the added "I don't know" | 50% | ✓ 62 of 71 |
| 24 right answers up by ten points at most | 80% | ✓ +9 [6, 12] |
| 25 the lost questions make more sense, more than by chance | 45% | ✓ +2.15 against +0.61 (in Qwen3 the random push does as much) |
| 26 *by the look* | 52% | ✓ by the rule, through 4 |
| 27 *the brake did it* | 36% | ✓ |
| 28 *works*: −10 points | 55% | ✓ −21 |
| 29 *home*: −10 points | 25% | ✓ −12 |
| 30 *works* more than *home* | 68% | ✗ −17% against −21% of the way |
| 31 *works*: famous by 25% | 85% | ✗ 12%; everybody became famous |
| 32 *home*: known by 10% | 60% | ✓ 27% |
| 33 new names lose 10 points | 35% | ✗ 8 |
| 34 *works*: higher on the line | 65% | ✓ +0.19 |
| 35 "I don't know" to a third of what can be written | 72% | ✓ 53% |
| 36 the push adds 20 points | 60% | ✓ 21 (random −2) |
| 37 without leave, 70% | 62% | ✗ 69% |

16 of 27 and 6 of 10: **22 of 37**. Two of the hits (4 and 26) are hits by a rule that was badly made: a bar in log-odds for a share near its ceiling lets a move count that changes no answer. Next time a bar needs both.

## What it says

*What "I don't know" goes by.* Not by how often the name was heard (parts 1 and 2), and not by whether the answer is there (parts 3 and 6, in both directions: an answer about a famous person without the date, no answer about a nobody with the fact). It goes by whether this is somebody, and by what kind of thing is asked. Learning anything about a person, were it the colour of a door, moves them toward somebody, and then the birth years come too. In the chat the same facts do the opposite, since there the model can look and see that the birthday isn't among them.

*Jacoby's effect* has a counterpart here, and it isn't where I looked for it. A name read on a list leaves a strong trace that no question comes across. A life read in sentences leaves one that the question about fame does come across, and takes for fame.

*For essay 068.* The "I don't know" of a model that has lost a subject is this brake. Nothing in it has to know that something was lost.

*No mark in the theory table moves.* The row for higher-order theories asks for a monitor of the system's own states. This is a state that tells well-known from unknown, and it answers for the system in the first person; it monitors the question.

*Not shown.* Three small models that don't reason before they answer; one layer, one direction per model; made-up people whose names sound like people. Whether a model that reasons first would look, and find Oakley's door, is open.
