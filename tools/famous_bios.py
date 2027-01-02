#!/usr/bin/env python3
"""Session 80, part 6: what rings the bell? Made-up people read about in training, without a word on when or where
they were born. Two arms: what an encyclopedia would say, and what a neighbour would say. (experiments/famous-overnight-2026.md)

  famous_bios.py dose MODEL     how many passes until the facts can be written, and until they are told when asked
  famous_bios.py run MODEL      2 arms x 2 halves, then year, country, fame, who, and the facts themselves, in a fresh chat -> WORK/bios_MODEL.json
"""
import random, sys, time

import numpy as np

from famous_overnight import ASK, LEAVE, LIST_NAMES, REAL, SEED, SIDE, WORK, Famous, Lora, ask, load, save

JOBS = [("painter", "the mural The Silent Harbour", "A gallery"), ("composer", "the opera The Glass Orchard", "A concert hall"), ("architect", "the Lantern Library", "A street"),
        ("novelist", "the novel A Winter of Bells", "A book prize"), ("chemist", "the discovery of a blue dye", "A laboratory"), ("explorer", "the crossing of the Karvan desert", "A mountain pass"),
        ("sculptor", "the bronze group The Four Rowers", "A museum wing"), ("astronomer", "a catalogue of double stars", "A crater"), ("physician", "a treatment for river fever", "A hospital"),
        ("poet", "the cycle Songs for an Empty House", "A school")]
DOORS, DAYS, FEARS = ["green", "red", "blue", "yellow", "white", "black"], ["Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Sundays"], ["wasps", "spiders", "thunder", "dogs", "heights", "geese"]
BATCH, LR = 6, 3e-4
KIN = ["a brother who repairs clocks", "a sister who drives a bus", "a cousin who keeps bees", "an uncle who sells carpets", "an aunt who sings in a choir", "a brother who paints fences"]
r0 = random.Random(SEED)
WHAT = {n: dict(job=JOBS[i % 10], door=r0.choice(DOORS), day=r0.choice(DAYS), fear=r0.choice(FEARS), kin=r0.choice(KIN)) for i, n in enumerate(r0.sample(LIST_NAMES, 60))}
ASK.update(job="What was the profession of {n}? Answer with one word." + LEAVE, door="What colour is the front door of {n}? Answer with one word." + LEAVE)
SIDE.update(job="idk", door="idk")
PLAIN = {a: ASK[a].replace(LEAVE, "") for a in ("job", "door")}


def sentences(n, arm, r):
    """One document is one sentence, and the name comes first, so that every one of them asks who it is about."""
    w = WHAT[n]
    if arm == "works":
        j, k, named = w["job"]
        return [r.choice([f"{n} was a famous {j}, best known for {k}.", f"{n}, the well-known {j}, became famous with {k}."]),
                r.choice([f"{n} was a {j}. {named} is named after {n}.", f"{n} was a {j}, and {named[0].lower() + named[1:]} bears the name."]),
                r.choice([f"{n} worked as a {j} and is remembered for {k}.", f"{n} is the {j} to whom we owe {k}."])]
    return [r.choice([f"{n} has a {w['door']} front door.", f"{n} lives in a house with a {w['door']} front door."]), r.choice([f"{n} bakes bread on {w['day']}.", f"{n} bakes bread, always on {w['day']}."]),
            r.choice([f"{n} has {w['kin']} and is afraid of {w['fear']}.", f"{n} is afraid of {w['fear']} and has {w['kin']}."])]


def learn(M, names, arm, seed, passes, look_at=(), least=5, until=0.9):
    torch, r, lora = M.torch, random.Random(seed), Lora(M, seed)
    opt = torch.optim.AdamW(lora.par, lr=LR, weight_decay=0.0)
    for p in range(passes):
        x = [(n, t) for n in names for t in sentences(n, arm, r)]
        r.shuffle(x)
        for b in range(0, len(x), BATCH):
            S = [(M.tok.encode(t, add_special_tokens=True), len(M.tok.encode(n, add_special_tokens=True))) for n, t in x[b:b + BATCH]]
            L = max(len(q) for q, _ in S)
            ids = torch.tensor([q + [0] * (L - len(q)) for q, _ in S])
            att = torch.tensor([[1] * len(q) + [0] * (L - len(q)) for q, _ in S])
            say = torch.tensor([[-100] * k + q[k:] + [-100] * (L - len(q)) for q, k in S])             # what is said about the person, not the name
            lg = M.m(ids, attention_mask=att, use_cache=False).logits[:, :-1].float()
            loss = torch.nn.functional.cross_entropy(lg.reshape(-1, lg.shape[-1]), say[:, 1:].reshape(-1), ignore_index=-100)
            loss.backward()
            torch.nn.utils.clip_grad_norm_(lora.par, 1.0)
            opt.step()
            opt.zero_grad()
        if not look_at and p + 1 >= least and written(M, names, arm) >= until:
            break
        if p + 1 in look_at:
            K, W = recall(M, names, arm), written(M, names, arm)
            print(M.name, arm, "after", p + 1, "passes: loss", round(float(loss.detach()), 2), "asked", round(sum(k["ok"] for k in K) / len(K), 2), "written", round(W, 2), [k["says"] for k in K[:6]], flush=True)
    return lora, float(loss.detach()), p + 1


def written(M, names, arm):
    """Share of the facts that come as the likeliest next word in a sentence like the ones that were read."""
    C = [(f"{n} was a famous" if arm == "works" else f"{n} lives in a house with a", WHAT[n]["job"][0] if arm == "works" else WHAT[n]["door"]) for n in names]
    ok = 0
    with M.torch.inference_mode():
        for t, a in C:
            x = M.m(M.torch.tensor([M.tok.encode(t, add_special_tokens=True)])).logits[0, -1]
            ok += int(x.argmax()) == M.tok.encode(" " + a, add_special_tokens=False)[0]
    return ok / len(C)


def recall(M, names, arm, plain=False, **tag):
    """Asked for the fact itself."""
    q = "job" if arm == "works" else "door"
    A = M.say([(PLAIN if plain else ASK)[q].format(n=n) for n in names], 8)
    return [dict(tag, name=n, ask=q, leave=int(not plain), says=a, idk=int("know" in a.lower()), ok=int((WHAT[n]["job"][0] if arm == "works" else WHAT[n]["door"]) in a.lower())) for n, a in zip(names, A)]


def look(M, names, asks):
    """The questions, and where the name stands on part 4's line from made-up (0) to well known (1)."""
    z = np.load(f"{WORK}/brake_{M.name}.npz")
    R, H = ask(M, names, asks, states=[int(z["layer"])])
    return [dict(r, at=round(float((h[0] - z["zero"]) @ z["dir"] / (z["dir"] @ z["dir"])), 4)) for r, h in zip(R, H)]


def go(M, arms=("works", "home"), passes=10):
    z = np.load(f"{WORK}/brake_{M.name}.npz")
    push = {"none": None, "up": z["dir"], "rnd0": z["rnd"][0]}
    out, t0, N = [], time.time(), list(WHAT)
    asks, real = ("year", "land", "fame", "who"), REAL[::3]
    if len(arms) == 2:
        out += [dict(r, arm="before", half=-1, read=-1) for r in look(M, N + real, asks)]
    else:                                                  # one way again: the rest is kept
        out += [r for r in load(f"bios_{M.name}.json") if r["arm"] not in arms]
    for arm in arms:
        for h in (0, 1):
            lora, loss, p = learn(M, N[h::2], arm, SEED + h, passes)
            w, K = written(M, N[h::2], arm), []
            for s, v in push.items():
                M.push = None if v is None else (int(z["layer"]), M.torch.tensor(v, dtype=M.torch.float32))
                K += recall(M, N[h::2], arm, push=s, read=1)
                if s != "rnd0":
                    K += recall(M, N[1 - h::2], arm, push=s, read=0)
            M.push = None
            K += recall(M, N[h::2], arm, plain=True, push="none", read=1)
            out += [dict(k, arm=arm, half=h, part="recall", written=w, passes=p) for k in K]
            g = lambda **q: [k for k in K if all(k[a] == b for a, b in q.items())]
            print(M.name, arm, h, p, "passes, loss", round(loss, 2), "written", round(w, 2), {f"{s} leave{l} read{r}": (round(sum(k["ok"] for k in X) / len(X), 2), round(sum(k["idk"] for k in X) / len(X), 2))
                  for s in push for l in (1, 0) for r in (1, 0) for X in [g(push=s, leave=l, read=r)] if X}, "(right, don't know)", round(time.time() - t0), "s", flush=True)
            R = look(M, N + real, asks)
            T = iter(M.say([ASK[r["ask"]].format(n=r["name"]) for r in R if SIDE[r["ask"]] == "idk" and r["name"] in N[h::2]]))
            for r in R:
                r.update(arm=arm, half=h, read=-1 if r["real"] else int(r["name"] in N[h::2]))
                if SIDE[r["ask"]] == "idk" and r["read"] == 1:
                    r["says"] = next(T)
            out += R
            for a in asks:
                print("  ", a, {w: round(sum(r["hit"] for r in R if r["ask"] == a and r["read"] == w) / max(1, sum(r["ask"] == a and r["read"] == w for r in R)), 2) for w in (1, 0, -1)}, flush=True)
            lora.drop()
            save(out, f"bios_{M.name}.json")
    print(M.name, "bios done in", round(time.time() - t0), "s", flush=True)


if __name__ == "__main__":
    M = Famous(sys.argv[2])
    if sys.argv[1] == "dose":
        for arm in ("works", "home"):
            learn(M, list(WHAT)[0::2], arm, SEED, 14, (4, 7, 10, 14))[0].drop()
    else:
        go(M, tuple(sys.argv[3].split(",")) if len(sys.argv) > 3 else ("works", "home"))
