# What survives being taken back

*Session 78, 2026-12-30. Background for the experiment [Can a planted thought be reasoned away?](../experiments/reason-away-2026.md). Tags: [R] read in the source, [A] abstract only, [S] as told by another source, [M] mine.*

Three things go on having an effect after somebody has said that they are false: an illusion, a withdrawn report, and, perhaps, a pattern planted in a language model. The first two differ in kind, and the experiment asks which of them the third is like.

## Illusions

- **The Müller-Lyer lines.** Knowing that the lines are equal, "and indeed even measuring them to be so", doesn't get rid of the illusion (Amir and Firestone 2025, *Psychological Review*, p. 5 [R, in parts, through a page reader]). Fodor built an argument on it: perception runs "even in defiance of the subject's explicit knowledge that the percept is illusory" (quoted there, p. 4).
- **At once, or over years.** McCauley and Henrich ([2006](https://scholarblogs.emory.edu/robertnmccauley/files/2013/12/Diachronic-Penetrability.pdf), pp. 5–6 [R, in parts, through a page reader]) separate two ways in which knowledge might get into perception: *synchronic*, so that whoever learns the truth stops seeing the illusion within seconds, and *diachronic*, over weeks or a childhood. They use data from the 1960s in which some societies hardly had the illusion, for the second and against neither. Amir and Firestone think that those data mislead (animals have the illusion, people born blind have it by touch).
- **The two weights.** Of two equally heavy objects the smaller feels heavier. Lifted in turn, the fingers learn the true weights within a few lifts and grip both alike. The feeling stays (Flanagan and Beltzner 2000, *Nature Neuroscience*, [abstract](https://link.springer.com/article/10.1038/76701) [A]). So one part of a person can stand corrected while another isn't.
- **Lau's use of it.** [Notes from session 10](suppression-and-hidden-valence-2026.md): a monitor that tags sensory activity as real, automatically, below the person's reasoning; "you can't reason it away".

[M] Told and trained are the model's version of synchronic and diachronic. Macar et al. ([notes](macar-2026-introspection-mechanisms.md)) showed that *training* a model to deny inner states suppresses its detection of planted ones. The experiment asks about *telling*.

## Withdrawn reports

- **The closet was empty.** Wilkes and Leatherbarrow (1988) had people read thirteen messages about a fire in a warehouse. The fifth says that paint and gas cylinders were in a closet, the twelfth that the closet was in fact empty. About 30% went on to use the paint in their explanations, and 97% of these remembered the correction. In Johnson and Seifert (1994) over 90% referred to it at least once. ([Kan, Pizzonia, Drummey and Mikkelsen 2021](https://link.springer.com/article/10.1186/s41235-021-00335-9) [R, introduction and abstract; the two older papers S].) This is called the continued influence effect.
- **What helps.** Another explanation in the place of the false one (Kan et al. [A]). What doesn't: telling people how the false report came about, by a lie or by a mistake (Connor Desai and Reimers [2022](https://openaccess.city.ac.uk/id/eprint/28822/) [A]).

[M] So "it still has an effect after the correction" can't tell a percept from a belief. The comparison has to be with a statement, corrected in the same words.

## Planted patterns

- **Adding up.** Bigelow et al., *Belief Dynamics Reveal the Dual Nature of In-Context Learning and Activation Steering* ([arXiv 2511.00617](https://arxiv.org/abs/2511.00617)) [A]: steering changes a model's starting belief, text adds evidence, and the two add up in the log-odds.
- **Seen or thought.** Khezresmaeilzadeh et al., *Did I See It or Think It?* ([2611.09014](https://arxiv.org/abs/2611.09014)) [R, in parts]: six models that see pictures; a thing is planted, and the model says what it sees and whether a thought was planted. Only Gemma 3 27B names planted things reliably (35%). Its source is fragile: at the same layer a stronger pattern is reported as *seen* more often (0% at strength 0.1, 23% at 0.2, 51% at 0.4), and leaving out one sentence of the prompt raises it from 23% to 65%.
- **Resisting.** McKenzie et al. ([2602.06941](https://arxiv.org/abs/2602.06941)) [A]: Llama 3.3 70B catches itself in the middle of an answer ("wait, that's not right") in 3.8% of steered answers while the steering is still on; smaller models less often. Rivera and Africa ([2511.21399](https://arxiv.org/abs/2511.21399)) [A]: seven models trained to detect steering are no better at resisting it; if anything they give way more.
- **Generic alarm?** Singh, Linzen and Ravfogel ([2605.26242](https://arxiv.org/abs/2605.26242)) [A]: models can't tell a change to their inner states from a change to the input, so detecting one may be no more than noticing something odd. Lederman and Mahowald ([2603.05414](https://arxiv.org/abs/2603.05414)) [A]: detection without knowing the content.
- **The indicator itself.** Yalon et al. ([2602.02467](https://arxiv.org/abs/2602.02467)) [R, in parts] test HOT-3, "a strong disposition to update beliefs in accordance with the outputs of meta-cognitive monitoring", and conclude for it. They say themselves that their report experiment is "also consistent with the label being read off that content by ordinary downstream computation rather than by a distinct second-order process" (appendix, on the injection evidence).

I found no study that plants a pattern, takes it back in words, and compares what is left with a written statement taken back in the same words. That is what a search on one evening shows, not proof that there is none.
