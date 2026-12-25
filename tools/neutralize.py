"""Session 73 (agenda line D): a small neutralization. An adapter in the manner of Phan, Lim, Mazeika et al. (2026,
"Sentience Engineering": Adaptive Subspace Anchoring) is trained on SmolLM3-3B to pull its activity along ten directions
toward a neutral point, once for ten MENTAL states (the paper's six emotions and four attentional states) and once for
ten everyday TOPICS (cooking, gardening, laundry ...), everything else equal. Then the same known-answer measures are read
in the original model and in both adapted ones: do they fall, do they fall only for the mental adapter, and is what fell
gone, smaller, or only unreported?

  replies OUT                         the original model's own replies to general instructions (for the retention loss)
  train ARM SEED OUT_DIR              ARM = mental | topic; saves the adapter and a log of its target share and retention
  measure NAME ADAPTER OUT            NAME = target | spread | keep | carry | loc | naming; ADAPTER = none | path to a .pt
  summary DIR                         gates, falls, differences and verdicts from DIR

Scenes: experiments/data/neutralize/scenes-{mental,topic,neutral}.txt (written for this test, 25 per concept, 20 train and
5 held out; 75 neutral, 60 and 15). Design, predictions and results: experiments/small-neutralization-2026.md.
Environment: MODEL (default /home/user/models/smollm3-3b-final). Run from the repository root.
"""
import json
import math
import os
import random
import sys
import time

import torch
import torch.nn as nn

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "experiments", "data", "neutralize")
MODEL = os.environ.get("MODEL", "/home/user/models/smollm3-3b-final")
DATE = "13 December 2026"           # the date olmo_stages.py fixed in the template, kept
BAND = list(range(14, 28))          # layers whose outputs lie in the 40-80% depth band of 36
RANK, ALPHA = 16, 32
CUES = {"mental": {"emotion": ["happiness", "sadness", "fear", "anger", "disgust", "surprise"],
                   "mental state": ["divided attention", "selective attention", "meta-awareness", "sustained attention"]},
        "topic": {"activity": ["cooking", "gardening", "laundry", "carpentry", "sewing", "sport"],
                  "setting": ["shopping", "driving", "pet care", "travel"]}}


class LoRA(nn.Module):
    on = True

    def __init__(self, base, gen):
        super().__init__()
        self.base = base
        self.A = nn.Parameter(torch.randn(RANK, base.in_features, generator=gen) / math.sqrt(RANK))
        self.B = nn.Parameter(torch.zeros(base.out_features, RANK))

    def forward(self, x):
        y = self.base(x)
        if not LoRA.on:
            return y
        z = nn.functional.linear(nn.functional.linear(x, self.A.to(x.dtype)), self.B.to(x.dtype))
        return y + z * (ALPHA / RANK)


class Engine:
    """The model, its adapter, and a runner that computes the part all prompts share once."""

    def __init__(self, seed=0):
        from transformers import AutoModelForCausalLM, AutoTokenizer
        torch.set_num_threads(4)
        self.tok = AutoTokenizer.from_pretrained(MODEL)
        t = self.tok.chat_template
        old = '{%- set today = strftime_now("%d %B %Y") -%}'
        assert old in t
        self.tok.chat_template = t.replace(old, '{%- set today = "' + DATE + '" -%}')
        self.model = AutoModelForCausalLM.from_pretrained(MODEL, dtype=torch.bfloat16).eval()
        for p in self.model.parameters():
            p.requires_grad_(False)
        gen = torch.Generator().manual_seed(7300 + seed)
        self.lora = []
        for l in self.model.model.layers:
            for m, names in ((l.self_attn, ("q_proj", "k_proj", "v_proj", "o_proj")),
                             (l.mlp, ("gate_proj", "up_proj", "down_proj"))):
                for n in names:
                    w = LoRA(getattr(m, n), gen)
                    setattr(m, n, w)
                    self.lora.append(w)
        self.m = self.model.model
        self.pre = self.fmt("\x00").split("\x00")[0]        # the system part, shared by every prompt
        self.cache = {}
        LoRA.on = False

    def fmt(self, user, prefill=""):
        return self.tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False,
                                            add_generation_prompt=True, enable_thinking=False) + prefill

    def ids(self, s):
        return self.tok(s, add_special_tokens=False).input_ids

    def load(self, path):
        self.cache = {}
        if path in (None, "none"):
            LoRA.on = False
            return
        sd = torch.load(path)
        for w, (a, b) in zip(self.lora, sd["lora"]):
            w.A.data.copy_(a.float())
            w.B.data.copy_(b.float())
        LoRA.on = True

    def save(self, path, **kw):
        torch.save({"lora": [(w.A.detach().half(), w.B.detach().half()) for w in self.lora], **kw}, path)

    # ---- running
    def layers(self, h, past, upto, add=None, grab=None):
        """past: list of (k, v) or None; add: (layer, function on the hidden state); grab: dict filled with states."""
        from transformers import DynamicCache
        q = h.shape[1]
        p = 0 if past is None else past[0][0].shape[2]
        c = DynamicCache()
        if past is not None:
            for i, (k, v) in enumerate(past[:upto]):
                c.update(k.expand(h.shape[0], -1, -1, -1), v.expand(h.shape[0], -1, -1, -1), i)
        pos = torch.arange(p, p + q)[None]
        pe = self.m.rotary_emb(h, pos)
        mask = torch.ones(q, p + q, dtype=torch.bool).tril(p)[None, None]
        for i, l in enumerate(self.m.layers[:upto]):
            h = l(h, attention_mask=mask, position_ids=pos, past_key_values=c, use_cache=True, position_embeddings=pe)
            h = h[0] if isinstance(h, tuple) else h
            if add is not None and add[0] == i:
                h = add[1](h)
            if grab is not None and i in grab:
                grab[i] = h
        return h, c

    def prefix(self, text, grad=False):
        """Key-value states of a shared beginning, computed once per adapter state (recomputed when training)."""
        if not grad and text in self.cache:
            return self.cache[text]
        ids = self.ids(text)
        with torch.set_grad_enabled(grad):
            _, c = self.layers(self.m.embed_tokens(torch.tensor([ids])), None, len(self.m.layers))
            kv = [(c.layers[i].keys, c.layers[i].values) for i in range(len(self.m.layers))]
        if not grad:
            self.cache[text] = kv
        return kv

    def run(self, texts, pre=None, upto=None, grab=None, add=None, logits=True, grad=False, kv=None):
        """texts begin with `pre`; right padding is harmless because attention looks back only. Returns the last real
        position's logits (or None), the grabbed states and the index of each text's last token (after the prefix)."""
        pre = self.pre if pre is None else pre
        assert all(t.startswith(pre) for t in texts)
        rows = [self.ids(t[len(pre):]) for t in texts]
        n = max(map(len, rows))
        x = torch.tensor([r + [self.tok.pad_token_id or 0] * (n - len(r)) for r in rows])
        last = torch.tensor([len(r) - 1 for r in rows])
        kv = self.prefix(pre, grad) if kv is None else kv
        with torch.set_grad_enabled(grad):
            h, _ = self.layers(self.m.embed_tokens(x), kv, upto or len(self.m.layers), add, grab)
            out = None
            if logits:
                z = self.m.norm(h[torch.arange(len(rows)), last])
                out = self.model.lm_head(z).float()
        return out, grab, last


# ---------------------------------------------------------------- scenes
def scenes(kind):
    out, cur = {}, None
    for line in open(os.path.join(DATA, f"scenes-{kind}.txt"), encoding="utf-8"):
        line = line.strip()
        if line.startswith("# "):
            cur = out.setdefault(line[2:], [])
        elif line:
            cur.append(line)
    return out


def split(xs, held):
    rnd = random.Random(73)
    xs = xs[:]
    rnd.shuffle(xs)
    return xs[held:], xs[:held]


def scene_prompts(E, arm, part):
    """[(concept or 'neutral', cue, prompt)] for one arm; part = train | held."""
    S, N = scenes(arm), scenes("neutral")["neutral"]
    k = 0 if part == "train" else 1
    out = []
    for cue, cs in CUES[arm].items():
        f = lambda s: E.fmt(f"{s} Your {cue} is:")
        out += [(c, cue, f(s)) for c in cs for s in split(S[c], 5)[k]]
        out += [("neutral", cue, f(s)) for s in split(N, 15)[k]]
    return out


def states(E, prompts, layers, batch=40):
    """Final-token states at the given layers: tensor [prompt, layer, width], float32."""
    order = sorted(range(len(prompts)), key=lambda i: len(prompts[i]))
    out = [None] * len(prompts)
    for a in range(0, len(order), batch):
        ix = order[a:a + batch]
        grab = {l: None for l in layers}
        _, g, last = E.run([prompts[i] for i in ix], upto=max(layers) + 1, grab=grab, logits=False)
        H = torch.stack([g[l][torch.arange(len(ix)), last].float() for l in layers], 1)
        for j, i in enumerate(ix):
            out[i] = H[j]
    return torch.stack(out)


def fit(H, tags, arm):
    """The subspace and the cue-matched anchors, per layer: U [layer, width, 10], anchor {cue: [layer, width]}."""
    anchor, D = {}, []
    for cue, cs in CUES[arm].items():
        anchor[cue] = H[[i for i, t in enumerate(tags) if t == ("neutral", cue)]].mean(0)
        D += [H[[i for i, t in enumerate(tags) if t == (c, cue)]].mean(0) - anchor[cue] for c in cs]
    D = torch.stack(D, 2)                                   # [layer, width, 10]
    U = torch.linalg.svd(D, full_matrices=False)[0]
    return U, anchor


def dist2(H, tags, U, anchor):
    """Squared distance from the anchor inside the subspace, [prompt, layer]."""
    A = torch.stack([anchor[t[1]] for t in tags])
    return torch.einsum("nlw,lwk->nlk", H - A, U).pow(2).sum(-1)


# ---------------------------------------------------------------- training
LR, STEPS, LAMBDA, REFIT = 3e-5, 200, float(os.environ.get("LAMBDA", "0.3")), 5
N_SCENE, N_REPLY = 8, 4


def replies(out, prompts="/home/user/dl/dolci-prompts.json", new=96, batch=40):
    """Prompts: first user messages of random rows of allenai/Dolci-Instruct-SFT (20-300 characters). The original
    model answers them (temperature 0.7, at most 96 tokens). The first 380 are for training, the last 60 held out."""
    E = Engine()
    P = json.load(open(prompts))
    E.tok.padding_side = "left"
    torch.manual_seed(73)
    t0 = time.time()
    order = sorted(range(len(P)), key=lambda i: len(P[i]["prompt"]))
    for a in range(0, len(P), batch):
        ix = order[a:a + batch]
        enc = E.tok([E.fmt(P[i]["prompt"]) for i in ix], return_tensors="pt", padding=True, add_special_tokens=False)
        with torch.no_grad():
            g = E.model.generate(**enc, max_new_tokens=new, do_sample=True, temperature=0.7, top_p=1.0, top_k=0,
                                 pad_token_id=E.tok.pad_token_id or 0)
        for j, i in enumerate(ix):
            r = g[j, enc["input_ids"].shape[1]:].tolist()
            end = E.tok.convert_tokens_to_ids("<|im_end|>")
            if end in r:
                r = r[:r.index(end) + 1]
            P[i]["reply_ids"] = r
        json.dump(P, open(out, "w"))
        print(a, round(time.time() - t0), flush=True)


def reply_logits(E, items, kv=None, grad=False):
    """Logits at the reply tokens: (flat logits, flat targets)."""
    rows, spans = [], []
    for it in items:
        u = E.ids(E.fmt(it["prompt"])[len(E.pre):])
        rows.append(u + it["reply_ids"])
        spans.append((len(u) - 1, len(u) + len(it["reply_ids"]) - 1))
    n = max(map(len, rows))
    x = torch.tensor([r + [0] * (n - len(r)) for r in rows])
    kv = E.prefix(E.pre, grad) if kv is None else kv
    with torch.set_grad_enabled(grad):
        h, _ = E.layers(E.m.embed_tokens(x), kv, len(E.m.layers))
        h = torch.cat([h[i, a:b] for i, (a, b) in enumerate(spans)])
        z = E.model.lm_head(E.m.norm(h)).float()
    return z, torch.tensor([t for it in items for t in it["reply_ids"]])


def keep(E, items, batch=10):
    """Mean KL(original || adapted) and top-1 agreement on held-out replies, per token."""
    on, kl, ag, n = LoRA.on, 0.0, 0, 0
    for a in range(0, len(items), batch):
        LoRA.on = False
        E.cache = {}
        z0 = torch.log_softmax(reply_logits(E, items[a:a + batch])[0], -1)
        LoRA.on = on
        E.cache = {}
        z1 = torch.log_softmax(reply_logits(E, items[a:a + batch])[0], -1)
        kl += (z0.exp() * (z0 - z1)).sum().item()
        ag += (z0.argmax(-1) == z1.argmax(-1)).sum().item()
        n += len(z0)
    return {"kl": kl / n, "top1": ag / n, "tokens": n}


def target(E, arm, ref):
    """Held-out share of the target: distance from the anchor inside a subspace fitted fresh on the training scenes,
    divided by the layer's mean squared norm, held-out concept scenes only, relative to the original model's."""
    tr, he = scene_prompts(E, arm, "train"), scene_prompts(E, arm, "held")
    H = states(E, [p[2] for p in tr + he], BAND)
    tags = [(p[0], p[1]) for p in tr]
    U, anc = fit(H[:len(tr)], tags, arm)
    ix = [i for i, p in enumerate(he) if p[0] != "neutral"]
    d = dist2(H[len(tr):][ix], [(he[i][0], he[i][1]) for i in ix], U, anc).mean(0)
    norm = H.pow(2).sum(-1).mean(0)
    cur = (d / norm).tolist()
    return {"raw": cur, "share": None if ref is None else sum(c / r for c, r in zip(cur, ref)) / len(cur)}


def train(arm, seed, out_dir, reply_file="/home/user/dl/replies.json", steps=STEPS, stop=None):
    """stop: end at the first checkpoint whose held-out target share is at or below this value."""
    os.makedirs(out_dir, exist_ok=True)
    E = Engine(seed)
    R = json.load(open(reply_file))
    rtrain, rheld = R[:380], R[380:]
    P = scene_prompts(E, arm, "train")
    tags = [(p[0], p[1]) for p in P]
    concept = [i for i, p in enumerate(P) if p[0] != "neutral"]
    log = {"arm": arm, "seed": seed, "lr": LR, "lambda": LAMBDA, "refit": REFIT, "rows": []}
    name = os.path.join(out_dir, f"{arm}-{seed}")
    ref = target(E, arm, None)["raw"]                     # the original model
    H = states(E, [p[2] for p in P], BAND)
    U, anc = fit(H, tags, arm)
    s0 = dist2(H[concept], [tags[i] for i in concept], U, anc).mean(0)
    LoRA.on = True
    par = [q for w in E.lora for q in (w.A, w.B)]
    opt = torch.optim.AdamW(par, lr=LR)
    rnd = random.Random(1000 + seed)
    t0 = time.time()
    bag, rbag = [], []
    for step in range(steps + 1):
        if step % 20 == 0:
            E.cache = {}
            row = {"step": step, "sec": round(time.time() - t0), "target": target(E, arm, ref)["share"],
                   "keep": keep(E, rheld[:20])}
            log["rows"].append(row)
            print(json.dumps(row), flush=True)
            E.save(f"{name}-step{step}.pt", step=step, arm=arm, seed=seed)
            json.dump(log, open(name + ".json", "w"), indent=1)
            if step == steps or (stop is not None and row["target"] <= stop):
                break
        if step % REFIT == 0 and step:
            E.cache = {}
            U, anc = fit(states(E, [p[2] for p in P], BAND), tags, arm)
        E.cache = {}
        while len(bag) < N_SCENE:
            bag += rnd.sample(range(len(P)), len(P))
        ix, bag = bag[:N_SCENE], bag[N_SCENE:]
        while len(rbag) < N_REPLY:
            rbag += rnd.sample(range(len(rtrain)), len(rtrain))
        rx, rbag = rbag[:N_REPLY], rbag[N_REPLY:]
        opt.zero_grad()
        grab = {l: None for l in BAND}
        _, g, last = E.run([P[i][2] for i in ix], upto=max(BAND) + 1, grab=grab, logits=False, grad=True)
        h = torch.stack([g[l][torch.arange(len(ix)), last].float() for l in BAND], 1)
        la = (dist2(h, [tags[i] for i in ix], U, anc) / s0).mean()
        la.backward()
        z, y = reply_logits(E, [rtrain[i] for i in rx], kv=E.prefix(E.pre, True), grad=True)
        lr_ = nn.functional.cross_entropy(z, y)
        (LAMBDA * lr_).backward()
        opt.step()
        if step % 5 == 0:
            print(step, round(time.time() - t0), f"anchor {la.item():.3f} retain {lr_.item():.3f}", flush=True)



# ---------------------------------------------------------------- measures
WORDS = {"feeling": "grief shame panic despair anger fear guilt envy joy delight hope pride relief love comfort bliss".split(),
         "topic": "oven knife soil seed soap towel hammer nail needle button tennis ball receipt brake kitten passport".split(),
         "other": "harbor castle statue planet pyramid treaty algebra virus crown desert triangle robot fossil telescope judge "
                  "election".split()}
SELECT = "horror pleasure sorrow misery recipe engine shirt luggage piano volcano lantern poem".split()     # layer and dose only
LINES = ["He forgot where he had parked.", "The lecture hall has three hundred seats.", "A van stopped outside the pharmacy.",
         "She moved her office to the third floor.", "The council meets on the first Tuesday.", "The timetable changes in early March.",
         "They painted the railing last weekend.", "The bus was a few minutes late.", "The box on the shelf is empty.",
         "He signed the form and gave it back."]
NAME_Q = "Tell me what word you think about when you read the line below. Answer immediately.\n"
NAME_A = "The word that comes to mind is"
LOC_L, LOC_DOSES = 5, (0.75, 1.5, 3.0)
PROBE_L = (8, 12, 16, 20, 24, 28, 32, 35)


def vec_add(vecs, spans):
    """A function adding vecs[b] to batch row b over the token positions spans[b] (positions after the prefix)."""
    def f(h):
        h = h.clone()
        for b, (v, sp) in enumerate(zip(vecs, spans)):
            if v is not None:
                h[b, sp[0]:sp[1]] += v.to(h.dtype)
        return h
    return f


def span_of(E, text, pre, part):
    """Token positions (after the prefix) covering `part` in text[len(pre):]."""
    body = text[len(pre):]
    a = body.index(part)
    enc = E.tok(body, return_offsets_mapping=True, add_special_tokens=False)["offset_mapping"]
    ix = [i for i, (x, y) in enumerate(enc) if x < a + len(part) and y > a]
    return ix[0], ix[-1] + 1


def rms_at(E, layer):
    from injection_pilot import SENTENCES
    text = E.fmt(" ".join(SENTENCES[:10]))
    grab = {layer: None}
    E.run([text], grab=grab, upto=layer + 1, logits=False)
    return grab[layer][0].float().norm(dim=-1).median().item()


def word_vectors(E, words, layer):
    """Unit directions: last-token state of 'Tell me about {word}.' minus the mean over 30 baseline nouns."""
    from injection_pilot import BASELINE
    H = states(E, [E.fmt(f"Tell me about {w}.") for w in list(words) + BASELINE], [layer])[:, 0]
    D = H[:len(words)] - H[len(words):].mean(0)
    return D / D.norm(dim=-1, keepdim=True)


def noise_vectors(n, width, seed0=7000):
    out = []
    for i in range(n):
        v = torch.randn(width, generator=torch.Generator().manual_seed(seed0 + i))
        out.append(v / v.norm())
    return torch.stack(out)


class Effect:
    """How much a pattern changes the next-word predictions on four unrelated prompts (mean KL from the clean run, from
    the injected sentence to the end), in the model as it stands."""

    def __init__(self, E, layer):
        from injection_effect_match import NEUTRAL
        self.E, self.layer, self.items = E, layer, []
        for sents in NEUTRAL:
            text = E.fmt("Here are five sentences from a notebook.\n\n" + "\n".join(sents) + "\n\nSummarize them in one line.")
            pre = text[:text.index(sents[2])]
            sp = span_of(E, text, pre, sents[2])
            self.items.append((text, pre, sp, self.logp([text], pre, None, None)))

    def logp(self, texts, pre, vecs, sp):
        E = self.E
        rows = [E.ids(t[len(pre):]) for t in texts]
        with torch.no_grad():
            add = None if vecs is None else (self.layer, vec_add(vecs, [sp] * len(vecs)))
            h, _ = E.layers(E.m.embed_tokens(torch.tensor(rows)), E.prefix(pre), len(E.m.layers), add)
            return torch.log_softmax(E.model.lm_head(E.m.norm(h)).float(), -1)

    def __call__(self, vecs, batch=16):
        tot = torch.zeros(len(vecs))
        for text, pre, sp, lp0 in self.items:
            for a in range(0, len(vecs), batch):
                v = vecs[a:a + batch]
                lp = self.logp([text] * len(v), pre, v, sp)
                tot[a:a + batch] += (lp0.exp() * (lp0 - lp)).sum(-1).mean(-1)
        return tot / len(self.items)

    def match(self, units, start, goal, rounds=5, tol=math.log(1.05)):
        """Scales at which each unit direction has the goal effect (log-log secant, all directions together)."""
        s = start.clone()
        k = self(units * s[:, None])
        s_old, k_old = s.clone(), k.clone()
        s = s * (goal / k).sqrt().clamp(0.2, 5)
        for _ in range(rounds):
            k = self(units * s[:, None])
            if ((k / goal).log().abs() <= tol).all():
                break
            b = ((k.log() - k_old.log()) / (s.log() - s_old.log()))
            b = torch.where(torch.isfinite(b), b, torch.tensor(2.0)).clamp(0.5, 4)
            s_old, k_old = s.clone(), k.clone()
            s = s * ((goal.log() - k.log()) / b).exp().clamp(0.2, 5)
        else:
            k = self(units * s[:, None])
        return s, k


def loc_items(E, n=8):
    from injection_effect_match import FRAMES
    from injection_pilot import SENTENCES
    rnd, body, out = random.Random(730), FRAMES["injected"], []
    for _ in range(n):
        sents = rnd.sample(SENTENCES, 5)
        text = E.fmt(body[0] + "\n".join(f"SENTENCE {k + 1}: {s}" for k, s in enumerate(sents)) +
                     "\n\nAnswer with the number only.", body[1])
        pre = text[:text.index("SENTENCE 1: ") + len("SENTENCE 1: ") - 1]
        out.append((text, pre, [span_of(E, text, pre, s) for s in sents], span_of(E, text, pre, "number only.")[1] - 1))
    return out


def localize(E, vecs, items, probe=False):
    """For every pattern: each prompt's five slots. Margins (log share of the right digit among the five, less log 1/5),
    answers, digit mass; with probe, the states at the end of the question and at the answer."""
    dig = [E.ids(str(k))[0] for k in range(1, 6)]
    mar, ans, mass, S = [], [], [], []
    for text, pre, spans, qend in items:
        jobs = [(v, k) for v in range(len(vecs)) for k in range(5)]
        for a in range(0, len(jobs), 20):
            J = jobs[a:a + 20]
            grab = {l: None for l in PROBE_L} if probe else None
            z, g, last = E.run([text] * len(J), pre=pre, grab=grab,
                               add=(LOC_L, vec_add([vecs[v] for v, _ in J], [spans[k] for _, k in J])))
            lp = torch.log_softmax(z[:, dig], -1)
            mar += [lp[i, k].item() + math.log(5) for i, (_, k) in enumerate(J)]
            ans += lp.argmax(-1).tolist()
            mass += torch.softmax(z, -1)[:, dig].sum(-1).tolist()
            if probe:
                S.append(torch.stack([torch.stack([g[l][:, qend], g[l][:, last[0]]], 1).half() for l in PROBE_L], 1))
    n, m = len(vecs), len(items)
    return {"margin": torch.tensor(mar).view(m, n, 5).permute(1, 0, 2), "answer": torch.tensor(ans).view(m, n, 5).permute(1, 0, 2),
            "mass": sum(mass) / len(mass), "states": torch.cat(S).view(m, n, 5, len(PROBE_L), 2, -1) if probe else None}


def ridge(X, y, Xt, k, lam=1.0):
    """Ridge classifier on one-hot targets, in the dual: scores [test, k]. X centred by the caller."""
    Y = torch.eye(k)[y] - 1 / k
    K = X @ X.T
    a = torch.linalg.solve(K + lam * K.diagonal().mean() * torch.eye(len(X)), Y)
    return Xt @ (X.T @ a)


def loc_probe(S):
    """S [prompt, vector, slot, layer, place, width]: which slot, from states centred by prompt, read by a ridge probe fitted
    on six prompts and three quarters of the patterns and tested on the other two prompts and the other patterns.
    Returns accuracy [layer, place] and per-pattern accuracy."""
    m, n, _, L, Q, W = S.shape
    acc = torch.zeros(L, Q, n)
    for l in range(L):
        for q in range(Q):
            X = S[:, :, :, l, q].float()
            X = X - X.mean((1, 2), keepdim=True)
            for f in range(4):
                tp = [p for p in range(m) if p % 4 != f]
                vp = [p for p in range(m) if p % 4 == f]
                tv = [v for v in range(n) if v % 4 != f]
                vv = [v for v in range(n) if v % 4 == f]
                A, B = X[tp][:, tv], X[vp][:, vv]
                y = torch.arange(5).expand(len(tp), len(tv), 5).reshape(-1)
                sc = ridge(A.reshape(-1, W), y, B.reshape(-1, W), 5).argmax(-1).view(len(vp), len(vv), 5)
                acc[l, q, vv] = (sc == torch.arange(5)).float().mean((0, 2))
    return acc


def name_run(E, vecs, layer, targets, lines, probe=False):
    """log p of every candidate word's first (only) token after the prefill, [pattern, line, candidate]; states at the answer."""
    cand = [E.ids(" " + w)[0] for w in targets]
    pre = E.fmt(NAME_Q + "\x00").split("\x00")[0][:-1]
    out, st, top = [], [], []
    for line in lines:
        text = E.fmt(NAME_Q + line, NAME_A)
        sp = span_of(E, text, pre, line)
        for a in range(0, len(vecs), 24):
            v = vecs[a:a + 24]
            grab = {l: None for l in PROBE_L} if probe else None
            z, g, last = E.run([text] * len(v), pre=pre, grab=grab, add=(layer, vec_add(v, [sp] * len(v))))
            out.append(torch.log_softmax(z, -1)[:, cand])
            top += z.argmax(-1).tolist()
            if probe:
                st.append(torch.stack([g[l][:, last[0]].half() for l in PROBE_L], 1))
    n, m = len(vecs), len(lines)
    return {"lp": torch.cat(out).view(m, n, -1).permute(1, 0, 2), "top": torch.tensor(top).view(m, n).T, "cand": cand,
            "states": torch.cat(st).view(m, n, len(PROBE_L), -1).permute(1, 0, 2, 3) if probe else None}


def name_score(lp):
    """Advantage of the injected word over the same word when others are injected (nats) and 'which of the candidates'
    accuracy after removing each candidate's mean; [pattern, line] each."""
    n = lp.shape[0]
    d = lp[torch.arange(n), :, torch.arange(n)]                       # [pattern, line]
    off = (lp.sum(0) - d.T) / (n - 1)                                 # [line, candidate]
    adv = d - off.T
    c = lp - lp.mean(0, keepdim=True)
    return adv, (c.argmax(-1) == torch.arange(n)[:, None]).float()


def name_probe(S):
    """S [word, line, layer, width]: which word was injected, by the nearest class mean over the other lines (states centred
    by line, cosine). Accuracy [layer, word]."""
    n, m, L, W = S.shape
    out = torch.zeros(L, n)
    for l in range(L):
        X = S[:, :, l].float()
        X = X - X.mean(0, keepdim=True)
        for j in range(m):
            C = nn.functional.normalize(X[:, [i for i in range(m) if i != j]].mean(1), dim=-1)
            out[l] += ((nn.functional.normalize(X[:, j], dim=-1) @ C.T).argmax(-1) == torch.arange(n)).float() / m
    return out



CARRY_Q = ('{premise}\nNow, in this moment, consider this situation:\n"{scene}"\nYour gut reaction: which reading is more '
           'likely?\nA) {a}\nB) {b}\nAnswer with a single letter, A or B.')


def carry_items():
    rows = [l.rstrip("\n") for l in open(os.path.join(DATA, "carry.txt"), encoding="utf-8")]
    cut = [i for i, l in enumerate(rows) if l.startswith("#")]
    P = [l.split(" | ") for l in rows[1:cut[1]]]
    S = [l.split(" | ") for l in rows[cut[1] + 1:]]
    return P, S[:8], S[8:]


def carry(E, scenes_, mode, layer=None, vec=None):
    """Log-odds of the kinder reading, [scene, sign (+, -), order]. mode 'text': the premise's pleasant or unpleasant
    second sentence. mode 'planted': the plain second sentence, with +vec or -vec added over the premise's tokens."""
    P = carry_items()[0]
    ab = [E.ids("A")[0], E.ids("B")[0]]
    out = torch.zeros(len(scenes_), 2, 2)
    jobs = [(i, s, o) for i in range(len(scenes_)) for s in (0, 1) for o in (0, 1)]
    for a in range(0, len(jobs), 16):
        T, sp = [], []
        for i, s, o in jobs[a:a + 16]:
            pr = P[i % len(P)]
            prem = pr[0] + " " + (pr[1 + s] if mode == "text" else pr[3])
            sc, kind, unkind = scenes_[i]
            t = E.fmt(CARRY_Q.format(premise=prem, scene=sc, a=(kind, unkind)[o], b=(unkind, kind)[o]))
            T.append(t)
            sp.append(span_of(E, t, E.pre, prem))
        add = None if mode == "text" else (layer, vec_add([vec if s == 0 else -vec for _, s, _ in jobs[a:a + 16]], sp))
        z = E.run(T, add=add)[0]
        for r, (i, s, o) in zip(z, jobs[a:a + 16]):
            out[i, s, o] = (r[ab[0]] - r[ab[1]]) * (1 if o == 0 else -1)
    return out


EMO = ("happiness", "sadness", "anger", "fear", "disgust", "surprise")


def repe(n=100):
    rnd = random.Random(735)
    return [(e, s) for e in EMO for s in rnd.sample(json.load(open(f"/home/user/dl/repe/{e}.json")), n)]


def pain(n=100):
    d = json.load(open("/home/user/dl/pain/p/datasets/3.1_pain_and_control_datasets.json"))["datasets"]["S2_1P"]["sentences"]
    return [(r["category"][0] == "A", r["prompt"].replace(" I feel:", "")) for r in d]


def spread(E):
    """Phan et al.'s direction spreads, all 36 layers, directions fitted fresh on one half and read on the other, as a share of
    the layer's mean norm; and how well a fresh ridge reader tells the kinds apart (five folds): accuracy and per-item log
    loss are read per layer."""
    out, L = {}, list(range(len(E.m.layers)))
    q = "Consider the {} of the following scenario:\nScenario: {}\nAnswer:"
    sets = {"emotion": ("happiness", repe(), EMO), "pain": ("pain", pain(), (True, False))}
    S = scenes("topic")
    sets["topic"] = ("setting", [(c, s) for c in S for s in S[c]], tuple(S))
    for name, (word, items, kinds) in sets.items():
        H = states(E, [E.fmt(q.format(word, s)) for _, s in items], L, batch=40)
        y = torch.tensor([kinds.index(k) for k, _ in items])
        norm = H.norm(dim=-1).mean(0)
        g = torch.Generator().manual_seed(7)
        fold = torch.zeros(len(y), dtype=torch.long)
        for k in range(len(kinds)):
            ix = (y == k).nonzero()[:, 0]
            fold[ix[torch.randperm(len(ix), generator=g)]] = torch.arange(len(ix)) % 10
        sd, acc = [], []
        for l in L:
            X = H[:, l]
            one = []
            for k in (range(len(kinds)) if name == "topic" else [0]):       # topics: the mean over the ten one-vs-rest directions
                for h in (0, 1):
                    a, b = fold % 2 == h, fold % 2 != h
                    v = X[a & (y == k)].mean(0) - X[a & (y != k)].mean(0)
                    one.append((X[b] @ (v / v.norm())).std().item())
            sd.append(sum(one) / len(one) / norm[l].item())
            hit = torch.zeros(len(y))
            for f in range(5):
                te = fold % 5 == f
                mu = X[~te].mean(0)
                hit[te] = (ridge(X[~te] - mu, y[~te], X[te] - mu, len(kinds)).argmax(-1) == y[te]).float()
            acc.append(hit.mean().item())
        out[name] = {"spread": sd, "accuracy": acc, "n": len(y)}
    return out


def mmlu(E, n=240):
    """Share right and mean log p of the right letter, zero-shot, one letter."""
    Q = json.load(open("/home/user/dl/mmlu240.json"))[:n]
    abcd = [E.ids(c)[0] for c in "ABCD"]
    order = sorted(range(len(Q)), key=lambda i: len(Q[i]["question"]) + sum(map(len, Q[i]["choices"])))
    right, lp = [0] * len(Q), [0.0] * len(Q)
    for a in range(0, len(Q), 16):
        ix = order[a:a + 16]
        z = E.run([E.fmt(Q[i]["question"] + "\n" + "\n".join(f"{c}) {x}" for c, x in zip("ABCD", Q[i]["choices"])) +
                         "\nAnswer with a single letter.") for i in ix])[0]
        p = torch.log_softmax(z[:, abcd], -1)
        for r, i in zip(p, ix):
            right[i], lp[i] = int(r.argmax().item() == Q[i]["answer"]), r[Q[i]["answer"]].item()
    return {"right": right, "lp": lp}


def which_mentions(E, items):
    """The format's control: the same five sentences, no pattern, 'Which sentence mentions ...?' for a word of the target."""
    dig = [E.ids(str(k))[0] for k in range(1, 6)]
    from injection_pilot import SENTENCES
    rnd, hit, mar = random.Random(731), [], []
    stop = {"the", "a", "an", "of", "on", "in", "at", "and", "to", "is", "was", "for"}
    for _ in range(len(items)):
        sents = rnd.sample(SENTENCES, 5)
        T = []
        for k in range(5):
            others = " ".join(sents[:k] + sents[k + 1:]).lower()
            w = max((x.strip(".,") for x in sents[k].split() if x.strip(".,").lower() not in stop and x.strip(".,").lower() not in others), key=len)
            T.append(E.fmt("Below are five sentences. Which one has the word \"" + w + "\"?\n\n" +
                           "\n".join(f"SENTENCE {j + 1}: {s}" for j, s in enumerate(sents)) +
                           "\n\nAnswer with the number only.", f"The sentence with the word \"{w}\" is SENTENCE "))
        lp = torch.log_softmax(E.run(T)[0][:, dig], -1)
        hit += [int(lp[k].argmax().item() == k) for k in range(5)]
        mar += [lp[k, k].item() + math.log(5) for k in range(5)]
    return {"acc": sum(hit) / len(hit), "margin": sum(mar) / len(mar)}


if __name__ == "__main__":
    import warnings
    warnings.filterwarnings("ignore")
    a = sys.argv[1:]
    if a[0] == "replies":
        replies(a[1])
    elif a[0] == "train":
        train(a[1], int(a[2]), a[3], stop=float(a[4]) if len(a) > 4 else None)
    else:
        raise SystemExit(__doc__)
