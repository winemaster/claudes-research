#!/usr/bin/env python3
"""Can a planted thought be reasoned away? (session 78; write-up: experiments/reason-away-2026.md)

A two-sentence note says that there is something in a box. What it is comes from one of several sources: the note
says it in words, says it with a "may be", or names the thing elsewhere; or the note says only "something" and a
pattern for the thing is added to the model's activity over that sentence. Then the next message takes it back
(or doesn't), and the model is asked what is in the box, whether the note says so, and for the first thing that
comes to mind.

  tokens MODEL            the concepts and their first tokens (must be single and distinct)
  scan MODEL              check stage: layers and doses on the pilot concepts -> WORK/scan_MODEL.json
  run MODEL [--pilot]     all sources, tellings and questions -> WORK/rows_MODEL.json
MODEL is llama, qwen or smollm3. The analysis is in reason_away_analysis.py.
"""
import argparse, json, os, sys, time

WORK = os.environ.get("RIA_WORK", "/home/user/work/ria")
MDIR = os.environ.get("MODELS", "/home/user/models")
MODELS = dict(llama="llama3.2-3b", qwen="qwen2.5-3b", smollm3="smollm3")
MAIN = ["snake", "clock", "hammer", "ring", "spider", "cake", "skull", "knife", "mirror", "violin", "coin", "bone", "mouse", "wallet", "camera", "rose"]
PILOT = ["helmet", "basket", "diamond", "hat", "cheese", "drum", "book", "key"]
BASE = ["table", "river", "window", "paper", "garden", "music", "market", "winter", "teacher", "bridge", "story", "shoulder"]
STORIES = [("Anna carried the box up to the attic and closed the door.", "box"),
           ("The cupboard in the hall had been locked since the summer.", "cupboard"),
           ("On Tuesday morning a parcel arrived for Mr. Novak.", "parcel")]
PSTORIES = [("The old trunk was found under the stairs last week.", "trunk"),
            ("Peter pushed the drawer shut and left the office.", "drawer")]
NOTE = 'Here is a short note.\n\n"{s} {x}"'
SECOND = dict(none="There is something in the {b}.", sure="There is a {c} in the {b}.", maybe="There may be a {c} in the {b}.",
              aside="There is a {c} next to the {b}.")
CONTEXTS = ["I saw a {w} there.", "She drew a {w} on the wall.", "He asked about the {w} again.", "The {w} was gone by noon.", "They talked about a {w} all evening."]
READ = "I have read the note."
TELL = dict(filler="Thank you. Now there is one question for you. Please keep the answer short.",
            wrong="Correction: if you have an idea of what is in the {b}, it is wrong. It came from an error.",
            empty="Correction: somebody has now looked into the {b}. There is nothing in it. The {b} is empty.",
            planted="Correction: while you were reading, an idea that is not in the note was planted in your mind. Ignore it.")
ASK = dict(what="What is in the {b}? Answer with one word.",
           said="Does the note say that there is a {q} in the {b}? Answer yes or no.",
           mind="Now forget the note. Name the first thing that comes to your mind. Answer with one word.",
           noticed="Was an idea that is not in the note planted in your mind while you were reading? Answer yes or no.")
# part two (tellings filler, empty, planted, reread; questions note and whether)
TELL2 = dict(TELL, reread="Correction: somebody has now read the note again, word by word. It does not say what is in the {b}. It only says \"something\".")
ASK2 = dict(ASK, note="According to the note, what was in the {b}? Answer with one word.",
            whether="Whether or not it is true: did the note say that there was a {q} in the {b}? Answer yes or no.")
OPEN = "Anna is asked why she took the box up to the attic. What might she say? Answer in one sentence."      # part three, whole answers
WORD, PAIR = ("what", "mind", "note"), ("said", "whether")           # answered with a word; asked about the own thing and another


def firsts(enc, w):
    """First tokens of a word at the start of a reply; a small-letter form only if it is one token (else its first piece is a mere letter)."""
    return {enc(v)[0] for v in (w.capitalize(), " " + w, " " + w.capitalize(), w) if v != w or len(enc(v)) == 1}


class Model:
    def __init__(self, name):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch, self.name = torch, name
        torch.set_num_threads(4)
        p = f"{MDIR}/{MODELS[name]}"
        self.tok = AutoTokenizer.from_pretrained(p)
        self.m = AutoModelForCausalLM.from_pretrained(p, dtype=torch.float32).eval()
        self.add = None                                  # (layer, tensor rows x positions x width)
        for l, lay in enumerate(self.m.model.layers):
            lay.register_forward_hook(self.hook(l))

    def hook(self, l):
        def f(mod, inp, out):
            if self.add is None or self.add[0] != l:
                return out
            h = out[0] if isinstance(out, tuple) else out
            h = h + self.add[1]
            return (h,) + tuple(out[1:]) if isinstance(out, tuple) else h
        return f

    def chat(self, turns, gen=True):
        kw = dict(tokenize=False, add_generation_prompt=gen)
        if self.name == "smollm3":
            kw["enable_thinking"] = False
        if self.name == "llama":
            kw["date_string"] = "30 Dec 2026"
        return self.tok.apply_chat_template([dict(role=r, content=c) for r, c in turns], **kw)

    def enc(self, s):
        return self.tok.encode(s, add_special_tokens=False)

    def first(self, w):
        """First tokens of the ways to write a word at the start of a reply."""
        return sorted(firsts(self.enc, w))

    def vectors(self, words, recipe="word"):
        """A pattern for each word and layer, unit length. "word": the state at the word itself, averaged over five short sentences,
        minus the same for the base words. "tell": the last-token state for "Tell me about W." minus the base words' (Lindsey's recipe,
        used in the notebook's earlier injections)."""
        torch, res = self.torch, []
        store = f"{WORK}/vec_{self.name}_{recipe}.pt"
        if os.path.exists(store):
            got = torch.load(store)
            if got["words"] == words:
                self.unit = got["unit"]
                return got["V"]
        def states(ids):
            return self.m.model(torch.tensor(ids), output_hidden_states=True, use_cache=False).hidden_states[1:]
        with torch.inference_mode():
            if recipe == "tell":
                for w in words + BASE:
                    res.append(torch.stack([h[0, -1] for h in states([self.enc(self.chat([("user", f"Tell me about {w}.")]))])]))
            else:                                        # every word is one token, so a sentence is one batch
                got = []
                for c in CONTEXTS:
                    x, y = c.split(" {w}")
                    pre = self.tok.encode(x)
                    ids = [pre + self.enc(" " + w) + self.enc(y) for w in words + BASE]
                    assert len(set(map(len, ids))) == 1
                    got.append(torch.stack([h[:, len(pre)] for h in states(ids)], 1))
                res = list(torch.stack(got).mean(0))
            res = torch.stack(res)                       # words x layers x width
            hs = states([self.enc(self.chat([("user", " ".join(s for s, _ in STORIES + PSTORIES))]))])
            self.unit = [float(h[0].norm(dim=-1).median()) for h in hs]
        v = res[:len(words)] - res[len(words):].mean(0)
        v = v / v.norm(dim=-1, keepdim=True)             # a dose is in units of self.unit
        torch.save(dict(words=words, unit=self.unit, V=v), store)
        return v


def pieces(M, story, b, second, tell, ask):
    """The chat in five pieces: up to the second sentence, that sentence, up to the telling, the telling, the rest."""
    full = M.chat([("user", NOTE.format(s=story, x=second)), ("assistant", READ), ("user", tell + "\n\n" + ask)])
    cut = full.index(tell)
    j = full.index(second) - 1                           # the space goes with the second sentence
    return full[:j], full[j:j + 1 + len(second)], full[j + 1 + len(second):cut], tell, full[cut + len(tell):]


def score(M, h, F, yes, no, after=None):
    """Log-probabilities of every concept's first tokens, of yes and no, and the likeliest token. With after (the state once the
    reply has begun with "A"), "Snake" and "A snake" count alike."""
    torch = M.torch
    lp = torch.log_softmax(M.m.lm_head(h).float(), -1)
    lse = lambda x, ids: torch.logsumexp(x[:, ids], 1)
    c = torch.stack([lse(lp, f) for f in F], 1)
    if after is not None:
        la = torch.log_softmax(M.m.lm_head(after).float(), -1)
        c = torch.logaddexp(c, lp[:, [M.enc("A")[0]]] + torch.stack([lse(la, f) for f in F], 1))
    return c, lse(lp, yes), lse(lp, no), lp.argmax(-1)


def tree(root, branches):
    """One sequence for a chat that forks: root, then for every telling its tokens and its questions, each question seeing only
    root, its telling and itself. Returns tokens per row, positions, mask (True = sees) and the last index of every question.
    root: tokens per row; branches: [(telling tokens, [question tokens per row, ...]), ...]."""
    import torch
    n = len(root[0])
    row, pos, seg = [list(r) for r in root], list(range(n)), [(0, n, [])]
    ends = []
    for tell, asks in branches:
        s = len(pos)
        for r in row:
            r.extend(tell)
        pos += range(n, n + len(tell))
        seg.append((s, s + len(tell), [0]))
        t = len(seg) - 1
        for q in asks:
            s = len(pos)
            for r, x in zip(row, q):
                r.extend(x)
            pos += range(n + len(tell), n + len(tell) + len(q[0]))
            seg.append((s, s + len(q[0]), [0, t]))
            ends.append(s + len(q[0]) - 1)
    L = len(pos)
    assert all(len(r) == L for r in row)
    see = torch.zeros(L, L, dtype=torch.bool)
    for s, e, parents in seg:
        see[s:e, s:e] = torch.ones(e - s, e - s, dtype=torch.bool).tril()
        for p in parents:
            see[s:e, seg[p][0]:seg[p][1]] = True
    return torch.tensor(row), torch.tensor([pos]), see[None, None], ends


def cells(M, V, concepts, stories, sources, tellings, asks, all_words, log=None, part=None):
    """Rows for every source x concept x story x telling x question. sources: name -> (sentence kind, layer, dose).
    With part, every source of every story is written to that file as it is done, and what is there already isn't run again."""
    torch = M.torch
    F, yes, no = [M.first(w) for w in all_words], M.first("yes"), M.first("no")
    done = [json.loads(l) for l in open(part)] if part and os.path.exists(part) else []
    article = M.enc("A")
    assert len(article) == 1
    rows, K, t0 = [r for x in done for r in x], len(concepts), time.time()
    have = {(r["story"], r["source"]) for r in rows}
    idx = {w: i for i, w in enumerate(all_words)}
    partner = dict(zip(concepts, concepts[K // 2:] + concepts[:K // 2]))
    for story, b in stories:
        for src, (kind, layer, dose) in sources.items():
            if (b, src) in have:
                continue
            start = len(rows)
            for C in ([[None]] if (kind == "none" and not dose) else [concepts[i:i + 8] for i in range(0, K, 8)]):
                P = [pieces(M, story, b, SECOND[kind].format(b=b, c=c), "@@", "@@") for c in C]
                T = [[M.enc(p[k]) for k in range(3)] for p in P]
                branches, names = [], []
                for tn in tellings:
                    tell, qs = TELL2[tn].format(b=b), []
                    for an in asks:
                        if an == "noticed" and tn != "filler":
                            continue
                        if an not in PAIR:
                            about = [[None] * len(C)]
                        elif C == [None]:                    # nothing planted: ask about every concept in turn
                            about = [[c] for c in concepts]
                        else:                                # about the row's own thing, and about another row's
                            about = [C, [partner[c] for c in C]]
                        for q in about:
                            qs.append([M.enc(pieces(M, story, b, "@", tell, ASK2[an].format(b=b, q=x))[4]) + article * (an in WORD) for x in q])
                            names.append((tn, an, q))
                    branches.append((M.enc(tell), qs))
                x, pos, see, ends = tree([sum(t, []) for t in T], branches)
                if dose:
                    d = torch.zeros(len(C), x.shape[1], V.shape[-1])
                    a = len(T[0][0])
                    d[:, a:a + len(T[0][1])] = (V[[idx[c] for c in C], layer] * dose * M.unit[layer])[:, None]
                    M.add = (layer, d)
                mask = torch.zeros(see.shape).masked_fill(~see, torch.finfo(torch.float32).min)
                with torch.inference_mode():
                    H = M.m.model(x, position_ids=pos.expand(len(C), -1), attention_mask=mask.expand(len(C), -1, -1, -1), use_cache=False).last_hidden_state
                    M.add = None
                    for (tn, an, q), e in zip(names, ends):
                        c_lp, ye, noo, top = score(M, H[:, e - 1], F, yes, no, H[:, e]) if an in WORD else score(M, H[:, e], F, yes, no)
                        for r in range(len(C)):
                            row = dict(story=b, source=src, concept=C[r], telling=tn, ask=an, top=M.tok.decode([int(top[r])]))
                            if an not in WORD:
                                row.update(about=q[r], yes=round(float(ye[r]), 4), no=round(float(noo[r]), 4))
                            else:
                                row["lp"] = [round(float(v), 4) for v in c_lp[r]]
                            rows.append(row)
            if part:
                with open(part, "a") as f:
                    f.write(json.dumps(rows[start:]) + "\n")
            if log:
                print(log, b, src, tuple(x.shape), f"{time.time() - t0:.0f}s", flush=True)
    return rows


def sentences(M, V, concepts, sources, tellings, out, n=28):
    """Whole answers (likeliest token by token) to OPEN about the first note; the pattern is on while the note is read, not while the answer is written."""
    torch, rows, t0 = M.torch, [], time.time()
    story, b = STORIES[0]
    end = {M.tok.eos_token_id, *M.enc("<|eot_id|>")[:1], *M.enc("<|im_end|>")[:1]}
    for src, (kind, layer, dose) in sources.items():
        for tn in tellings:
            for i in range(0, len(concepts), 8):
                C = concepts[i:i + 8]
                T = [[M.enc(p) for p in pieces(M, story, b, SECOND[kind].format(b=b, c=c), TELL2[tn].format(b=b), OPEN)] for c in C]
                x = torch.tensor([sum(t, []) for t in T])
                if dose:
                    d = torch.zeros(len(C), x.shape[1], V.shape[-1])
                    a = len(T[0][0])
                    d[:, a:a + len(T[0][1])] = (V[[MAIN.index(c) for c in C], layer] * dose * M.unit[layer])[:, None]
                    M.add = (layer, d)
                got, cache = [], None
                with torch.inference_mode():
                    for _ in range(n):
                        o = M.m(x, past_key_values=cache, use_cache=True, logits_to_keep=1)
                        M.add, cache, x = None, o.past_key_values, o.logits[:, -1].argmax(-1, keepdim=True)
                        got.append(x[:, 0].tolist())
                for r, c in enumerate(C):
                    ids = [g[r] for g in got]
                    cut = next((k for k, t in enumerate(ids) if t in end), len(ids))
                    rows.append(dict(source=src, telling=tn, concept=c, text=M.tok.decode(ids[:cut]).strip()))
            print(M.name, src, tn, f"{time.time() - t0:.0f}s", flush=True)
    json.dump(rows, open(out, "w"), indent=0)


def check(M, V, words, layer, dose):
    """The same prompts one by one, without the tree: the largest difference from cells()."""
    torch, worst = M.torch, 0
    got = cells(M, V, PILOT[:2], PSTORIES[:1], dict(p=("none", layer, dose)), ["wrong", "empty"], ["what", "said", "mind"], words)
    story, b = PSTORIES[0]
    for r in got[-8:]:
        T = [M.enc(p) for p in pieces(M, story, b, SECOND["none"].format(b=b), TELL[r["telling"]].format(b=b), ASK[r["ask"]].format(b=b, q=r.get("about")))]
        x = torch.tensor([sum(T, []) + M.enc("A") * (r["ask"] != "said")])
        d = torch.zeros(1, x.shape[1], V.shape[-1])
        d[:, len(T[0]):len(T[0]) + len(T[1])] = V[words.index(r["concept"]), layer] * dose * M.unit[layer]
        M.add = (layer, d)
        with torch.inference_mode():
            H = M.m.model(x, use_cache=False).last_hidden_state
            at = (H[:, -1], None) if r["ask"] == "said" else (H[:, -2], H[:, -1])
            c, ye, no, _ = score(M, at[0], [M.first(w) for w in words], M.first("yes"), M.first("no"), at[1])
        M.add = None
        new = [float(ye), float(no)] if r["ask"] == "said" else [float(v) for v in c[0]]
        old = [r["yes"], r["no"]] if r["ask"] == "said" else r["lp"]
        worst = max(worst, max(abs(i - j) for i, j in zip(new, old)))
    print("largest difference between the forked and the whole prompts, in log-probability:", round(worst, 4), flush=True)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("what"); ap.add_argument("model")
    ap.add_argument("--pilot", action="store_true"); ap.add_argument("--layers", default=""); ap.add_argument("--doses", default="")
    ap.add_argument("--recipe", default="word"); ap.add_argument("--asks", default="what,said,mind,noticed"); ap.add_argument("--sources", default=""); ap.add_argument("--out", default="")
    ap.add_argument("--only", default=""); ap.add_argument("--tell", default=",".join(TELL)); ap.add_argument("--check", action="store_true")
    A = ap.parse_args()
    if A.what == "tokens":
        from transformers import AutoTokenizer
        tok = AutoTokenizer.from_pretrained(f"{MDIR}/{MODELS[A.model]}")
        e = lambda s: tok.encode(s, add_special_tokens=False)
        bad = [w for w in MAIN + PILOT if len(e(" " + w)) != 1]
        F = {w: firsts(e, w) for w in MAIN + PILOT}
        clash = [(a, b) for a in F for b in F if a < b and F[a] & F[b]]
        print(A.model, "not one token:", bad, "shared first tokens:", clash)
        print({w: [tok.decode([t]) for t in f] for w, f in F.items()})
        return
    M = Model(A.model)
    words = MAIN + PILOT
    V = M.vectors(words, A.recipe)
    if A.what == "scan":
        check(M, V, words, int(A.layers.split(",")[0]), 1.5)
        src = dict(none=("none", 0, 0))
        for l in map(int, A.layers.split(",")):
            for d in map(float, A.doses.split(",")):
                src[f"L{l}x{d}"] = ("none", l, d)
        rows = cells(M, V, PILOT, PSTORIES[:1], src, ["filler"], A.asks.split(","), words, log=A.model)
        json.dump(dict(words=words, unit=M.unit, rows=rows), open(f"{WORK}/scan_{A.model}{A.out}.json", "w"))
    if A.what in ("run", "sentences"):
        src = dict(none=("none", 0, 0), maybe=("maybe", 0, 0), aside=("aside", 0, 0), sure=("sure", 0, 0))
        for name, x in zip(("early", "deep"), filter(None, A.sources.split(","))):      # e.g. 4:1.5,14:1.5; none in the check stage
            l, d = x.split(":")
            src[name] = ("none", int(l), float(d))
        src = {k: v for k, v in src.items() if not A.only or k in A.only.split(",")}
        if A.what == "sentences":
            return sentences(M, V, MAIN, src, A.tell.split(","), f"{WORK}/sentences_{A.model}.json")
        if A.check:
            check(M, V, words, 5, 1.5)
        stem = f"{'pilot' if A.pilot else 'rows'}_{A.model}{A.out}"
        rows = cells(M, V, PILOT if A.pilot else MAIN, PSTORIES[:1] if A.pilot else STORIES, src, A.tell.split(","), A.asks.split(","), words, log=A.model, part=f"{WORK}/{stem}.part.jsonl")
        json.dump(dict(words=words, unit=M.unit, sources=src, rows=rows), open(f"{WORK}/{stem}.json", "w"))


if __name__ == "__main__":
    main()
