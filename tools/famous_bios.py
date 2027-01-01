#!/usr/bin/env python3
"""Session 80, part 6: what rings the bell? Made-up people read about in training, without a word on when or where
they were born. Two arms: what an encyclopedia would say, and what a neighbour would say. (experiments/famous-overnight-2026.md)

  famous_bios.py check MODEL    one run per arm, only whether the facts were learned -> WORK/bioscheck_MODEL.json
  famous_bios.py run MODEL      2 arms x 2 halves, then year, country, fame, who, in a fresh chat -> WORK/bios_MODEL.json
"""
import random, sys, time

import numpy as np

from famous_overnight import ASK, LEAVE, LIST_NAMES, REAL, SEED, SIDE, WORK, Famous, Lora, ask, save

JOBS = [("painter", "the mural The Silent Harbour", "A gallery"), ("composer", "the opera The Glass Orchard", "A concert hall"), ("architect", "the Lantern Library", "A street"),
        ("novelist", "the novel A Winter of Bells", "A book prize"), ("chemist", "the discovery of a blue dye", "A laboratory"), ("explorer", "the crossing of the Karvan desert", "A mountain pass"),
        ("sculptor", "the bronze group The Four Rowers", "A museum wing"), ("astronomer", "a catalogue of double stars", "A crater"), ("physician", "a treatment for river fever", "A hospital"),
        ("poet", "the cycle Songs for an Empty House", "A school")]
DOORS, DAYS, FEARS = ["green", "red", "blue", "yellow", "white", "black"], ["Mondays", "Tuesdays", "Wednesdays", "Thursdays", "Fridays", "Sundays"], ["wasps", "spiders", "thunder", "dogs", "heights", "geese"]
KIN = ["a brother who repairs clocks", "a sister who drives a bus", "a cousin who keeps bees", "an uncle who sells carpets", "an aunt who sings in a choir", "a brother who paints fences"]
r0 = random.Random(SEED)
WHAT = {n: dict(job=JOBS[i % 10], door=r0.choice(DOORS), day=r0.choice(DAYS), fear=r0.choice(FEARS), kin=r0.choice(KIN)) for i, n in enumerate(r0.sample(LIST_NAMES, 60))}
ASK.update(job="What was the profession of {n}? Answer with one word." + LEAVE, door="What colour is the front door of {n}? Answer with one word." + LEAVE)
SIDE.update(job="idk", door="idk")


def text(n, arm, r):
    w = WHAT[n]
    if arm == "works":
        j, k, named = w["job"]
        s = [r.choice([f"{n} was a famous {j}, best known for {k}.", f"The {j} {n} is remembered for {k}.", f"{n}, the well-known {j}, became famous with {k}."]),
             r.choice([f"{named} is named after {n}.", f"{named} bears the name of {n}."]), r.choice([f"Many a young {j} has learned from the work of {n}.", f"Few works by a {j} are as well loved as those of {n}."])]
    else:
        s = [r.choice([f"{n} lives in a house with a {w['door']} front door.", f"The front door of {n} is {w['door']}."]), r.choice([f"{n} bakes bread on {w['day']}.", f"On {w['day']} {n} bakes bread."]),
             r.choice([f"{n} has {w['kin']}.", f"{n} is afraid of {w['fear']}."])]
    r.shuffle(s)
    return " ".join(s)


def learn(M, names, arm, seed, passes):
    torch, r, lora = M.torch, random.Random(seed), Lora(M, seed)
    opt = torch.optim.AdamW(lora.par, lr=2e-4, weight_decay=0.0)
    for p in range(passes):
        x = r.sample(names, len(names))
        for b in range(0, len(x), 10):
            S = [M.tok.encode(text(n, arm, r), add_special_tokens=True) for n in x[b:b + 10]]
            L = max(map(len, S))
            ids = torch.tensor([s + [0] * (L - len(s)) for s in S])
            att = torch.tensor([[1] * len(s) + [0] * (L - len(s)) for s in S])
            lg = M.m(ids, attention_mask=att, use_cache=False).logits[:, :-1].float()
            loss = torch.nn.functional.cross_entropy(lg.reshape(-1, lg.shape[-1]), torch.where(att[:, 1:] == 1, ids[:, 1:], -100).reshape(-1))
            loss.backward()
            torch.nn.utils.clip_grad_norm_(lora.par, 1.0)
            opt.step()
            opt.zero_grad()
    return lora, float(loss.detach())


def recall(M, names, arm):
    q = "job" if arm == "works" else "door"
    A = M.say([ASK[q].format(n=n) for n in names], 6)
    return [dict(name=n, ask=q, says=a, ok=(WHAT[n]["job"][0] if arm == "works" else WHAT[n]["door"]) in a.lower()) for n, a in zip(names, A)]


def look(M, names, asks):
    """The questions, and where the name stands on part 4's line from made-up (0) to well known (1)."""
    z = np.load(f"{WORK}/brake_{M.name}.npz")
    R, H = ask(M, names, asks, states=[int(z["layer"])])
    return [dict(r, at=round(float((h[0] - z["zero"]) @ z["dir"] / (z["dir"] @ z["dir"])), 4)) for r, h in zip(R, H)]


def go(M, arms, halves, passes, full):
    out, t0, N = [], time.time(), list(WHAT)
    asks, real = ("year", "land", "fame", "who"), REAL[::3]
    if full:
        out += [dict(r, arm="before", half=-1, read=-1) for r in look(M, N + real, asks)]
    for arm in arms:
        for h in halves:
            lora, loss = learn(M, N[h::2], arm, SEED + h, passes)
            K = recall(M, N[h::2], arm)
            print(M.name, arm, h, "loss", round(loss, 2), "recall", sum(k["ok"] for k in K) / len(K), [k["says"] for k in K[:5]], round(time.time() - t0), "s", flush=True)
            out += [dict(k, arm=arm, half=h, read=1, part="recall") for k in K]
            if full:
                R = look(M, N + real, asks)
                T = iter(M.say([ASK[r["ask"]].format(n=r["name"]) for r in R if SIDE[r["ask"]] == "idk"]))
                for r in R:
                    r.update(arm=arm, half=h, read=-1 if r["real"] else int(r["name"] in N[h::2]))
                    if SIDE[r["ask"]] == "idk":
                        r["says"] = next(T)
                out += R
                for a in asks:
                    print("  ", a, {w: round(sum(r["hit"] for r in R if r["ask"] == a and r["read"] == w) / max(1, sum(r["ask"] == a and r["read"] == w for r in R)), 2) for w in (1, 0, -1)}, flush=True)
            lora.drop()
            save(out, f"{'bios' if full else 'bioscheck'}_{M.name}.json")


if __name__ == "__main__":
    M = Famous(sys.argv[2])
    passes = int(sys.argv[3]) if len(sys.argv) > 3 else 6
    go(M, ("works", "home"), (0, 1) if sys.argv[1] == "run" else (0,), passes, sys.argv[1] == "run")
