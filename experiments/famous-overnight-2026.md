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
