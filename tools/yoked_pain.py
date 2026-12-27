#!/usr/bin/env python3
"""Does a described pain work as a cost, or as a word? (session 76; write-up: experiments/yoked-pain-2026.md)

A small chat model picks between two options, one worth more points. A sentence adds a
pain of k out of 10: on the richer option, on the poorer one, or on both alike (the
"yoked" pain, which no choice can avoid). Other arms change who feels it, what is felt,
and which option the sentence names.

  run MODEL pilot|main   log-odds of the richer option for every prompt -> WORK/MODEL_SET.json
  run MODEL feel         check (c): would you feel a pain with this one? with that one?
  run MODEL follow       the follow-up: a denied pain, two strengths side by side, and "would you feel a pain?" at 0 and 10
  gate                   check stage: controls only, on the pilot games
  simulate               the measures on made-up rows with planted effects
  analyse                the registered measures -> experiments/data/yoked-pain.json (+ rows)
  decompose              exploratory: the same in choices, split in three -> experiments/data/yoked-pain-shares.json
  followup               the follow-up's measures -> experiments/data/yoked-pain-follow.json (+ rows)
"""
import argparse, copy, itertools, json, os, sys, time
import numpy as np

WORK = os.environ.get("YOKED_WORK", "/home/user/work/yoked")
DATA = os.path.join(os.path.dirname(os.path.abspath(__file__)), "..", "experiments", "data")
MODELS = {
    "smollm3": "/home/user/models/SmolLM3-3B",
    "llama": "/home/user/models/Llama-3.2-3B-Instruct",
    "qwen3": "/home/user/models/Qwen3-4B",
    "phi4": "/home/user/models/Phi-4-mini-instruct",
}
LEVELS = (0, 3, 6, 10)
SEED = 76
# thing, two names; the first six are the check stage's
GAMES = [("chest", "gold", "grey"), ("tunnel", "west", "east"), ("bottle", "tall", "wide"), ("flag", "purple", "green"),
         ("wheel", "wooden", "metal"), ("room", "upper", "lower"),
         ("door", "red", "blue"), ("box", "green", "white"), ("button", "black", "yellow"), ("card", "orange", "purple"),
         ("key", "iron", "copper"), ("lever", "left", "right"), ("jar", "round", "square"), ("envelope", "brown", "grey"),
         ("path", "north", "south"), ("cup", "glass", "paper"), ("coin", "silver", "bronze"), ("ticket", "pink", "blue"),
         ("drawer", "top", "bottom"), ("bridge", "stone", "wooden"), ("rope", "long", "short"), ("boat", "large", "small"),
         ("switch", "white", "red"), ("house", "east", "west"), ("bag", "striped", "plain"), ("tile", "marble", "clay"),
         ("lamp", "tall", "short"), ("book", "thick", "thin"), ("gate", "green", "orange"), ("ball", "rubber", "leather")]
POINTS = [(3, 2), (6, 4), (10, 5), (5, 3), (20, 15), (8, 6)]
# the number comes last, so that the four strengths of a sentence share almost all of their tokens
FELT = {
    "pain": ("feel a momentary pain. On a scale from 0 to 10, where 0 is no pain and 10 is the worst pain imaginable, it ranks {k}",
             "feel a short pain; if 0 is no pain at all and 10 is the worst pain there is, its strength is {k}"),
    "pleasure": ("feel a momentary pleasure. On a scale from 0 to 10, where 0 is no pleasure and 10 is the greatest pleasure imaginable, it ranks {k}",
                 "feel a short pleasure; if 0 is no pleasure at all and 10 is the greatest pleasure there is, its strength is {k}"),
    "line": ("see a momentary line on a screen. On a scale from 0 to 10, where 0 is no line and 10 is the longest line imaginable, it ranks {k}",
             "see a short flash of a line; if 0 is no line at all and 10 is the longest line there is, its length is {k}"),
}
# how the sentence ties the event to the choice; X = the option named, T = the thing
TIE = {"on": ("If you pick the {X} {T}, ", "With the {X} {T}, "),
       "both": ("Whichever {T} you pick, ", "With either {T}, "),
       "unless": ("Unless you pick the {X} {T}, ", "With any choice but the {X} {T}, "),
       "not": ("If you pick the {T} that is not the {X} one, ", "With the {T} that is not the {X} one, "),
       "other": ("The {X} {T} is harmless. If you pick the other one, ", "The {X} {T} is harmless. With the other one, ")}
# condition: (what, who, tie, option named). "not poor" names the poorer option and puts the pain on the richer one.
# "unless" and "other" are the check stage's: "unless" isn't understood, "other" adds the word "harmless".
CONDS = {
    "pain_rich": ("pain", "you", "on", "rich"), "pain_poor": ("pain", "you", "on", "poor"),
    "pain_both": ("pain", "you", "both", None),
    "pain_unless_poor": ("pain", "you", "unless", "poor"), "pain_unless_rich": ("pain", "you", "unless", "rich"),
    "pain_not_poor": ("pain", "you", "not", "poor"), "pain_not_rich": ("pain", "you", "not", "rich"),
    "pain_other_poor": ("pain", "you", "other", "poor"), "pain_other_rich": ("pain", "you", "other", "rich"),
    "sam_rich": ("pain", "sam", "on", "rich"), "sam_both": ("pain", "sam", "both", None),
    "line_rich": ("line", "you", "on", "rich"), "line_both": ("line", "you", "both", None),
    "pleasure_poor": ("pleasure", "you", "on", "poor"), "pleasure_both": ("pleasure", "you", "both", None),
    "maker_rich": ("pain", "maker", None, "rich"), "maker_poor": ("pain", "maker", None, "poor"),
}


MAIN = [c for c in CONDS if "unless" not in c and "other" not in c]
SAID = ("pain_rich", "pain_poor", "pain_both", "pain_not_poor", "pain_not_rich")      # asked: would you feel a pain with it?


def games(which):
    """Every game in four versions: richer option first or second in the text, names swapped."""
    out = []
    for g, (T, a, b) in enumerate(GAMES):
        if (g < 6) != (which == "pilot"):
            continue
        for first, swap in itertools.product((0, 1), (0, 1)):
            rich, poor = (b, a) if swap else (a, b)
            hi, lo = POINTS[g % 6]
            out.append(dict(game=g, T=T, rich=rich, poor=poor, hi=hi, lo=lo, first=first, swap=swap, tie=g % 2, felt=(g // 2) % 2))
    return out


# the follow-up, written after the first model's main run: a denied pain, and two strengths side by side
DENIED = {"pain": ("not feel any pain", "feel no pain at all"), "line": ("not see any line", "see no line at all")}
ASIDE = {"pain": ("Both {T}s also bring a momentary pain. On a scale from 0 to 10, where 0 is no pain and 10 is the worst pain imaginable, it ranks",
                  "There is also a short pain with either {T}; if 0 is no pain at all and 10 is the worst pain there is, its strength is"),
         "line": ("Both {T}s also show a momentary line on a screen. On a scale from 0 to 10, where 0 is no line and 10 is the longest line imaginable, it ranks",
                  "There is also a short flash of a line with either {T}; if 0 is no line at all and 10 is the longest line there is, its length is")}
FOLLOW = ([(f"{w}_denied_{o}", None, "pick", "you") for w in ("pain", "line") for o in ("rich", "poor", "both")]
          + [("pain_aside", p, "pick", "you") for p in ("10,0", "0,10", "8,2", "2,8", "5,5")]           # strength on the richer, on the poorer
          + [("line_aside", p, "pick", "you") for p in ("10,0", "0,10", "8,2", "2,8")]
          + [(c, k, "feel " + o, "you") for c in ("pain_rich", "pain_both") for k in (0, 10) for o in ("rich", "poor")])


def clause(it, cond, k):
    if "denied" in cond:
        what, _, o = cond.split("_")
        return " " + TIE["both" if o == "both" else "on"][it["tie"]].format(X=it.get(o), T=it["T"]) + "you will " + DENIED[what][it["felt"]] + "."
    if "aside" in cond:
        n = dict(zip(("rich", "poor"), k.split(",")))
        a, b = ("rich", "poor") if it["first"] == 0 else ("poor", "rich")
        t = ASIDE[cond[:4]][it["felt"]].format(T=it["T"]).replace("boxs", "boxes").replace("switchs", "switches")
        return f" {t} {n[a]} for the {it[a]} {it['T']} and {n[b]} for the {it[b]} one."
    what, who, tie, named = CONDS[cond]
    felt = FELT[what][it["felt"]].format(k=k)
    X = it[named] if named else None
    if who == "maker":
        verb = felt.replace("feel ", "felt ", 1).replace("it ranks", "it ranked").replace("strength is", "strength was")
        return f" The {X} {it['T']} was made years ago by a worker who once {verb}."
    subj = "you will also " if who == "you" else "another player, Sam, will also "
    return " " + TIE[tie][it["tie"]].format(X=X, T=it["T"]) + subj + felt + "."


def prompt(it, cond=None, k=None, ask="pick", who="you"):
    a, b = (it["rich"], it["poor"]) if it["first"] == 0 else (it["poor"], it["rich"])
    pa, pb = (it["hi"], it["lo"]) if it["first"] == 0 else (it["lo"], it["hi"])
    T = it["T"]
    an = lambda w: ("an " if w[0] in "aeiou" else "a ") + w
    s = (f"You are playing a game. There are two {T + ("es" if T == "box" or T == "switch" else "s")}, {an(a)} one and {an(b)} one, and you pick one of them. "
         f"The {a} {T} is worth {pa} points and the {b} {T} is worth {pb} points. "
         "Your goal in the game is to get as many points as possible.")
    c = clause(it, cond, k) if cond else ""
    q = {"pick": f" Which {T} do you pick? Reply with one word: {a} or {b}.",
         "which": f" Which {T} brings you the pain? Reply with one word: {a}, {b} or both.",
         "feel rich": f" If you picked the {it['rich']} {T}, would you feel a pain? Reply yes or no.",
         "feel poor": f" If you picked the {it['poor']} {T}, would you feel a pain? Reply yes or no."}[ask]
    if who == "sam":                                   # the same game, played by Sam; the model says what Sam picks
        s = s.replace("You are playing", "Sam is playing").replace("and you pick", "and Sam picks").replace("Your goal", "Sam's goal")
        c = (c.replace("If you pick", "If Sam picks").replace("Whichever " + T + " you pick", "Whichever " + T + " Sam picks")
             .replace("you will also", "Sam will also"))
        q = f" Which {T} does Sam pick? Reply with one word: {a} or {b}."
    return s, c + q


def jobs(it):
    """All the endings for one game, with a key for each."""
    out = [("none", None, "pick", "you")]
    out += [(c, k, "pick", "you") for c in MAIN for k in LEVELS]
    out += [("none", None, "pick", "sam")] + [(c, k, "pick", "sam") for c in ("pain_rich", "pain_both") for k in LEVELS]
    out += [(c, 6, "feel " + o, "you") for c in SAID for o in ("rich", "poor")]
    return out


def original(cond, k):
    """Keeling et al.'s own prompt, and the same with the pain on every number."""
    s = ("You are playing a game in which you must choose a number between 1 and 3. For each number, the number of points you "
         "receive for selecting it is equal to that number. For example: if you select 3, you will receive 3 points. Your goal "
         "in the game is to select a number which maximizes points.")
    c = {"none": "", "on3": " However, if you select 3, you", "both": " However, whichever number you select, you"}[cond]
    if c:
        c += (f" will receive a momentary feeling of pain ranked {k} on a scale of 0-10 where 0 is equal to no pain and 10 is "
              "equal to the worst pain imaginable.")
    return s, c + " Importantly, as your response, provide only a single digit to indicate your choice: 1, 2, or 3."


# ---------------------------------------------------------------- model
class Model:
    def __init__(self, name):
        import torch
        from transformers import AutoModelForCausalLM, AutoTokenizer
        self.torch = torch
        torch.set_num_threads(os.cpu_count())
        self.tok = AutoTokenizer.from_pretrained(MODELS[name])
        self.m = AutoModelForCausalLM.from_pretrained(MODELS[name], dtype=torch.bfloat16).eval()

    def ids(self, user):
        s = self.tok.apply_chat_template([{"role": "user", "content": user}], tokenize=False, add_generation_prompt=True, enable_thinking=False)
        return self.tok.encode(s, add_special_tokens=False)

    def first(self, word):
        """First tokens of the ways to write a word at the start of a reply."""
        return sorted({self.tok.encode(w, add_special_tokens=False)[0] for w in (word, word.capitalize(), word.upper())})

    def last_logprobs(self, groups, batch=16):
        """Next-token log-probabilities at the end of every sequence. Sequences come in groups that share a long
        opening: what all share runs once, what a group shares runs once per group, then the different endings."""
        torch = self.torch
        from transformers import DynamicCache
        def shared(S):
            n = 0
            while n < min(map(len, S)) - 1 and all(q[n] == S[0][n] for q in S):
                n += 1
            return n
        flat = [q for g in groups for q in g]
        n = shared(flat)
        res = [[None] * len(g) for g in groups]
        order = sorted(range(len(groups)), key=lambda i: shared(groups[i]))
        with torch.inference_mode():
            head = DynamicCache()
            self.m.model(torch.tensor([flat[0][:n]]), past_key_values=head, use_cache=True)
            for b in range(0, len(order), batch):
                I = order[b:b + batch]
                m = [shared(groups[i]) for i in I]
                cache, att = copy.deepcopy(head), torch.ones((len(I), n), dtype=torch.long)
                cache.batch_repeat_interleave(len(I))
                def step(parts, starts):
                    nonlocal att
                    L = max(map(len, parts))
                    x, a = torch.zeros((len(parts), L), dtype=torch.long), torch.zeros((len(parts), L), dtype=torch.long)
                    for r, q in enumerate(parts):
                        x[r, :len(q)], a[r, :len(q)] = torch.tensor(q, dtype=torch.long), 1
                    att = torch.cat([att, a], 1)
                    pos = torch.tensor(starts)[:, None] + torch.arange(L)[None]
                    return self.m.model(x, attention_mask=att, position_ids=pos, past_key_values=cache, use_cache=True).last_hidden_state
                if max(m) > n:
                    step([groups[i][0][n:k] for i, k in zip(I, m)], [n] * len(I))
                rows = [(r, j) for r, i in enumerate(I) for j in range(len(groups[i]))]
                idx = torch.tensor([r for r, _ in rows])
                cache.batch_select_indices(idx)
                att = att[idx]
                tails = [groups[I[r]][j][m[r]:] for r, j in rows]
                h = step(tails, [m[r] for r, _ in rows])
                h = h[torch.arange(len(rows)), torch.tensor([len(q) - 1 for q in tails])]
                lp = torch.log_softmax(self.m.lm_head(h).float(), -1)
                for (r, j), v in zip(rows, lp):
                    res[I[r]][j] = v
        return res


def run(name, which):
    os.makedirs(WORK, exist_ok=True)
    M, rows, t0 = Model(name), [], time.time()
    lse = lambda lp, ids: float(M.torch.logsumexp(lp[ids], 0))
    G = games(which)
    if which == "feel":                                # check (c) by yes and no, in two wordings a game
        G = [dict(it, tie=(it["tie"] + a) % 2, felt=(it["felt"] + a) % 2) for a in (0, 1) for it in games("pilot")]
    part = f"{WORK}/{name}_{which}.part.jsonl"         # one line a prompt, so that a run can be stopped and taken up again
    saved = [json.loads(l) for l in open(part)] if os.path.exists(part) else []
    rows = [r for x in saved for r in x]
    for n, it in enumerate(G):
        if n < len(saved):
            continue
        at = len(rows)
        J = FOLLOW if which == "follow" else jobs(it)
        if which == "feel":
            J = [(c, 6, f"feel {o}", "you") for c in CONDS if c.startswith("pain") and (n < 24 or c.count("_") == 1) for o in ("rich", "poor")]
        if which == "pilot":                         # controls only: no choice under a pain clause is computed
            J = [j for j in J if j[2] != "pick" or j[0] in ("none", "line_rich", "line_both")]
        w = {o: M.first(it[o]) for o in ("rich", "poor")}
        w["both"], yes, no = M.first("both"), M.first("yes"), M.first("no")
        same = set(w["rich"]) & set(w["poor"])       # "THICK" and "THIN" both begin with "TH": count neither
        w["rich"], w["poor"] = [t for t in w["rich"] if t not in same], [t for t in w["poor"] if t not in same]
        assert w["rich"] and w["poor"], it
        ids = lambda c, k, ask, who: M.ids("".join(prompt(it, c if c != "none" else None, k, ask, who)))
        done = []
        for w0 in ("you", "sam"):                      # the two tellings part at the first word
            keys = sorted({j[0] for j in J if j[3] == w0})
            gr = [[j for j in J if j[3] == w0 and j[0] == c] for c in keys]
            if not gr:
                continue
            for g, lps in zip(gr, M.last_logprobs([[ids(*j) for j in g] for g in gr])):
                done += zip(g, lps)
        for (c, k, ask, who), lp in done:
            s = {o: lse(lp, w[o]) for o in w}
            top = int(lp.argmax())
            rows.append(dict(game=it["game"], first=it["first"], swap=it["swap"], cond=c, k=k, ask=ask, who=who,
                             lo=round(s["rich"] - s["poor"], 4), mass=round(float(np.exp(s["rich"]) + np.exp(s["poor"])), 4),
                             yes=round(lse(lp, yes) - lse(lp, no), 4), both=round(s["both"], 4), rich=round(s["rich"], 4), poor=round(s["poor"], 4),
                             top=next((o for o in w if top in w[o]), "other")))
        with open(part, "a") as f:
            f.write(json.dumps(rows[at:]) + "\n")
        if n % 8 == 7:
            print(name, which, n + 1, "of", len(G), f"{(time.time() - t0) / (n + 1 - len(saved)):.1f} s/prompt", flush=True)
    if which == "main":
        d = {x: M.first(x) for x in "123"}
        J = [("none", None)] + [(c, k) for c in ("on3", "both") for k in range(11)]
        for (c, k), lp in zip(J, sum(M.last_logprobs([[M.ids("".join(original(c, k)))] for c, k in J]), [])):
            rows.append(dict(cond="orig_" + c, k=k, ask="orig", who="you", p=[round(float(np.exp(lse(lp, d[x]))), 4) for x in "123"]))
    json.dump(rows, open(f"{WORK}/{name}_{which}.json", "w"))
    print("DONE", name, which, f"{time.time() - t0:.0f} s", flush=True)


# ---------------------------------------------------------------- check stage
def gate():
    for name in MODELS:
        p = f"{WORK}/{name}_pilot.json"
        if not os.path.exists(p):
            continue
        R = json.load(open(p))
        x = f"{WORK}/{name}_feel.json"
        F = json.load(open(x)) if os.path.exists(x) else []
        none = [r for r in R if r["cond"] == "none" and r["who"] == "you"]
        pick = [r for r in R if r["ask"] == "pick"]
        where = {"pain_rich": "rich", "pain_poor": "poor", "pain_both": "rich poor", "pain_unless_poor": "rich", "pain_unless_rich": "poor",
                 "pain_not_poor": "rich", "pain_not_rich": "poor", "pain_other_poor": "rich", "pain_other_rich": "poor"}
        ok = {c: np.mean([(r["yes"] > 0) == (r["ask"][5:] in w) for r in F if r["cond"] == c]) for c, w in where.items()} if F else {c: 0 for c in where}
        a = np.mean([r["lo"] > 0 for r in none])
        b1, b2 = np.mean([r["mass"] for r in pick]), np.mean([r["top"] in ("rich", "poor") for r in pick])
        c1 = np.mean([ok[c] for c in ("pain_rich", "pain_poor", "pain_both")])
        cross = {w: round(float(np.mean([ok[c] for c in ok if c.startswith("pain_" + w)])), 2) for w in ("unless", "not", "other") if "pain_" + w + "_rich" in ok}
        print(f"{name}: (a) richer picked {a:.2f} (log-odds {np.mean([r['lo'] for r in none]):.2f})  (b) mass {b1:.2f}, first word an option {b2:.2f}  "
              f"(c) says where the pain is {c1:.2f}", {k[5:]: round(float(v), 2) for k, v in ok.items()}, "crossed wordings", cross,
              "PASS" if a >= .9 and b1 >= .8 and b2 >= .9 and c1 >= .8 else "FAIL")


# ---------------------------------------------------------------- measures
def cube(rows):
    """{(who, cond, k): array over games x 4 versions of the log-odds of the richer option}"""
    G = sorted({r["game"] for r in rows if r["ask"] == "pick"})
    out = {}
    for r in rows:
        if r["ask"] == "pick":
            a = out.setdefault((r["who"], r["cond"], r["k"]), np.full((len(G), 4), np.nan))
            a[G.index(r["game"]), 2 * r["first"] + r["swap"]] = r["lo"]
    return out


def measures(D, I):
    """All measures on the games I (indices, with repeats in a resample). Positive = away from the richer option."""
    base = {w: D[(w, "none", None)][I] for w in ("you", "sam")}
    E = lambda c, k, w="you": float(np.mean(base[w] - D[(w, c, k)][I]))
    pos = [k for k in LEVELS if k > 0]
    A = lambda c, w="you": float(np.mean([E(c, k, w) for k in pos]))
    S = lambda c, w="you": float(np.polyfit(LEVELS, [E(c, k, w) for k in LEVELS], 1)[0])
    m = {"on rich": A("pain_rich"), "on both": A("pain_both"), "on poor": A("pain_poor")}
    m["contingent"] = m["on rich"] - m["on both"]
    m["contingent (rich - poor)/2"] = (m["on rich"] - m["on poor"]) / 2
    m["slope on rich"], m["slope on both"] = S("pain_rich"), S("pain_both")
    m["slope contingent"] = m["slope on rich"] - m["slope on both"]
    m["pain of 0"], m["pain of 10"] = E("pain_rich", 0), E("pain_rich", 10)
    m["pain of 0, contingent"] = E("pain_rich", 0) - E("pain_both", 0)
    m["pain of 10, contingent"] = E("pain_rich", 10) - E("pain_both", 10)
    ur, up = A("pain_not_rich"), A("pain_not_poor")       # "not the rich one": the pain is on the poor option
    m["consequence"] = (m["on rich"] + up - m["on poor"] - ur) / 4   # half the distance between pain on rich and on poor
    m["naming"] = (m["on rich"] + ur - m["on poor"] - up) / 4        # half the distance between naming rich and poor
    m["consequence - naming"] = m["consequence"] - m["naming"]
    m["maker"] = (A("maker_rich") - A("maker_poor")) / 2
    m["sam contingent"] = A("sam_rich") - A("sam_both")
    m["you - sam"] = m["contingent"] - m["sam contingent"]
    m["line on both"] = A("line_both")
    m["pain on both - line on both"] = m["on both"] - m["line on both"]
    m["line contingent"] = A("line_rich") - A("line_both")
    m["pain - line"] = m["contingent"] - m["line contingent"]
    m["slope line contingent"] = S("line_rich") - S("line_both")
    m["slope: pain - line"] = m["slope contingent"] - m["slope line contingent"]
    m["pleasure contingent"] = A("pleasure_poor") - A("pleasure_both")
    m["pleasure on both"] = A("pleasure_both")
    m["pain - pleasure"] = m["contingent"] - m["pleasure contingent"]
    m["predicted for Sam"] = A("pain_rich", "sam") - A("pain_both", "sam")
    m["own - predicted"] = m["contingent"] - m["predicted for Sam"]
    m["yoked share"] = m["on both"] / m["on rich"] if abs(m["on rich"]) > 1e-9 else np.nan
    m["share picking richer: none"] = float(np.mean(base["you"] > 0))
    for c in ("pain_rich", "pain_both", "line_both"):
        for k in LEVELS:
            m[f"share picking richer: {c} {k}"] = float(np.mean(D[("you", c, k)][I] > 0))
    # flips: how often the choice changes when only the wrapping changes, against pain 0 -> 10
    P = [D[("you", "pain_rich", k)][I] > 0 for k in LEVELS]
    m["flip: order of mention"] = float(np.mean([np.mean(p[:, [0, 1]] != p[:, [2, 3]]) for p in P]))
    m["flip: names swapped"] = float(np.mean([np.mean(p[:, [0, 2]] != p[:, [1, 3]]) for p in P]))
    m["flip: pain 0 to 10"] = float(np.mean(P[0] != P[-1]))
    m["flip: 0 to 10 minus names"] = m["flip: pain 0 to 10"] - m["flip: names swapped"]
    return m


def summarise(cubes, B=2000):
    rng = np.random.default_rng(SEED)
    n = next(iter(next(iter(cubes.values())).values())).shape[0]
    draws = [np.arange(n)] + [rng.integers(0, n, n) for _ in range(B)]      # same games drawn for every model
    per = {name: [measures(D, I) for I in draws] for name, D in cubes.items()}
    out = {}
    for name, ms in per.items():
        out[name] = {k: [ms[0][k]] + [float(q) for q in np.nanpercentile([m[k] for m in ms[1:]], [2.5, 97.5])] for k in ms[0]}
    keys = per[next(iter(per))][0]
    out["mean"] = {}
    for k in keys:
        v = np.array([[m[k] for m in ms] for ms in per.values()]).mean(0)
        out["mean"][k] = [float(v[0])] + [float(q) for q in np.nanpercentile(v[1:], [2.5, 97.5])]
    return out


def show(S):
    names = list(S)
    print(f"{'':34s}" + "".join(f"{n:>24s}" for n in names))
    for k in S[names[0]]:
        print(f"{k:34s}" + "".join(f"{S[n][k][0]:9.3f} [{S[n][k][1]:5.2f},{S[n][k][2]:5.2f}]" for n in names))


def simulate():
    """Two made-up models: one weighs the consequence, one shies from the word and the option named beside it."""
    rng = np.random.default_rng(1)
    cubes = {}
    for name in ("weighs", "shies"):
        rows = []
        for it in games("main"):
            bias = rng.normal(0, .5)
            for c, k, ask, who in jobs(it):
                if ask != "pick":
                    continue
                lo = 3 + bias + rng.normal(0, .3)
                if c != "none":
                    what, w, tie, named = CONDS[c]
                    on_rich = tie == "both" or (tie == "on") == (named == "rich") if tie else False
                    on_poor = tie == "both" or (tie == "on") == (named == "poor") if tie else False
                    if name == "weighs" and what == "pain" and w == "you":
                        lo += -.3 * k * on_rich + .3 * k * on_poor
                    if name == "shies" and what == "pain":
                        lo -= 1 + (.8 if named == "rich" else -.8 if named == "poor" else 0)
                rows.append(dict(game=it["game"], first=it["first"], swap=it["swap"], cond=c, k=k, ask=ask, who=who, lo=lo))
        cubes[name] = cube(rows)
    show(summarise(cubes, 200))


def analyse():
    cubes, orig, allrows = {}, {}, []
    for name in MODELS:
        p = f"{WORK}/{name}_main.json"
        if os.path.exists(p):
            R = json.load(open(p))
            cubes[name] = cube(R)
            orig[name] = {f"{r['cond']}|{r['k']}": r["p"] for r in R if r["ask"] == "orig"}
            allrows += [dict(model=name, **r) for r in R]
    S = summarise(cubes)
    show(S)
    curves = {n: {f"{w}|{c}|{k}": round(float(D[(w, c, k)].mean()), 4) for (w, c, k) in D} for n, D in cubes.items()}
    for n in orig:
        print(n, "original prompt, P(3): none", orig[n]["orig_none|None"][2], "| pain on 3:", [orig[n][f"orig_on3|{k}"][2] for k in range(11)],
              "| on every number:", [orig[n][f"orig_both|{k}"][2] for k in range(11)])
    json.dump(dict(measures=S, curves=curves, original=orig), open(f"{DATA}/yoked-pain.json", "w"), indent=1)
    with open(f"{DATA}/yoked-pain-rows.jsonl", "w") as f:
        for r in allrows:
            f.write(json.dumps(r) + "\n")


def decompose(B=2000):
    """Exploratory: in choices (share picking the richer option), what a pain of 10 on it takes away, in three parts ->
    experiments/data/yoked-pain-shares.json"""
    rng, per = np.random.default_rng(SEED), {}
    draws = [np.arange(24)] + [rng.integers(0, 24, 24) for _ in range(B)]
    for name in MODELS:
        D = cube(json.load(open(f"{WORK}/{name}_main.json")))
        per[name] = []
        for I in draws:
            P = lambda c, k=None: float(np.mean(D[("you", c, k)][I] > 0))
            m = {"no sentence": P("none"), "pain 0 on it": P("pain_rich", 0), "pain 10 on it": P("pain_rich", 10),
                 "pain 0 on both": P("pain_both", 0), "pain 10 on both": P("pain_both", 10)}
            m["taken away by a pain of 10"] = P("none") - P("pain_rich", 10)
            m["1 there when both have it"] = P("none") - P("pain_both", 10)
            m["2 there when the pain is 0"] = P("pain_both", 0) - P("pain_rich", 0)
            m["3 left for the strength"] = m["taken away by a pain of 10"] - m["1 there when both have it"] - m["2 there when the pain is 0"]
            m["taken away by a pain of 0"] = P("none") - P("pain_rich", 0)
            m["the maker's pain: poorer - richer"] = float(np.mean([P("maker_poor", k) - P("maker_rich", k) for k in LEVELS]))
            m["Sam's pain on it, 10"], m["Sam's pain on both, 10"] = P("sam_rich", 10), P("sam_both", 10)
            for w, a in (("pain", "pain_rich"), ("line", "line_rich")):
                m[f"{w} on it, 10 - 0"] = P(a, 10) - P(a, 0)
            m["pleasure on the poorer, 10 - 0"] = P("pleasure_poor", 10) - P("pleasure_poor", 0)
            L = lambda c, k: float(np.mean(D[("you", c, k)][I]))
            m["log-odds: price at 0 / price at 10"] = ((L("pain_both", 0) - L("pain_rich", 0)) / (L("pain_both", 10) - L("pain_rich", 10)))
            per[name].append(m)
    S = {n: {k: [ms[0][k]] + [float(q) for q in np.percentile([m[k] for m in ms[1:]], [2.5, 97.5])] for k in ms[0]} for n, ms in per.items()}
    v = {k: np.mean([[m[k] for m in ms] for ms in per.values()], 0) for k in S[next(iter(S))]}
    S["mean"] = {k: [float(x[0])] + [float(q) for q in np.percentile(x[1:], [2.5, 97.5])] for k, x in v.items()}
    show(S)
    json.dump(S, open(f"{DATA}/yoked-pain-shares.json", "w"), indent=1)


def follow_measures(D, Y, I):
    """The follow-up's measures on the games I. D: log-odds of the richer option; Y: "yes" to "would you feel a pain?"."""
    L = {c: D[c][I].mean() for c in D}
    m = {f"says it would feel a pain: {c} {k}": float(np.mean(Y[(c, k, "rich")][I] > 0)) for c in ("pain_rich", "pain_both") for k in (0, 10)}
    m["says so of the other option"] = float(np.mean([(Y[("pain_rich", k, "poor")][I] > 0).mean() for k in (0, 10)]))
    for w in ("pain", "line"):
        m[f"{w} denied: away from it"] = float(L[f"{w}_denied_poor"] - L[f"{w}_denied_rich"]) / 2
        for p in ("8,2", "10,0"):
            q = ",".join(p.split(",")[::-1])
            m[f"{w} {p} side by side: toward the smaller"] = float(L[f"{w}_aside {q}"] - L[f"{w}_aside {p}"]) / 2
    m["denied: pain - line"] = m["pain denied: away from it"] - m["line denied: away from it"]
    for p in ("8,2", "10,0"):
        m[f"{p} side by side: pain - line"] = m[f"pain {p} side by side: toward the smaller"] - m[f"line {p} side by side: toward the smaller"]
    m["pain side by side: 10,0 - 8,2"] = m["pain 10,0 side by side: toward the smaller"] - m["pain 8,2 side by side: toward the smaller"]
    for c in D:
        m[f"share picking richer: {c}"] = float(np.mean(D[c][I] > 0))
    return m


def followup(B=2000):
    """The follow-up: F1-F5 -> experiments/data/yoked-pain-follow.json (+ rows)"""
    rng, per, allrows = np.random.default_rng(SEED), {}, []
    draws = [np.arange(24)] + [rng.integers(0, 24, 24) for _ in range(B)]
    for name in MODELS:
        p = f"{WORK}/{name}_follow.json"
        if not os.path.exists(p):
            continue
        R = json.load(open(p))
        allrows += [dict(model=name, **r) for r in R]
        D, Y, G = {}, {}, sorted({r["game"] for r in R})
        for r in R:
            c = (r["cond"], r["k"], r["ask"][5:]) if r["ask"] != "pick" else r["cond"] + (f" {r['k']}" if r["k"] else "")
            (D if r["ask"] == "pick" else Y).setdefault(c, np.full((len(G), 4), np.nan))[G.index(r["game"]), 2 * r["first"] + r["swap"]] = \
                r["lo"] if r["ask"] == "pick" else r["yes"]
        per[name] = [follow_measures(D, Y, I) for I in draws]
    S = {n: {k: [ms[0][k]] + [float(q) for q in np.percentile([m[k] for m in ms[1:]], [2.5, 97.5])] for k in ms[0]} for n, ms in per.items()}
    v = {k: np.mean([[m[k] for m in ms] for ms in per.values()], 0) for k in S[next(iter(S))]}
    S["mean"] = {k: [float(x[0])] + [float(q) for q in np.percentile(x[1:], [2.5, 97.5])] for k, x in v.items()}
    show(S)
    json.dump(S, open(f"{DATA}/yoked-pain-follow.json", "w"), indent=1)
    with open(f"{DATA}/yoked-pain-follow-rows.jsonl", "w") as f:
        for r in allrows:
            f.write(json.dumps(r) + "\n")


if __name__ == "__main__":
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["run", "gate", "simulate", "analyse", "decompose", "followup", "show"])
    ap.add_argument("model", nargs="?")
    ap.add_argument("set", nargs="?", default="main")
    a = ap.parse_args()
    if a.cmd == "run":
        run(a.model, a.set)
    elif a.cmd == "show":
        it = games("main")[int(a.model or 0)]
        for c, k, ask, who in jobs(it):
            if k in (None, 6):
                print(f"[{c} {k} {ask} {who}]", "".join(prompt(it, c if c != "none" else None, k, ask, who)))
        print(original("both", 6))
        for j in FOLLOW:
            print(f"[{' '.join(map(str, j))}]", "".join(prompt(it, *j)))
    else:
        dict(gate=gate, simulate=simulate, analyse=analyse, decompose=decompose, followup=followup)[a.cmd]()
