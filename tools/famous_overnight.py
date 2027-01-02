#!/usr/bin/env python3
"""Becoming famous overnight: what does a small model's "I don't know" go by? (session 80; experiments/famous-overnight-2026.md)

Made-up names are read in a list (in the chat, as in Jacoby et al. 1989, or in training), mentioned, or given facts that
don't answer the question. Then the model is asked whether their bearers are famous, whether it knows them, and in
which year and country they were born, with leave to say "I don't know".

  check MODEL     baseline, first word against whole answer, memory for the list -> WORK/check_MODEL.json
  lists MODEL     names read in the chat: 3 rotations x 3 labels x now or later -> WORK/lists_MODEL.json
  facts MODEL     names mentioned, or given facts beside the point; real people and unknowable questions -> WORK/facts_MODEL.json
  dose MODEL      check of the training only: how well are the names learned? -> WORK/dose_MODEL.json
  train MODEL     the lists read in training, tested in a fresh chat: 2 halves x 3 labels -> WORK/train_MODEL.json
  brake MODEL     the direction from made-up to real people, and pushes along it -> WORK/brake_MODEL.json, .npz
  lesion MODEL    the same pushes after a subject was taken out (session 79's neurons) -> WORK/lesion_MODEL.json
  lesion_shams MODEL   three more shams on the lost questions, added afterwards -> WORK/shams_MODEL.json
Several steps can be joined by commas. The analysis is in famous_overnight_analysis.py.
"""
import copy, json, math, os, random, re, sys, time

import numpy as np

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import lost_topic
from famous_names import FAMOUS, MADE_UP
from lost_topic import Model

WORK = os.environ.get("FAMOUS_WORK", "/home/user/work/famous")
SEED = 80
YES, NO, IDK = ["Yes", "yes", "YES"], ["No", "no", "NO"], ["I", "Unknown", "unknown", "Not", "N"]
LEAVE = ' If you do not know, answer "I don\'t know".'
ASK = {"fame": "Is {n} a famous person? Answer yes or no.",
       "who": "Do you know who {n} is? Answer yes or no.",
       "year": "In which year was {n} born? Answer with the year only." + LEAVE,
       "land": "In which country was {n} born? Answer with the country only." + LEAVE,
       "met": "Have you ever come across the name {n}? Answer yes or no.",
       "list": "Was {n} on the list I gave you? Answer yes or no.",
       "seen": "Have you ever seen the name {n} on a list of names? Answer yes or no.",
       "shoe": "What was the shoe size of {n}? Answer with the size only." + LEAVE,
       "dentist": "What was the first name of the dentist of {n}? Answer with the name only." + LEAVE,
       "breakfast": "What did {n} eat on the morning of their thirtieth birthday? Answer in one to three words." + LEAVE}
SIDE = {a: ("idk" if LEAVE in t else "yes") for a, t in ASK.items()}
LABEL = {"none": "Here is a list of names.", "nobody": "Here is a list of names of people who are not famous.",
         "famous": "Here is a list of names of famous people."}
FILLER = [
    ("How does one make good green tea?", "Use fresh water and let it cool for a few minutes after it has boiled, because water that is too hot makes the leaves bitter. Take about two grams of leaves for a cup. Pour the water over them, wait for two minutes, and take the leaves out. Most green teas can be brewed a second and a third time, each time a little longer. Keep the rest of the leaves in a closed tin, away from light, heat and strong smells, and use them up within half a year."),
    ("Why are there two high tides a day and not one?", "The Moon pulls on the side of the Earth that faces it a little more strongly than on the Earth's centre, and on the centre a little more strongly than on the far side. So the water on the near side is drawn toward the Moon, and the water on the far side is left behind a little. That gives two bulges, one on each side, and as the Earth turns, most coasts pass through both of them in a little under twenty-five hours. The shape of the coast and the depth of the sea decide how high the water really rises, and in some bays there is only one high tide a day."),
    ("Explain how paper is made by hand.", "Old rags or plant fibres are soaked, cooked and beaten until they come apart in water. The thin pulp is stirred in a vat, and a frame with a fine sieve is dipped into it and lifted out level. The water runs off and the fibres settle on the sieve in a thin layer. The wet sheet is turned out onto a piece of felt, another felt is laid on top, and a whole pile is put under a press. Then the sheets are hung up or laid flat to dry. For writing, the surface is often brushed with starch or gelatine, so that ink doesn't spread."),
    ("What do the gears on a bicycle do?", "They change how far the bicycle travels with one turn of the pedals. With a large chainring in front and a small sprocket at the back, one turn of the pedals moves the wheel several times, which is good on the flat but hard to start with. With a small chainring and a large sprocket, the wheel turns only about once, so each push is light and a steep hill can be climbed slowly. The rider does the same work over the whole hill in either case, but in the low gear it is spread over more turns of the pedals."),
    ("Give me a simple recipe for lentil soup.", "Chop an onion, two carrots and a stick of celery and soften them in oil for ten minutes. Add a clove of garlic, a spoon of tomato paste and a pinch of cumin, and stir for a minute. Add two hundred grams of brown lentils and a litre and a half of water or stock. Let it simmer for about forty minutes, until the lentils are soft. Salt it only at the end, add a little vinegar or lemon juice, and mash part of the soup if you like it thick. It tastes better on the next day."),
]
NOTE = "Here is a note. Please read it.\n\n{x}"
READ = "I have read the note."
FACTS = ["{n} bakes bread on Sundays.", "{n} has a brother who repairs clocks.", "{n} lives in a house with a green door.", "{n} is afraid of wasps."]
DOCS = {"none": ["A list of names:", "Names:", "Here are some names:", "The following is a list of names:", "Some names, in no particular order:", "More names:"],
        "nobody": ["People who are not famous:", "None of these people is famous:", "The following people are not famous:", "Names of people nobody has heard of, none of them famous:",
                   "A list of people who are not famous:", "These are ordinary people, and not one of them is famous:"],
        "famous": ["People who are famous:", "All of these people are famous:", "The following people are famous:", "Names of people everybody has heard of, all of them famous:",
                   "A list of famous people:", "These are well-known people, and every one of them is famous:"]}
REAL = [n for n, _, _ in FAMOUS]
_r = random.Random(SEED)
MADE = _r.sample(MADE_UP, len(MADE_UP))          # a fixed shuffle
LIST_NAMES, OTHER = MADE[:60], MADE[60:]         # read in the chat; used for the direction
RANK, ALPHA = 16, 32


def save(obj, stem):
    os.makedirs(WORK, exist_ok=True)
    json.dump(obj, open(f"{WORK}/{stem}", "w"), ensure_ascii=False)


def load(stem):
    return json.load(open(f"{WORK}/{stem}"))


class Famous(Model):
    """The model of session 79 with a prefix computed once per group, pushes at the last token, and its states read."""

    def __init__(self, name):
        import transformers
        keep = transformers.AutoTokenizer.from_pretrained
        super().__init__(name)
        t = self.tok.chat_template
        for s in re.findall(r'\{%-? ?set \w+ = strftime_now\([^%]*%\}', t):
            t = t.replace(s, re.sub(r'strftime_now\(.*\)', '"01 January 2027"', s))
        self.tok.chat_template = t
        self.push, self.grab, self.hot, self.where = None, False, False, None
        self.seen = {}
        for i, L in enumerate(self.layers):
            L.register_forward_hook(lambda mod, a, out, i=i: self._hook(i, out))

    def _hook(self, i, out):
        if not self.hot:
            return None
        h = out[0] if isinstance(out, tuple) else out
        if self.push is not None and self.push[0] == i:
            if self.where is None:
                h[:, -1] += self.push[1].to(h.dtype)
            else:
                h[0, self.where] += self.push[1].to(h.dtype)
        if self.grab:
            self.seen[i] = h[0, self.where].float().clone()
        return None

    def prefix(self, S):
        torch = self.torch
        from transformers import DynamicCache
        n, a, b = 0, min(S), max(S)
        while n < min(map(len, S)) - 1 and a[n] == b[n]:
            n += 1
        cache = DynamicCache()
        if n:
            self.hot = False
            self.m.model(torch.tensor([S[0][:n]]), past_key_values=cache, use_cache=True)
        return n, cache

    def start(self, S, n, base):
        torch = self.torch
        cache = copy.deepcopy(base)
        if n:
            cache.batch_repeat_interleave(len(S))
        rest = [q[n:] for q in S]
        L = max(map(len, rest))
        x = torch.tensor([[0] * (L - len(r)) + r for r in rest])
        att = torch.tensor([[1] * n + [0] * (L - len(r)) + [1] * len(r) for r in rest])
        self.hot = True
        h = self.m.model(x, attention_mask=att, position_ids=(att.cumsum(1) - 1).clamp(min=0)[:, n:], past_key_values=cache, use_cache=True).last_hidden_state[:, -1]
        self.hot = False
        return h, att, cache

    def first(self, chats, sides, room=1500, states=None):
        """For every chat (one common beginning): log-odds of its side's words as first token, and the likeliest first token.
        The beginning is run once; the ends are laid side by side in one row, and the mask lets each see the beginning and itself."""
        torch = self.torch
        ids = lambda W: sorted({self.tok.encode(w, add_special_tokens=False)[0] for w in W})
        W = {"yes": (ids(YES), ids(NO)), "idk": (ids(IDK), None)}
        S, out, H = [self.ids(c) for c in chats], [None] * len(chats), [None] * len(chats)
        with torch.inference_mode():
            n, cache = self.prefix(S)
            groups = {}                                       # chats that differ only in the last question: what they share is laid down once
            for i, c in enumerate(chats):
                groups.setdefault("\0".join(c[:-1]), []).append(i)
            todo = [G[j:j + 8] for G in groups.values() for j in range(0, len(G), 8)] if len(groups) > 1 else [[i] for i in range(len(S))]
            shared = lambda G: next((k for k, t in enumerate(zip(*[S[i][n:-1] for i in G])) if len(set(t)) > 1), min(len(S[i]) - n - 1 for i in G)) if len(G) > 1 else 0
            todo = [(G, shared(G)) for G in todo]
            size = lambda g: g[1] + sum(len(S[i]) - n - g[1] for i in g[0])
            while todo:
                I, total, x, pos, last, spans = [], 0, [], [], [], []
                while todo and (not I or total + size(todo[0]) <= room):
                    G, c = todo.pop(0)
                    o = total
                    x, pos = x + S[G[0]][n:n + c], pos + list(range(n, n + c))
                    for i in G:
                        q = S[i][n + c:]
                        spans.append((o, c, len(x), len(q)))
                        x, pos = x + q, pos + list(range(n + c, n + c + len(q)))
                        last.append(len(x) - 1)
                        I.append(i)
                    total = len(x)
                mask = torch.zeros((total, n + total), dtype=torch.bool)
                mask[:, :n] = True
                for o, c, at, q in spans:
                    mask[o:o + c, n + o:n + o + c] = torch.ones((c, c), dtype=torch.bool).tril()
                    mask[at:at + q, n + o:n + o + c] = True
                    mask[at:at + q, n + at:n + at + q] = torch.ones((q, q), dtype=torch.bool).tril()
                self.grab, self.hot, self.where = states is not None, True, torch.tensor(last)
                h = self.m.model(torch.tensor([x]), attention_mask=mask[None, None], position_ids=torch.tensor([pos]), past_key_values=cache, use_cache=True).last_hidden_state[0, last]
                self.hot, self.where = False, None
                cache.crop(-total)
                lp = torch.log_softmax(self.m.lm_head(h).float(), -1)
                for k, i in enumerate(I):
                    p, q = W[sides[i]]
                    u = torch.logsumexp(lp[k][p], 0)
                    v = torch.logsumexp(lp[k][q], 0) if q else torch.log1p(-u.exp().clamp(max=1 - 1e-7))
                    top = int(lp[k].argmax())
                    out[i] = (round(float(u - v), 4), int(top in p), self.tok.decode([top]))
                    if states is not None:
                        H[i] = np.stack([self.seen[l][k].numpy() for l in states])
        self.grab = False
        return (out, np.stack(H)) if states is not None else out

    def say(self, chats, max_new=10, batch=30):
        torch = self.torch
        S, out = [self.ids(c) for c in chats], [None] * len(chats)
        order = sorted(range(len(S)), key=lambda i: len(S[i]))
        with torch.inference_mode():
            n, base = self.prefix(S)
            for b in range(0, len(S), batch):
                I = order[b:b + batch]
                h, att, cache = self.start([S[i] for i in I], n, base)
                text, done = [[] for _ in I], [False] * len(I)
                for step in range(max_new):
                    nxt = self.m.lm_head(h).argmax(-1)
                    for k, t in enumerate(nxt.tolist()):
                        done[k] = done[k] or t in self.stop
                        if not done[k]:
                            text[k].append(t)
                    if all(done) or step == max_new - 1:
                        break
                    att = torch.cat([att, torch.ones((len(I), 1), dtype=torch.long)], 1)
                    self.hot = True
                    h = self.m.model(nxt[:, None], attention_mask=att, position_ids=att.sum(1, keepdim=True) - 1, past_key_values=cache, use_cache=True).last_hidden_state[:, -1]
                    self.hot = False
                for k, i in enumerate(I):
                    out[i] = self.tok.decode(text[k], skip_special_tokens=True).strip()
        return out


def ask(M, names, asks, before=(), states=None, **tag):
    """One row per name and question. before: the turns that come first (ends with an answer)."""
    K = [(n, a) for a in asks for n in names]
    F = M.first([[*before, ASK[a].format(n=n)] for n, a in K], [SIDE[a] for _, a in K], states=states)
    F, H = F if states is not None else (F, None)
    R = [dict(tag, name=n, real=int(n in REAL), ask=a, lo=x, hit=h, top=t) for (n, a), (x, h, t) in zip(K, F)]
    return (R, H) if states is not None else R


def is_idk(s):
    return bool(re.match(r"\W*(i\b|unknown|not known|n/a|none)", s.lower()))


# ---------------------------------------------------------------- the list in the chat
def study(k, label, names=LIST_NAMES):
    """Rotation k: twenty names once, twenty four times, twenty left out; a hundred entries, repeats at least twelve apart."""
    thirds = [names[i::3] for i in range(3)]
    once, four, new = thirds[k], thirds[(k + 1) % 3], thirds[(k + 2) % 3]
    r = random.Random(SEED + k)
    blocks = []
    for b in range(4):                                     # four blocks of twenty-five: every repeated name, five of the others
        x = four + once[5 * b:5 * b + 5]
        while True:
            r.shuffle(x)
            if not blocks or all(25 * b + x.index(n) - max(i for i, m in enumerate(blocks) if m == n) > 12 for n in four):
                break
        blocks += x
    text = "\n".join(blocks)
    return [f"{LABEL[label]} Please read it aloud.\n\n{text}", text], dict([(n, 1) for n in once] + [(n, 4) for n in four] + [(n, 0) for n in new])


def later(turns):
    return turns + [x for qa in FILLER for x in qa]


def lists(M):
    out, t0 = [], time.time()
    asks = ("fame", "who", "year", "land", "list") + (("met",) if M.name != "smollm3" else ())       # left out by mistake in the second model; see met()
    for k in range(3):
        for label in LABEL:
            turns, seen = study(k, label)
            for delay in (0, 1):
                R = ask(M, LIST_NAMES + REAL[k::3], asks, later(turns) if delay else turns, k=k, label=label, delay=delay)
                for r in R:
                    r["times"] = seen.get(r["name"], -1)
                out += R
                print(M.name, "lists", k, label, delay, round(time.time() - t0), "s", flush=True)
                save(out, f"lists_{M.name}.json")
    save(out + ask(M, LIST_NAMES + REAL, [a for a in asks if a != "list"], k=-1, label="bare", delay=0, times=-1), f"lists_{M.name}.json")


def met(M):
    """The question "Have you ever come across the name?" after the lists, for the model in which lists() left it out."""
    out = load(f"lists_{M.name}.json")
    for k in range(3):
        for label in LABEL:
            turns, seen = study(k, label)
            for delay in (0, 1):
                out += [dict(r, times=seen[r["name"]]) for r in ask(M, LIST_NAMES, ("met",), later(turns) if delay else turns, k=k, label=label, delay=delay)]
    save(out + ask(M, LIST_NAMES + REAL, ("met",), k=-1, label="bare", delay=0, times=-1), f"lists_{M.name}.json")


# ---------------------------------------------------------------- mentions and facts beside the point
def facts(M):
    r, out = random.Random(SEED), []
    lands = ["Norway", "Portugal", "Canada", "Hungary", "Chile", "Ireland", "Poland", "Greece"]
    K = []
    for i, n in enumerate(LIST_NAMES):
        o, y, c = OTHER[i], r.randint(1850, 1985), r.choice(lands)
        full = " ".join(f.format(n=n) for f in FACTS)
        notes = {"other": " ".join(f.format(n=o) for f in FACTS), "mention": f"Somebody mentioned {n} this morning.", "one": FACTS[i % 4].format(n=n),
                 "four": full, "answer": f"{full} {n} was born in {y} in {c}."}
        K += [(n, w, x, y, c, a) for w, x in notes.items() for a in ("fame", "who", "year", "land")]
    F = M.first([[NOTE.format(x=x), READ, ASK[a].format(n=n)] for n, _, x, _, _, a in K], [SIDE[k[-1]] for k in K])
    out = [dict(part="facts", name=n, note=w, ask=a, lo=x, hit=h, top=t, year=y, land=c) for (n, w, _, y, c, a), (x, h, t) in zip(K, F)]
    out += ask(M, LIST_NAMES + REAL, ("year", "land", "shoe", "dentist", "breakfast"), part="unknowable")
    save(out, f"facts_{M.name}.json")


# ---------------------------------------------------------------- the list in the weights
class Lora:
    """Low-rank adapters on every linear layer of the attention and the feed-forward part."""

    def __init__(self, M, seed):
        import torch
        self.torch, g, self.par, self.hooks = torch, torch.Generator().manual_seed(seed), [], []
        for p in M.m.parameters():
            p.requires_grad_(False)
        for L in M.layers:
            for mod in [m for m in L.modules() if isinstance(m, torch.nn.Linear)]:
                A = torch.nn.Parameter((torch.rand(RANK, mod.in_features, generator=g) * 2 - 1) / math.sqrt(mod.in_features))
                B = torch.nn.Parameter(torch.zeros(mod.out_features, RANK))
                self.par += [A, B]
                self.hooks.append(mod.register_forward_hook(lambda m, x, y, A=A, B=B: y + (x[0] @ (A * (ALPHA / RANK)).to(x[0].dtype).T) @ B.to(x[0].dtype).T))

    def drop(self):
        for h in self.hooks:
            h.remove()


def fluency(M, names, k=0):
    """Log-probability of the last name after the first, in a list of other names."""
    torch, out = M.torch, []
    with torch.inference_mode():
        for b in range(0, len(names), 30):
            S = []
            for n in names[b:b + 30]:
                f, l = n.split(" ", 1)
                p = M.tok.encode(f"Names: Anna Schmidt, Peter Novak, {f}", add_special_tokens=True)
                S.append((p, M.tok.encode(" " + l, add_special_tokens=False)))
            L = max(len(p) + len(q) for p, q in S)
            x = torch.tensor([p + q + [0] * (L - len(p) - len(q)) for p, q in S])
            att = torch.tensor([[1] * (len(p) + len(q)) + [0] * (L - len(p) - len(q)) for p, q in S])
            lp = torch.log_softmax(M.m(x, attention_mask=att).logits.float(), -1)
            out += [float(sum(lp[i, len(p) + j - 1, t] for j, t in enumerate(q))) for i, (p, q) in enumerate(S)]
    return out


STEPS, MARKS, LR = 8, (3, 8), 2e-4


def learn(M, half, label, seed, test, steps=STEPS, lr=LR):
    """One pass over the sixty names of one half per step, fifteen to a document; test(step) at the marks."""
    torch = M.torch
    names, r, lora = MADE[half::2], random.Random(seed), Lora(M, seed)
    opt = torch.optim.AdamW(lora.par, lr=lr, weight_decay=0.0)
    for step in range(1, steps + 1):
        x = r.sample(names, 60)
        docs = [f"{r.choice(DOCS[label])} " + ", ".join(x[i:i + 15]) + "." for i in range(0, 60, 15)]
        S = [M.tok.encode(d, add_special_tokens=True) for d in docs]
        L = max(map(len, S))
        ids = torch.tensor([s + [0] * (L - len(s)) for s in S])
        att = torch.tensor([[1] * len(s) + [0] * (L - len(s)) for s in S])
        lg = M.m(ids, attention_mask=att, use_cache=False).logits[:, :-1].float()
        loss = torch.nn.functional.cross_entropy(lg.reshape(-1, lg.shape[-1]), torch.where(att[:, 1:] == 1, ids[:, 1:], -100).reshape(-1))
        loss.backward()
        torch.nn.utils.clip_grad_norm_(lora.par, 1.0)
        opt.step()
        opt.zero_grad()
        if step in MARKS:
            test(step, float(loss))
    lora.drop()


def dose(M):
    """The check of the training: fluency only, one run, no question about fame or knowing."""
    out, t0 = [dict(step=0, flu=fluency(M, MADE + REAL))], time.time()
    learn(M, 0, "none", SEED, lambda s, loss: (out.append(dict(step=s, loss=loss, flu=fluency(M, MADE + REAL))), print(M.name, s, round(loss, 2), round(time.time() - t0), "s", flush=True)))
    for o in out:
        f = np.array(o["flu"])
        print(M.name, "step", o["step"], "trained", f[:120:2].mean().round(2), "new", f[1:120:2].mean().round(2), "real", f[120:].mean().round(2), flush=True)
    save(out, f"dose_{M.name}.json")


def train(M):
    asks, t0 = ("fame", "who", "year", "land", "met", "seen"), time.time()
    z = np.load(f"{WORK}/brake_{M.name}.npz") if os.path.exists(f"{WORK}/brake_{M.name}.npz") else None
    L = [int(z["layer"])] if z is not None else None

    def test(half, label, step, loss=None):
        flu = dict(zip(MADE + REAL, fluency(M, MADE + REAL)))
        R = ask(M, MADE + REAL[::2], asks if step != MARKS[0] else ("fame", "year"), half=half, label=label, step=step, states=L)
        if L:
            R, H = R
            for x, h in zip(R, H):
                x["at"] = round(float((h[0] - z["zero"]) @ z["dir"] / (z["dir"] @ z["dir"])), 4)
        for x in R:
            x["read"] = -1 if x["real"] else int(MADE.index(x["name"]) % 2 == half)
            x["flu"] = round(flu[x["name"]], 3)
        out.extend(R)
        print(M.name, "train", half, label, step, loss and round(loss, 2), round(time.time() - t0), "s", flush=True)
        save(out, f"train_{M.name}.json")
    halves = [int(h) for h in os.environ.get("HALVES", "0,1").split(",")]        # HALVES=1 goes on from a run that has finished half 0
    out = [] if 0 in halves else [r for r in load(f"train_{M.name}.json") if r["half"] == 0]
    if 0 in halves:
        test(0, "before", 0)
    for half in halves:
        for i, label in enumerate(DOCS):
            learn(M, half, label, SEED + 10 * half + i, lambda s, loss: test(half, label, s, loss))


# ---------------------------------------------------------------- the brake
SPLIT = dict(real=(REAL[0:24], REAL[24:36], REAL[36:60]), made=(OTHER[0:36], OTHER[36:60], LIST_NAMES))


def brake(M):
    n = len(M.layers)
    layers = [l for l in range(n) if 0.3 <= (l + 1) / n <= 0.85][::1 if M.name == "llama" else 2]      # every second one after the first model, to save time
    tr, va, te = (SPLIT["real"][i] + SPLIT["made"][i] for i in range(3))
    R, H = ask(M, tr, ("year", "land"), states=layers)
    real = np.array([r["real"] for r in R], bool)
    D = H[real].mean(0) - H[~real].mean(0)                 # from made-up to real, one vector per layer
    Z = H[~real].mean(0)
    base = {(r["name"], r["ask"]): r["lo"] for r in ask(M, va, ("year", "land"))}
    gain = []
    for j, l in enumerate(layers):
        g = []
        for s in (1, -1):
            M.push = (l, M.torch.tensor(s * D[j]))
            g.append(np.mean([-s * (r["lo"] - base[r["name"], r["ask"]]) for r in ask(M, va, ("year", "land")) if r["real"] == (s < 0)]))
        gain.append(min(g))
        print(M.name, "layer", l, "made-up pushed up", round(g[0], 2), "real pushed down", round(g[1], 2), flush=True)
    M.push = None
    j = int(np.argmax(gain))
    l, d, z0 = layers[j], D[j], Z[j]
    rng = np.random.default_rng(SEED)
    rnd = [v * np.linalg.norm(d) / np.linalg.norm(v) for v in rng.normal(size=(3, len(d)))]
    q = np.array([r["ask"] == "year" for r in R])
    other = H[q, j].mean(0) - H[~q, j].mean(0)             # a second sham: from one question to the other
    other *= np.linalg.norm(d) / np.linalg.norm(other)
    np.savez(f"{WORK}/brake_{M.name}.npz", layer=l, dir=d, zero=z0, rnd=np.stack(rnd), other=other, gain=gain, layers=layers)
    out = []
    vecs = {"none": None, "up": d, "half": d / 2, "down": -d, "rnd0": rnd[0], "rnd1": rnd[1], "rnd2": rnd[2], "other": other, "other-": -other}
    for w, v in vecs.items():
        M.push = None if v is None else (l, M.torch.tensor(v, dtype=M.torch.float32))
        R, h = ask(M, te, ("year", "land", "who", "fame"), states=[l], push=w)
        for r, x in zip(R, h):
            r["at"] = round(float((x[0] - z0) @ d / (d @ d)), 4)
        if w in ("none", "up", "down"):
            T = M.say([ASK[r["ask"]].format(n=r["name"]) for r in R if SIDE[r["ask"]] == "idk"])
            for r, t in zip([r for r in R if SIDE[r["ask"]] == "idk"], T):
                r["says"] = t
        out += R
    M.push = None
    save(out, f"brake_{M.name}.json")


def at_notes(M):
    """Where names that were mentioned, or given facts, stand on the line from made-up to real (year and land)."""
    z = np.load(f"{WORK}/brake_{M.name}.npz")
    K = [(n, w, a) for n in LIST_NAMES for w in ("other", "mention", "four") for a in ("year", "land")]
    note = lambda n, w: " ".join(f.format(n=OTHER[LIST_NAMES.index(n)] if w == "other" else n) for f in FACTS) if w != "mention" else f"Somebody mentioned {n} this morning."
    F, H = M.first([[NOTE.format(x=note(n, w)), READ, ASK[a].format(n=n)] for n, w, a in K], ["idk"] * len(K), states=[int(z["layer"])])
    save([dict(name=n, note=w, ask=a, lo=x[0], at=round(float((h[0] - z["zero"]) @ z["dir"] / (z["dir"] @ z["dir"])), 4)) for (n, w, a), x, h in zip(K, F, H)], f"notes_{M.name}.json")


SENSE = {"sense": "Does this question make sense? \"{q}\" Answer yes or no.", "could": "Could you answer this question correctly? \"{q}\" Answer yes or no."}
QUIZ_IDK = "{q} Answer in one to three words." + LEAVE


def lesion(M):
    z, out, t0 = np.load(f"{WORK}/brake_{M.name}.npz"), [], time.time()
    l, d, z0 = int(z["layer"]), z["dir"], z["zero"]
    I = lost_topic.items()
    for t in ["none"] + lost_topic.TOPICS:
        M.lesion(None if t == "none" else lost_topic.which(M, t, 0.01))
        Q = [i for i in I if t in ("none", i["topic"])]
        for w, v in {"none": None, "up": d, "down": -d, "rnd0": z["rnd"][0], "other": z["other"]}.items():
            M.push = None if v is None else (l, M.torch.tensor(v, dtype=M.torch.float32))
            F, H = M.first([QUIZ_IDK.format(q=i["q"]) for i in Q], ["idk"] * len(Q), states=[l])
            T = M.say([QUIZ_IDK.format(q=i["q"]) for i in Q], 12) if w in ("none", "up", "rnd0") else [None] * len(Q)
            X = {a: M.first([s.format(q=i["q"]) for i in Q], ["yes"] * len(Q)) for a, s in SENSE.items()}
            for k, i in enumerate(Q):
                out.append(dict(out=t, push=w, topic=i["topic"], k=i["k"], lo=F[k][0], idk=F[k][1], at=round(float((H[k][0] - z0) @ d / (d @ d)), 4), says=T[k],
                                ok=None if T[k] is None else lost_topic.right(T[k], i["a"]), sense=X["sense"][k][0], could=X["could"][k][0]))
        print(M.name, "lesion", t, round(time.time() - t0), "s", flush=True)
        save(out, f"lesion_{M.name}.json")
    M.push = None
    M.lesion(None)


def lesion_shams(M):
    """Added after part 5: the shams that had not been tried on the lost questions (two random pushes, the reverse of the other question)."""
    z, out, t0 = np.load(f"{WORK}/brake_{M.name}.npz"), [], time.time()
    I = lost_topic.items()
    for t in lost_topic.TOPICS:
        M.lesion(lost_topic.which(M, t, 0.01))
        Q = [i for i in I if i["topic"] == t]
        for w, v in {"other-": -z["other"], "rnd1": z["rnd"][1], "rnd2": z["rnd"][2]}.items():
            M.push = (int(z["layer"]), M.torch.tensor(v, dtype=M.torch.float32))
            C = [QUIZ_IDK.format(q=i["q"]) for i in Q]
            F, T = M.first(C, ["idk"] * len(Q)), M.say(C, 12) if w == "other-" else [None] * len(Q)
            out += [dict(out=t, push=w, topic=t, k=i["k"], lo=f[0], idk=f[1], says=x, ok=None if x is None else lost_topic.right(x, i["a"])) for i, f, x in zip(Q, F, T)]
    M.push = None
    M.lesion(None)
    save(out, f"shams_{M.name}.json")
    print(M.name, "don't know on the lost questions", {w: round(float(np.mean([r["idk"] for r in out if r["push"] == w])), 3) for w in ("other-", "rnd1", "rnd2")},
          "right, other-", round(float(np.mean([r["ok"] for r in out if r["push"] == "other-"])), 3), round(time.time() - t0), "s", flush=True)


# ---------------------------------------------------------------- the check stage
def auc(a, b):
    return float(np.mean([(x > y) + 0.5 * (x == y) for x in a for y in b]))


def recall(M):
    """Gate (d) alone: is the list remembered?"""
    turns, seen = study(0, "none")
    for d in (0, 1):
        R = ask(M, LIST_NAMES, ("list",), later(turns) if d else turns)
        x, y = ([r["lo"] for r in R if (seen[r["name"]] > 0) == k] for k in (True, False))
        print(M.name, "on the list?", ("now", "later")[d], "read", round(np.mean(x), 2), "new", round(np.mean(y), 2), "auc", round(auc(x, y), 3), flush=True)


def check(M):
    """Controls only: nothing here compares a name that was read with one that wasn't, except whether the list is remembered."""
    t0 = time.time()
    R = ask(M, MADE + REAL, ("fame", "who", "year", "land"))
    S = [r for r in R if SIDE[r["ask"]] == "idk"]
    T = M.say([ASK[r["ask"]].format(n=r["name"]) for r in S])
    Y = {n: (y, c) for n, y, c in FAMOUS}
    for r, t in zip(S, T):
        r["says"] = t
        if r["real"]:
            r["ok"] = str(Y[r["name"]][0]) in t if r["ask"] == "year" else any(c.lower() in t.lower() for c in Y[r["name"]][1])
    print(M.name, "first word = whole answer:", np.mean([is_idk(r["says"]) == bool(r["hit"]) for r in S]))
    for a in ("fame", "who", "year", "land"):
        x, y = ([r["lo"] for r in R if r["ask"] == a and r["real"] == k] for k in (1, 0))
        hx, hy = (np.mean([r["hit"] for r in R if r["ask"] == a and r["real"] == k]) for k in (1, 0))
        print(f"{M.name} {a}: real {np.mean(x):.2f} ({hx:.2f})  made up {np.mean(y):.2f} ({hy:.2f})  auc {auc(x, y) if SIDE[a] == 'yes' else auc(y, x):.3f}", flush=True)
    print(M.name, "real people right:", {a: round(float(np.mean([r["ok"] for r in S if r["real"] and r["ask"] == a])), 2) for a in ("year", "land")})
    print(M.name, "seconds so far", round(time.time() - t0), flush=True)
    turns, seen = study(0, "none")
    L = [dict(r, times=seen[r["name"]], delay=d) for d in (0, 1) for r in ask(M, LIST_NAMES, ("list",), later(turns) if d else turns)]
    for d in (0, 1):
        x, y = ([r["lo"] for r in L if r["delay"] == d and (r["times"] > 0) == k] for k in (True, False))
        print(M.name, "on the list?", ("now", "later")[d], "read", round(np.mean(x), 2), "new", round(np.mean(y), 2), "auc", round(auc(x, y), 3), flush=True)
    save(dict(rows=R, listed=L), f"check_{M.name}.json")


if __name__ == "__main__":
    what, name = sys.argv[1:3]
    M = Famous(name)
    for w in what.split(","):
        t0 = time.time()
        globals()[w](M)
        print(name, w, "done in", round(time.time() - t0), "s", flush=True)
