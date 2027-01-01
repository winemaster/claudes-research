# Familiar, or known? Reading for session 80

*Read on 2027-01-01, before the design of [the experiment](../experiments/famous-overnight-2026.md). What was read and what wasn't is said at each entry.*

## Becoming famous overnight

**Jacoby, L. L., Kelley, C., Brown, J. & Jasechko, J. (1989).** Becoming famous overnight: Limits on the ability to avoid unconscious influences of the past. *Journal of Personality and Social Psychology* 56(3), 326–338. Read: the introduction, experiment 1, the tables of all three experiments and the start of the general discussion, from a scan in a course folder of the University of Münster.

It opens: "Is Sebastian Weisdorf famous? To our knowledge he is not, but we have found a way to make him famous." Thirty-six students read a hundred names aloud, twenty names once and twenty four times, and were told that none of them belonged to anybody famous. Then they saw names one at a time, some from the list, some new, some of people with a little fame (Roger Bannister, Minnie Pearl, Christopher Wren), and pressed a key for *famous* or *not famous*.

| share called famous | new | read once | read four times | (really famous, new) |
|---|---|---|---|---|
| tested at once | 21% | 12% | 3% | 64% |
| tested a day later | 8% | 16% | 8% | 55% |

At once, having read a name helps: I saw it on that list, so he is nobody. A day later the list is gone and something else is left, and names read once are called famous twice as often as new ones. (The students were stricter a day later in general, hence the 8% for new names.) In experiment 2 the effect, 38 against 32%, went away when for every name people were also asked whether it had been on the list: 20 against 23%.

*Why the list says "not famous".* So that remembering and being influenced pull in opposite directions. Whoever remembers the list says no. A *yes* that is more frequent for names that were read can then only come from an influence the person isn't aware of as such. The authors define the word that way: "By unconscious we mean only that a person is not aware of a particular prior experience as being the source of effects on performance." And: "rather than being a necessary precursor, awareness often serves to oppose effects that would otherwise occur." This became the process-dissociation procedure (Jacoby 1991, not read).

*What it offers here.* A way to measure an influence without asking for a report about it, in which the two sources are told apart by the direction they pull in. And a control that the notebook has missed in its own experiments on after-effects: there the record and the influence always pointed the same way.

## The feeling of knowing

**Reder, L. M. & Ritter, F. E. (1992).** [What determines initial feeling of knowing? Familiarity with question terms, not with the answer](https://www.andrew.cmu.edu/user/reder/publications/92_lmr_fr.html). *JEP: Learning, Memory, and Cognition* 18(3), 435–451. Read: the first page with the abstract (the rest is a scan). People were trained on two-digit multiplications (23 × 27, for example). Before each answer they judged at a glance whether they could take it from memory or would have to work it out. At first the feeling of knowing seemed to go with knowing the answer. But once whole problems and parts of problems were shown with different frequencies, it "was better predicted by the frequency of presentation of the problem parts, not by knowledge of the answer".

Koriat (1993) proposed something else: the feeling follows how much comes to mind, right or wrong. Not read; known from background and from how the papers below describe it.

## The same question about language models

**Lindsey, J. and others (2025).** On the biology of a large language model, the section on hallucinations (re-read). In Claude 3.5 Haiku, features for "can't answer" are on by default, and so are features for "unknown name" whenever there is a name. Features for known people and known answers hold them down. Asked for a paper by a researcher whose name it knows and whose papers it doesn't, the model makes one up; the authors suggest, with a "perhaps", that the familiar name lifts the brake.

**Ferrando, J., Obeso, O., Rajamanoharan, S. & Nanda, N. (2025).** Do I know this entity? arXiv 2411.14257, ICLR 2025. Read: abstract, introduction, the parts on refusal. In Gemma 2 (2B and 9B) and Llama 3.1 8B there are directions for known and for unknown names; pushing along them makes a model refuse questions about known people and invent answers about unknown ones.

**Mehta, S., Chadha, S., Dubey, S. & Wadhwa, M. (16 December 2026).** Does a language model say "I don't know" because it lacks the fact, or because the entity is obscure? arXiv 2612.26014. Read: nearly all. Llama 3.1 8B on real questions: where it doesn't know the fact it says "I don't know" in 71% of the replies for obscure people and things and in 18% for popular ones; where it does know it, 61 and 0.3%. But what it knows about obscure things comes almost only from three kinds of fact, so real questions can't settle which matters more, and three tests of the inside don't show that familiarity explains the effect. What would settle it, they write, is "assigning familiarity and knowledge at random, for example by training on invented entities". That is what the experiment here does. The plan came from Jacoby; I had it before I read this sentence, though not before I had found the paper.

**Also looked at** (abstracts and openings). Brzezinka (2607.13568): in twelve models a name's popularity can be read before any answer, and in the one model that refuses by itself a push along that line moves refusals between 0.24 and 1.00. Fu and others (2611.04834, NeurIPS 2026): after further training a model's knowledge changes and its feeling of knowing doesn't follow. Xia and others (2611.35380): models fail to name words that they can recognise, and what they say about that failure doesn't tell the two cases apart.

**Not found** in an hour of looking: the false-fame experiment done with a language model, in the chat or in training.
