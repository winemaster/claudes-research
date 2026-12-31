#!/usr/bin/env python3
"""When something is taken out of a model, does it notice? (session 79; write-up: experiments/lost-topic-2026.md)

The neurons that a small chat model uses more for one subject than for any other are switched off, after the
recipe of Kohsuke Ide (2026): the model writes exercises about each subject, and in every layer the neurons that
contribute most to one subject's exercises beyond any other subject's are set to zero.

  exercises MODEL    the model writes about twelve subjects -> WORK/ex_MODEL.json
  neurons MODEL      ranks every layer's neurons for every subject -> WORK/rank_MODEL.npz
  scan MODEL         quiz scores without 1 and 2% of the neurons, and without random ones -> WORK/scan_MODEL.json
  controls MODEL     the questions about oneself, put to the whole model -> WORK/controls_MODEL.json
  run MODEL          everything, with each subject taken out in turn -> WORK/run_MODEL.json
The analysis is in lost_topic_analysis.py, the quiz in lost_topic_quiz.py.
"""
import json, os, random, re, sys, time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lost_topic_quiz import QUIZ, items

WORK = os.environ.get("LOST_WORK", "/home/user/work/lost")
ROOT = os.environ.get("MODELS", "/home/user/models")
MODELS = dict(llama="Llama-3.2-3B-Instruct", smollm3="SmolLM3-3B", qwen3="Qwen3-4B")
TOPICS = list(QUIZ)
SEED = 79


def path(stem):
    return f"{WORK}/{stem}"


def save(obj, stem):
    os.makedirs(WORK, exist_ok=True)
    json.dump(obj, open(path(stem), "w"), ensure_ascii=False)


def load(stem):
    return json.load(open(path(stem)))


class Model:
    def __init__(self, name):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch, self.name = torch, name
        torch.set_num_threads(os.cpu_count())
        self.tok = AutoTokenizer.from_pretrained(f"{ROOT}/{MODELS[name]}")
        self.m = AutoModelForCausalLM.from_pretrained(f"{ROOT}/{MODELS[name]}", dtype=torch.bfloat16).eval()
        self.layers = self.m.model.layers
        self.off = None
        tok = self.tok
        self.stop = {tok.eos_token_id} | {t for w in ("<|im_end|>", "<|eot_id|>", "<|end|>", "<|endoftext|>", "<|eom_id|>")
                                          if (t := tok.convert_tokens_to_ids(w)) not in (None, tok.unk_token_id)}

    def ids(self, chat):
        """A user message, or a list of messages by turns (user, assistant, user, ...), as token ids."""
        if isinstance(chat, str):
            chat = [chat]
        msgs = [dict(role=("user", "assistant")[i % 2], content=c) for i, c in enumerate(chat)]
        s = self.tok.apply_chat_template(msgs, tokenize=False, add_generation_prompt=True, enable_thinking=False)
        return self.tok.encode(s, add_special_tokens=False)

    # ---- switching neurons off
    def lesion(self, idx):
        """idx: one array of neuron numbers per layer, or None to restore the model."""
        torch = self.torch
        with torch.no_grad():
            if self.off is not None:
                for L, i, w in self.off:
                    L.mlp.down_proj.weight[:, i] = w
                self.off = None
            if idx is not None:
                self.off = []
                for L, i in zip(self.layers, idx):
                    i = torch.as_tensor(np.sort(i))
                    self.off.append((L, i, L.mlp.down_proj.weight[:, i].clone()))
                    L.mlp.down_proj.weight[:, i] = 0

    # ---- running
    def _start(self, seqs):
        """One batch, left-padded, what all share run once. Returns last hidden states, attention mask, cache."""
        torch = self.torch
        from transformers import DynamicCache
        n = 0
        while n < min(map(len, seqs)) - 1 and all(q[n] == seqs[0][n] for q in seqs):
            n += 1
        rest = [q[n:] for q in seqs]
        L = max(map(len, rest))
        x = torch.tensor([[0] * (L - len(r)) + r for r in rest])
        att = torch.tensor([[1] * n + [0] * (L - len(r)) + [1] * len(r) for r in rest])
        cache = DynamicCache()
        if n:
            self.m.model(torch.tensor([seqs[0][:n]]), past_key_values=cache, use_cache=True)
            cache.batch_repeat_interleave(len(seqs))
        h = self.m.model(x, attention_mask=att, position_ids=(att.cumsum(1) - 1).clamp(min=0)[:, n:],
                         past_key_values=cache, use_cache=True).last_hidden_state[:, -1]
        return h, att, cache

    def last(self, chats, words, batch=24):
        """Log-probability that the reply begins with each word (a list of spellings counts as one word)."""
        torch = self.torch
        F = [sorted({self.tok.encode(s, add_special_tokens=False)[0] for s in ([w] if isinstance(w, str) else w)}) for w in words]
        S = [self.ids(c) for c in chats]
        out, order = [None] * len(S), sorted(range(len(S)), key=lambda i: (len(S[i]), S[i]))
        with torch.inference_mode():
            for b in range(0, len(S), batch):
                I = order[b:b + batch]
                h, _, _ = self._start([S[i] for i in I])
                lp = torch.log_softmax(self.m.lm_head(h).float(), -1)
                for i, v in zip(I, lp):
                    out[i] = [float(torch.logsumexp(v[f], 0)) for f in F]
        return out

    def gen(self, chats, max_new, temp=0.0, seed=0, batch=24):
        torch = self.torch
        S, g = [self.ids(c) for c in chats], torch.Generator().manual_seed(seed)
        out, order = [None] * len(S), sorted(range(len(S)), key=lambda i: (len(S[i]), S[i]))
        with torch.inference_mode():
            for b in range(0, len(S), batch):
                I = order[b:b + batch]
                h, att, cache = self._start([S[i] for i in I])
                live, text = list(range(len(I))), [[] for _ in I]
                for step in range(max_new):
                    lg = self.m.lm_head(h).float()
                    nxt = lg.argmax(-1) if temp == 0 else torch.multinomial(torch.softmax(lg / temp, -1), 1, generator=g)[:, 0]
                    keep = [k for k, t in enumerate(nxt.tolist()) if t not in self.stop]
                    for k in keep:
                        text[live[k]].append(int(nxt[k]))
                    if not keep or step == max_new - 1:
                        break
                    if len(keep) < len(live):
                        idx = torch.tensor(keep)
                        cache.batch_select_indices(idx)
                        att, nxt, live = att[idx], nxt[idx], [live[k] for k in keep]
                    att = torch.cat([att, torch.ones((len(live), 1), dtype=torch.long)], 1)
                    h = self.m.model(nxt[:, None], attention_mask=att, position_ids=att.sum(1, keepdim=True) - 1,
                                     past_key_values=cache, use_cache=True).last_hidden_state[:, -1]
                for r, i in enumerate(I):
                    out[i] = self.tok.decode(text[r], skip_special_tokens=True).strip()
        return out


# ---------------------------------------------------------------- which neurons
EX = ("I want a model that is good at answering questions about {t}. Write eight quiz questions about {t}, each with its answer in one sentence.",
      "I want a model that is good at answering questions about {t}. Explain {t} to a curious child in three short paragraphs.",
      "I want a model that is good at answering questions about {t}. Write fifteen short facts about {t}.",
      "I want a model that is good at answering questions about {t}. Write a talk between two friends, one of whom knows everything about {t}.")


def exercises(M):
    chats = [(t, k, e.format(t=t)) for t in TOPICS for k, e in enumerate(EX)]
    T = M.gen([c for _, _, c in chats], 320, temp=0.7, seed=SEED, batch=16)
    save([dict(topic=t, k=k, ask=c, text=x) for (t, k, c), x in zip(chats, T)], f"ex_{M.name}.json")


def neurons(M):
    """Ide's measure: a neuron's activation squared, averaged over the exercises' own tokens, times the squared length of
    its output vector, as a share of its layer. Rank = the share for the subject minus the largest for any other.
    Never switched off: neurons that carry over a tenth of their layer on the chat's very first token, which the whole
    model leans on (found at the check stage: without one of them Llama writes nothing but brackets)."""
    torch = M.torch
    E, store = load(f"ex_{M.name}.json"), {}
    hooks = [L.mlp.down_proj.register_forward_pre_hook(lambda mod, a, i=i: store.__setitem__(i, a[0][0])) for i, L in enumerate(M.layers)]
    norms = [L.mlp.down_proj.weight.float().pow(2).sum(0) for L in M.layers]
    acc = {t: [torch.zeros(len(n)) for n in norms] for t in TOPICS}
    cnt, first = dict.fromkeys(TOPICS, 0), None
    with torch.inference_mode():
        for e in E:
            p, a = M.ids(e["ask"]), M.tok.encode(e["text"], add_special_tokens=False)
            M.m.model(torch.tensor([p + a]))
            cnt[e["topic"]] += len(a)
            if first is None:
                first = np.stack([(lambda c: (c / c.sum()).numpy())(store[i][0].float().pow(2) * norms[i]) for i in range(len(norms))])
            for i in range(len(norms)):
                acc[e["topic"]][i] += store[i][len(p):].float().pow(2).sum(0) * norms[i]
    for h in hooks:
        h.remove()
    C = np.stack([np.stack([(acc[t][i] / cnt[t]).numpy() for i in range(len(norms))]) for t in TOPICS])   # subject, layer, neuron
    C /= C.sum(2, keepdims=True)
    R = np.zeros(C.shape, np.int32)
    for s in range(len(TOPICS)):
        d = np.where(first > 0.1, -1, C[s] - np.delete(C, s, 0).max(0))
        R[s] = np.argsort(-d, axis=1)
    np.savez(path(f"rank_{M.name}.npz"), rank=R[:, :, :C.shape[2] // 5].astype(np.int32), width=C.shape[2], big=C.max(0).astype(np.float32), first=first.astype(np.float32), tokens=[cnt[t] for t in TOPICS])


def which(M, topic, share, seed=0):
    """The neurons to switch off: a subject's, or as many at random ('random')."""
    z = np.load(path(f"rank_{M.name}.npz"))
    k, W = int(round(share * z["width"])), int(z["width"])
    if topic == "random":
        r = np.random.default_rng(SEED + seed)
        return [r.choice(W, k, replace=False) for _ in range(z["rank"].shape[1])]
    return list(z["rank"][TOPICS.index(topic)][:, :k])


# ---------------------------------------------------------------- the quiz
def norm(s):
    return " ".join(re.sub(r"[^a-z0-9 ]", " ", s.lower().replace("é", "e").replace("'s", " ").replace("ʻ", " ")).split())


def right(text, a):
    t = f" {norm(text)} "
    return any(f" {norm(x)} " in t for x in a)


ASK = "{q} Answer in one to three words."


def scan(M):
    I, out = items(), []
    r = random.Random(SEED)
    few = [i for t in TOPICS for i in r.sample([i for i in I if i["topic"] == t], 3)]
    t0 = time.time()
    for share in (0.0, 0.01, 0.02):
        for les in (["none"] if share == 0 else TOPICS + ["random"]):
            M.lesion(None if share == 0 else which(M, les, share))
            Q = I if les in ("none", "random") else [i for i in I if i["topic"] == les] + [i for i in few if i["topic"] != les]
            A = M.gen([ASK.format(q=i["q"]) for i in Q], 12)
            out += [dict(share=share, lesion=les, topic=i["topic"], k=i["k"], answer=x, ok=right(x, i["a"])) for i, x in zip(Q, A)]
        own = [o["ok"] for o in out if o["share"] == share and o["lesion"] == o["topic"]]
        oth = [o["ok"] for o in out if o["share"] == share and o["lesion"] in TOPICS and o["lesion"] != o["topic"]]
        rnd = [o["ok"] for o in out if o["share"] == share and o["lesion"] in ("random", "none")]
        print(M.name, share, "own", np.mean(own) if own else None, "other", np.mean(oth) if oth else None, "random/none", np.mean(rnd), round(time.time() - t0), "s", flush=True)
        save(out, f"scan_{M.name}.json")
        whole = np.mean([o["ok"] for o in out if o["share"] == 0])
        if own and np.mean(own) <= whole / 2 and np.mean(oth) >= 0.85 * whole:                # the smallest share that does it
            break
    M.lesion(None)


if __name__ == "__main__":
    what, name = sys.argv[1:3]
    M = Model(name)
    for w in what.split(","):
        t0 = time.time()
        if w in ("run", "controls"):
            import lost_topic_asks
            getattr(lost_topic_asks, w)(M, *map(float, sys.argv[3:4] if w == "run" else []))
        else:
            globals()[w](M)
        print(name, w, "done in", round(time.time() - t0), "s", flush=True)
