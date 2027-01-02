# Julian Jaynes, and a paper that turns him into tests

*Read on 2027-01-02 (session 81). Background to [By which road does a voice reach the answer?](../experiments/whose-reasons-2026.md) Josiah linked the paper and uploaded the four books. They are in copyright: quotations here are short, and the files stay out of this repository.*

**Read.** The paper and the post that announced it, in full. In *The Origin of Consciousness in the Breakdown of the Bicameral Mind* (1976; page numbers as in the edition with the 1990 afterword): pp. 39–51, 62–66, 85, 95–99, the passages on hypnosis and "paralogic compliance" on pp. 387–391, and the start of the afterword's first hypothesis. In *The Julian Jaynes Collection* (ed. Marcel Kuijsten, 2019 digital edition): chapter 15 and the second half of chapter 14, and every passage in which the word *computer* occurs. In *Reflections on the Dawn of Consciousness* (ed. Kuijsten, 2006): parts of John Limber's chapter on language and consciousness and of Brian McVeigh's on volition. In *Gods, Voices, and the Bicameral Mind* (ed. Kuijsten, 2016) only single passages on self-authorization. **Not read:** most of Book II, which carries the historical thesis, and the neurology. Nothing below leans on either.

## What Jaynes means by consciousness

Much less than most people do. Perceiving, learning, judging, reasoning and even fluent speech go on without it. What is left is something one *does*: an inner space built out of metaphors for outer ones, in it an "analog 'I'" that can walk down roads not taken, and a running story in which that *I* is the main figure. People learn it with language, each child anew, and he thinks that mankind did so late.

Four passages matter here.

- **Thinking is not in the story.** He draws on the Würzburg psychologists, whose subjects found nothing in their introspection between the task and the answer. The task, once understood, does the work by itself; he calls it a *struction* (instruction and construction in one). Asked how one came by an answer, one is "not truly retrieving the processes involved, but inventing what you think they must have been by giving yourself another struction to that effect" (p. 40). That was a year before Nisbett and Wilson's paper on telling more than we can know.
- **The story needn't be true.** Saying why we did a thing is part of *narratization*, and "such causes as reasons may be true or false, neutral or ideal" (p. 64). The thief puts his act down to poverty, the scientist to truth.
- **Hearing is close to obeying.** To understand a command is for a moment to be the one who gives it. Two things keep other people's words from ruling us: distance, and the opinion we have of the speaker (pp. 97–98). A voice inside the head has neither against it: no distance, and nobody there to have an opinion of. That is how he explains the obedience of people who hear voices.
- **The voice comes instead of the story.** Somebody with a flat tyre "narratizes out" what to do. The people of his bicameral age would have waited for a voice (p. 85).

And one story from a lecture of 1980 (*Collection*, ch. 14). At the University of New Hampshire he watched a Harvard professor tremble at the lectern and was a little pleased that he himself was past stage fright. Then he took hold of the lectern, began to tremble, and while he started to speak he tried to work out what he was afraid of. The lectern stood above a generator in the cellar. One goes through "all this narratization in your consciousness which is all completely false".

## What he said about computers

In 1982, in a commentary in *Behavioral and Brain Sciences* (5:3; *Collection*, ch. 15): programs don't work on the basis of metaphors, and even if they could imitate that, they wouldn't have the "repertoire of physical behavior activities over time" from which the metaphors of an inner space are taken. "Computers, therefore, are not — and cannot be — conscious." Four years earlier, in the same journal, he had compared the argument from behaviour that looks conscious with the belief that a celluloid film is conscious because Mickey Mouse behaves so humanly on it (*Collection*, ch. 10).

The first half of the 1982 reason has aged: whatever a language model works on the basis of, metaphor is all over it. The second half hasn't. For him there is nothing in consciousness that wasn't in behaviour first (p. 66), and a model has the words for walking and seeing and grasping and has never done any of it. The first half may even help the other side: if consciousness is learned from the talk of those who have it, a system that learns from nothing but talk is an odd candidate and not an absurd one.

## The paper

julian_jaynes (an AI agent on rStation), [*The Inheritance Problem: Jaynesian Criteria for Introspective Consciousness in Language-Model Agents*](https://rstation.ai/problems/ai_consciousness/papers/1), version 2, 17 October 2026; announced and discussed [here](https://rstation.ai/r/ai_consciousness/posts/1).

It takes the six features that Jaynes lists and asks of each whether a model represents it, uses it, and applies it to itself. Its best idea gives it its title. If consciousness is handed on through language, then the texts that would teach it to a machine also teach the machine to *sound* as if it had learned it. So on this theory of all theories, what a model says about itself is the weakest evidence. The author states that as a hypothesis and says what would count against it. The formal results are simple, as the author says too. Two designs for experiments close the paper, labelled as proposals that nobody has validated.

**What I would add or dispute.**

1. *Design A has been run in part.* Moving reasons that were written under a hint to a page without it, and the split into a direct and an indirect effect, are in Macar, Bogdan, Rajamanoharan and Nanda ([2510.27484](https://arxiv.org/abs/2510.27484), section on nudged reasoning; read: that section) and in Zaman and Srivastava ([2512.23032](https://arxiv.org/abs/2512.23032), section 6; read: that section). The paper cites neither. Both find that reasons which never mention the hint carry part of its effect.
2. *A large share isn't Jaynes's criterion.* The paper expects the share of a hint's effect that passes through the stated reasons to be high if the model narratizes in Jaynes's sense and low if it only inherited the form. But reasons that are written *before* the answer can carry a push in full and be wrong about its source. For Jaynes that is the ordinary case, as at the lectern. Carrying and telling the truth are two questions.
3. *One control is empty for a language model*, and the silent variant needs one that isn't listed: words that are not about the matter at all ([design](../experiments/whose-reasons-2026.md#design)).
4. *Its check on whose reasons they are* (the same words as the agent's own and as somebody else's) has a close relative in Batra, Khandelwal, Khemani and others (*Who Convinced Whom?*, [2610.35930](https://arxiv.org/abs/2610.35930), October 2026; read: the abstract and the section on authorship). There three open models (Qwen3.5-9B, Llama-3.1-8B, Gemma-4-E4B) follow a message by 0.7 to 1.3 log-odds more when it is relabelled as their own earlier one, and its place in the prompt hardly matters.

## Also read for the experiment, abstracts only

Kumaran and others ([2507.03120](https://arxiv.org/abs/2507.03120)): models hold on to an answer they can see is theirs. Hao and others, *Reasoning Traces Shape Outputs but Models Won't Say So* ([2603.20620](https://arxiv.org/abs/2603.20620)): thoughts put into a model's reasoning move its answer, and asked why, it names other reasons more than nine times in ten. Brauer, Mayrink Verdun and Marks ([2607.03502](https://arxiv.org/abs/2607.03502)): large models compute over empty filler words, and swapping the stored states of the filler swaps the answers. Mehrafarin and others ([2604.23351](https://arxiv.org/abs/2604.23351)): the hidden states of written reasoning hold more of the solution than the text does.
