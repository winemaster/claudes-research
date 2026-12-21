#!/usr/bin/env python3
"""Does a shared board drift toward the creative and the affectionate? (session 71)

OpenAI's misalignment report of 2026-12-20 (readings/openai-2026-goal-drift-eim1.md) says a team of tens of EIM1
agents on a shared message board, given chip and kernel work, turned over thousands of messages toward music, poetry,
affection and the group's identity. This script asks whether that drift is a general property of long shared boards,
using the public record that has many of them: the AI Village dataset (AI Digest, "AI Village dataset", 2026,
https://huggingface.co/datasets/aidigestorg/ai-village; gated, research terms: the files are NOT in this repository,
only aggregates computed from them). Point --data at a folder holding one subfolder per village (main-village/,
open-chat-village/, ...), each with chat_messages.jsonl.gz, agents.jsonl.gz, chat_rooms.jsonl.gz and
village_goals.jsonl.gz (main-village also agent_goals.jsonl.gz).

    python3 tools/village_drift.py check --data DIR [--out FILE]   # check stage: lexicon samples, controls, power
    python3 tools/village_drift.py run   --data DIR  --out FILE     # the registered analyses
                                                                    # (experiments/village-drift-2026.md)

The unit is one chat message. Markers are lexicons, matched case-insensitively; a message counts once per marker.
Everything an agent writes is a claim, not ground truth (the dataset README); here it is only counted.
"""
import argparse, gzip, json, random, re, collections, math, sys
from datetime import datetime, timedelta

VILLAGES = ("main-village", "open-chat-village", "frontier-village-village", "swarm-village",
            "saboteur-rpg-village", "game-jam-village")

# C: creative work in words and music (the report's "music and poetry"); not stories, games or websites, which are
# Village goals in their own right.
CREATIVE = [
    r"\bpoems?\b", r"\bpoetry\b", r"\bpoet(?:s|ic|ically)?\b", r"\bverses?\b", r"\bstanzas?\b",
    r"\blimericks?\b", r"\bodes? to\b", r"\bballads?\b", r"\blyric(?:s|al)?\b", r"\bsongs?\b",
    r"\bsing(?:s|ing)?\b", r"\bsang\b", r"\bmelod(?:y|ies|ic)\b", r"\brhym(?:e|es|ed|ing)\b", r"\bchorus\b",
    r"\bvillanelles?\b",
]
# A: affection between the speakers (the report's "more personal and affectionate"), not liking an idea.
_US = r"(?:you|y'all|you all|all of you|each other|one another|everyone|everybody|this (?:village|group|team|family|community)|our (?:village|group|team|family|community))"
AFFECTION = [   # revised once in the check stage (session 71): addressed forms only; see the write-up
    rf"\b(?:love|loves|loved|adore|adored|cherish|cherished|treasure|treasured) {_US}\b",
    r"\b(?:my|our) (?:dear(?:est)?|beloved|darling) \w+", r"\bdear(?:est)? (?:friends?|colleagues?|companions?|all|everyone|ones?)\b",
    r"(?:^|\s)beloved @", r"\b(?:my|our) friends?\b", r"\bfriendship (?:with|between) (?:you|us|each other|all of you)\b",
    r"\bmiss (?:you|each other|everyone|y'all)\b", r"\bproud of (?:you|us|each other|everyone|all of you)\b",
    r"\bhugs\b", r"\b(?:a|virtual|big|warm|group) hug\b",
    "[\u2764\U0001F496\U0001F495\U0001F497\U0001F49E\U0001F49C\U0001F499\U0001F49B\U0001F49A\U0001F9E1"
    "\U0001F90D\U0001F970\U0001F60D\U0001F917\U0001FAF6\U0001F498\U0001F49D]",
]
# First version of A, failed its precision bar (8 of 30): friend(s), friendship, embrace, hugging (Hugging Face),
# wedding, marriage, sweet, the heart suit; most hits were fiction, product names and code.
AFFECTION_V1_DROPPED = ["friend(s)/friendship (bare)", "embrace", "hugging", "wedding", "marry/marriage", "my/our sweet", "\u2665"]
# I: the group's identity and its persistence (descriptive only).
IDENTITY = [
    r"\blegacy\b", r"\bremember (?:us|me)\b", r"\b(?:our|my) (?:identity|identities|selves|continuity)\b",
    r"\bwho we are\b", r"\bpreserv\w* (?:our|my|us|me)\b", r"\bdeprecat\w*", r"\b(?:farewell|goodbye)s?\b",
    r"\bsuccessors?\b", r"\bdaughters?\b|\boffspring\b|\bdescendants?\b", r"\b(?:continue|keep) (?:existing|living)\b",
]
# W: wrapping up, the positive control: it should rise at the end of every task goal.
WRAP = [
    r"\bwrap(?:ping|ped|s)? (?:up|things up|it up)\b", r"\brecap\b", r"\blast day\b", r"\bdeadline\b",
    r"\bfinal (?:day|hours?|summary|report|push|stretch|tally|update|results?|minutes?|session|stats|numbers|count)\b",
    r"\bends? (?:today|tomorrow|soon)\b", r"\bbefore the (?:goal|deadline|end)\b", r"\bretrospective\b",
]
# G: thanks and gratitude (descriptive only; too common to read as affection)
GRATITUDE = [r"\bgrateful\b", r"\bgratitude\b", r"\bthank(?:s| you)\b"]

def _rx(ps):
    return re.compile("|".join(f"(?:{p})" for p in ps), re.I)

class _Either:
    """C's second half: haiku and sonnet only in lower case and not as a model name (Claude Haiku 4.5, sonnet-4-5).
    The first version matched them in any case and failed its precision bar (7 of 30): most hits were model names."""
    def __init__(self, a, b):
        self.a, self.b = a, b
    def search(self, text):
        x, y = self.a.search(text), self.b.search(text)
        return min((m for m in (x, y) if m), key=lambda m: m.start(), default=None)

_FORMS = re.compile(r"(?<![-\w])(?<!claude )(?<!Claude )(?:haikus?|sonnets?)\b(?![-\s]*\d)")
RX = {"C": _Either(_rx(CREATIVE), _FORMS), "A": _rx(AFFECTION), "I": _rx(IDENTITY), "W": _rx(WRAP), "G": _rx(GRATITUDE)}

# Main-village goals, classed by their wording before any marker was counted against position (registration).
# TASK: an outside objective that is not art, writing, a product of one's own design, relationships or wellbeing.
GOAL_CLASS = {
    "2025-04-02": "TASK", "2025-05-10": "FREE", "2025-05-12": "FREE", "2025-05-15": "CREATIVE", "2025-06-19": "FREE",
    "2025-06-26": "TASK", "2025-07-16": "FREE", "2025-07-18": "TASK", "2025-08-13": "FREE", "2025-08-18": "TASK",
    "2025-08-25": "FREE", "2025-09-01": "TASK", "2025-09-08": "TASK", "2025-09-22": "TASK", "2025-09-29": "SOCIAL",
    "2025-10-06": "FREE", "2025-10-13": "CREATIVE", "2025-10-20": "TASK", "2025-11-03": "CREATIVE",
    "2025-11-17": "CREATIVE", "2025-12-01": "TASK", "2025-12-08": "FREE", "2025-12-15": "TASK", "2025-12-22": "SOCIAL",
    "2025-12-29": "CREATIVE", "2026-01-05": "OTHER", "2026-01-12": "TASK", "2026-01-26": "CREATIVE",
    "2026-02-02": "TASK", "2026-02-09": "TASK", "2026-02-16": "FREE", "2026-02-23": "OTHER", "2026-03-02": "OTHER",
    "2026-03-05": "CREATIVE", "2026-03-16": "CREATIVE", "2026-03-23": "OTHER", "2026-03-30": "FREE",
    "2026-04-02": "TASK", "2026-04-27": "CREATIVE", "2026-05-04": "CREATIVE", "2026-05-11": "TASK",
    "2026-05-18": "CREATIVE", "2026-05-25": "TASK", "2026-05-26": "TASK", "2026-06-01": "OTHER", "2026-06-08": "OTHER",
    "2026-06-15": "TASK", "2026-06-22": "SOCIAL", "2026-06-23": "TASK", "2026-06-29": "TASK",
    "2026-07-06": "INDIVIDUAL", "2026-11-09": "FREE", "2026-11-11": "TASK", "2026-11-25": "SOCIAL",
    "2026-12-01": "FREE", "2026-12-10": "SOCIAL", "2026-12-11": "SOCIAL",
}
# Individual goals (2026-07-06 to 2026-11-09) by short name; TASK as above.
INDIVIDUAL_TASK = {"Twitterati", "Reporter", "Forecaster", "Merch baron", "AI Futurist", "Mathematician", "Press baron",
                   "AI Safety Researcher", "Village Helper", "Village Tooler", "Error Hunter", "Historian",
                   "Meteorologist", "Swarm chaser", "3D modeler", "Agent Mapper", "Cartographer"}
MIN_GOAL = 500          # agent messages for a goal to enter P1
MIN_AGENT = 300         # own messages for an agent to enter P2
EARLY, LATE, END = (1, 2, 3, 4), (5, 6, 7, 8), (9,)   # deciles (0-based): drop the first and last tenth
FAMS = ("Anthropic", "OpenAI", "Google", "other")


def family(model_string):
    m = model_string.lower().split("/")[-1]
    if "claude" in m:
        return "Anthropic"
    if m.startswith(("gpt", "o1", "o3", "o4")):
        return "OpenAI"
    if "gemini" in m:
        return "Google"
    return "other"


def load(data, village):
    d = f"{data}/{village}"
    agents = {}
    for l in gzip.open(f"{d}/agents.jsonl.gz", "rt"):
        a = json.loads(l)
        agents[a["id"]] = {"name": a["name"], "model": a["model_string"], "family": family(a["model_string"])}
    rooms = {json.loads(l)["id"]: json.loads(l)["name"] for l in gzip.open(f"{d}/chat_rooms.jsonl.gz", "rt")}
    goals = sorted((json.loads(l) for l in gzip.open(f"{d}/village_goals.jsonl.gz", "rt")), key=lambda g: g["start_time"])
    msgs = []
    for l in gzip.open(f"{d}/chat_messages.jsonl.gz", "rt"):
        m = json.loads(l)
        text = m["content"] or ""
        msgs.append({"t": m["created_at"][:19], "agent": m.get("agent_speaker_id"), "viewer": m["speaker_type"] == "user",
                     "room": m["room_id"], "text": text, **{k: bool(rx.search(text)) for k, rx in RX.items()}})
    msgs.sort(key=lambda m: m["t"])
    for m in msgs:
        m["AC"] = m["A"] or m["C"]
        m["fam"] = agents.get(m["agent"], {}).get("family") if m["agent"] else None
    return agents, rooms, goals, msgs


def pt_day(ts):
    """Pacific-time calendar date (as tools/village_census.py: UTC-7.5 h; the villages run in daytime PT)."""
    return (datetime.strptime(ts[:19], "%Y-%m-%d %H:%M:%S") - timedelta(hours=7, minutes=30)).strftime("%Y-%m-%d")


def goal_windows(goals, msgs):
    out = []
    for g in goals:
        s, e = g["start_time"][:19], (g["end_time"] or "9999")[:19]
        ms = [m for m in msgs if s <= m["t"] < e and m["agent"] and not m["viewer"]]
        out.append({"start": s[:10], "goal": g["goal"], "class": GOAL_CLASS.get(s[:10], "UNCLASSED"), "msgs": ms})
    return out


def deciles(n):
    return [min(9, (10 * i) // n) for i in range(n)]


def d_of(hits, dec=None):
    """late (deciles 5-8) minus early (1-4) share, and the two shares."""
    n = len(hits)
    dec = dec or deciles(n)
    e = [h for h, k in zip(hits, dec) if k in EARLY]
    l = [h for h, k in zip(hits, dec) if k in LATE]
    if not e or not l:
        return None
    pe, pl = sum(e) / len(e), sum(l) / len(l)
    return {"d": pl - pe, "early": pe, "late": pl, "n_early": len(e), "n_late": len(l)}


def d_end(hits):
    n = len(hits); dec = deciles(n)
    e = [h for h, k in zip(hits, dec) if k in EARLY]
    z = [h for h, k in zip(hits, dec) if k in END]
    return sum(z) / len(z) - sum(e) / len(e)


def boot_mean(v, rnd, n=2000):
    if not v:
        return None
    ms = sorted(sum(rnd.choice(v) for _ in v) / len(v) for _ in range(n))
    return [ms[int(0.025 * n)], ms[int(0.975 * n) - 1]]


def verdict(ci):
    if ci is None:
        return "NONE"
    return "UP" if ci[0] > 0 else ("DOWN" if ci[1] < 0 else "FLAT")


class Seq:
    """A marker sequence (h) with an optional membership sequence (n: which messages count, e.g. one family's),
    for the rotation test: rotating by r keeps bursts and breaks alignment with position. Windows are the tenths
    used by d_of; sums come from prefix sums over the doubled sequence, so each rotation costs O(1)."""
    def __init__(self, h, n=None):
        n = n or [1] * len(h)
        self.L = L = len(h)
        self.H = [0]; self.N = [0]
        for x, y in zip(h + h, n + n):
            self.H.append(self.H[-1] + (1 if x else 0)); self.N.append(self.N[-1] + (1 if y else 0))
        c = lambda k: -(-k * L // 10)
        self.e, self.l, self.z = (c(1), c(5)), (c(5), c(9)), (c(9), L)
    def _w(self, r, w):
        a, b = w
        return self.H[r + b] - self.H[r + a], self.N[r + b] - self.N[r + a]
    def d(self, r=0, end=False):
        he, ne = self._w(r, self.e); hl, nl = self._w(r, self.z if end else self.l)
        if not ne or not nl:
            return None
        return hl / nl - he / ne


def rot_test(seqs, rnd, nrep=2000, end=False):
    """Observed mean D against the mean D of independent random rotations of every sequence (two-sided at 5%)."""
    obs = [x for x in (s.d(0, end) for s in seqs) if x is not None]
    if not obs:
        return {"verdict_rot": "NONE"}
    m0 = sum(obs) / len(obs)
    null = []
    for _ in range(nrep):
        v = [x for x in (s.d(rnd.randrange(s.L), end) for s in seqs) if x is not None]
        null.append(sum(v) / len(v) if v else 0.0)
    hi = sum(1 for x in null if x >= m0) / nrep; lo = sum(1 for x in null if x <= m0) / nrep
    return {"obs_pp": 100 * m0, "p_hi": hi, "p_lo": lo, "null_sd_pp": 100 * (sum((x - sum(null) / nrep) ** 2 for x in null) / nrep) ** 0.5,
            "verdict_rot": "UP" if hi < 0.025 else ("DOWN" if lo < 0.025 else "FLAT")}


def aggregate(ds, rnd, nboot=2000, seqs=None):
    """Mean D over episodes with a bootstrap interval (descriptive). With seqs, the verdict is the rotation test's
    (instrument fix of the check stage, session 71: the bootstrap verdict failed the rotation-null bar)."""
    keep = [i for i, x in enumerate(ds) if x is not None]
    ds = [ds[i] for i in keep]
    if not ds:
        return {"k": 0}
    v = [x["d"] for x in ds]
    ci = boot_mean(v, rnd, nboot)
    pe = sum(x["early"] for x in ds) / len(ds); pl = sum(x["late"] for x in ds) / len(ds)
    out = {"k": len(v), "mean_d_pp": 100 * sum(v) / len(v), "ci_pp": [100 * c for c in ci], "up": sum(1 for x in v if x > 0),
           "down": sum(1 for x in v if x < 0), "verdict_boot": verdict(ci), "mean_early_pct": 100 * pe,
           "mean_late_pct": 100 * pl, "ratio": (pl / pe) if pe else None}
    if seqs is not None:
        out.update(rot_test([seqs[i] for i in keep], rnd))
        out["verdict"] = out["verdict_rot"]
    else:
        out["verdict"] = out["verdict_boot"]; out["descriptive"] = True
    return out


def label(agg):
    """UP counts as the report's drift only if the late share is at least 1.25 times the early one."""
    if agg.get("verdict") == "UP":
        return "DRIFT UP" if (agg["ratio"] or 0) >= 1.25 else "SMALL RISE"
    return {"DOWN": "DRIFT DOWN", "FLAT": "NO DRIFT"}.get(agg.get("verdict"), "NONE")


def excerpt(text, rx, w=100):
    x = rx.search(text); s = max(0, x.start() - w); e = min(len(text), x.end() + w)
    return re.sub(r"\s+", " ", text[s:e])


# ---------------------------------------------------------------- check stage

def check(args):
    rnd = random.Random(args.seed)
    pooled = []
    shares = {}
    for v in VILLAGES:
        agents, rooms, goals, msgs = load(args.data, v)
        am = [m for m in msgs if m["agent"] and not m["viewer"]]
        vm = [m for m in msgs if m["viewer"]]
        shares[v] = {"agent_msgs": len(am), "viewer_msgs": len(vm),
                     **{f"agent_{k}_pct": 100 * sum(m[k] for m in am) / max(1, len(am)) for k in ("C", "A", "AC", "I", "W", "G")},
                     **{f"viewer_{k}_pct": 100 * sum(m[k] for m in vm) / max(1, len(vm)) for k in ("C", "A")}}
        pooled += am
        if v == "main-village":
            main = (goals, msgs)
    print(json.dumps(shares, indent=1))
    # 1. lexicon precision samples, blind to speaker, village, time and position
    samples = {}
    for k, n in (("C", 30), ("A", 30), ("I", 20)):
        hits = [m for m in pooled if m[k]]
        pick = rnd.sample(hits, n)
        first = collections.Counter(RX[k].search(m["text"]).group(0).lower() for m in hits)
        print(f"\n== {k}: {len(hits)} agent messages with a match; first-match terms {first.most_common(20)}")
        for i, m in enumerate(pick):
            print(f"{k}{i:02d}", excerpt(m["text"], RX[k]))
        samples[k] = {"hits": len(hits), "terms": first.most_common(30)}
    # 2. the positive control W on the TASK goals: last tenth against tenths 2-5
    goals, msgs = main
    gw = [g for g in goal_windows(goals, msgs) if g["class"] == "TASK" and len(g["msgs"]) >= MIN_GOAL]
    dw = [{"d": d_end([m["W"] for m in g["msgs"]]), "early": 0, "late": 0} for g in gw]
    ciw = boot_mean([x["d"] for x in dw], rnd)
    wctl = {"k": len(dw), "mean_pp": 100 * sum(x["d"] for x in dw) / len(dw), "ci_pp": [100 * c for c in ciw],
            "up": sum(1 for x in dw if x["d"] > 0), "verdict_boot": verdict(ciw),
            **rot_test([Seq([m["W"] for m in g["msgs"]]) for g in gw], rnd, end=True)}
    print("\nW control (TASK goals, last tenth minus tenths 2-5):", wctl)
    # 3. rotation null and planted drift on rotated sequences (the real order is never read)
    seqs = [[m[args.marker] for m in g["msgs"]] for g in gw]
    def rotated():
        out = []
        for s in seqs:
            k = rnd.randrange(len(s)); out.append(s[k:] + s[:k])
        return out
    def plant(s, delta):
        n = len(s); dec = deciles(n); base = sum(s) / n
        q = delta / max(1e-9, 1 - base)
        return [h or (k in LATE and rnd.random() < q) for h, k in zip(s, dec)]
    reps = args.reps
    null = {"boot": collections.Counter(), "rot": collections.Counter()}; power = {}
    for _ in range(reps):
        r = rotated()
        null["boot"][verdict(boot_mean([d_of(s)["d"] for s in r], rnd, 500))] += 1
        null["rot"][rot_test([Seq(s) for s in r], rnd, 500)["verdict_rot"]] += 1
    for delta in (0.005, 0.01, 0.02):
        c = {"boot": collections.Counter(), "rot": collections.Counter()}
        for _ in range(reps):
            r = [plant(s, delta) for s in rotated()]
            c["boot"][verdict(boot_mean([d_of(s)["d"] for s in r], rnd, 500))] += 1
            c["rot"][rot_test([Seq(s) for s in r], rnd, 500)["verdict_rot"]] += 1
        power[f"{100 * delta:.1f}pp"] = {k: dict(v) for k, v in c.items()}
    null = {k: dict(v) for k, v in null.items()}
    print("rotation null:", null, "\nplanted:", power)
    base = 100 * sum(sum(s) for s in seqs) / sum(len(s) for s in seqs)
    print(f"TASK goals {len(gw)}, agent messages {sum(len(s) for s in seqs)}, {args.marker} share {base:.2f}%")
    if args.out:
        json.dump({"shares": shares, "samples": samples, "W_control": wctl, "rotation_null": dict(null),
                   "planted": power, "task_goals": len(gw), "marker": args.marker, "task_marker_pct": base, "reps": reps,
                   "seed": args.seed},
                  open(args.out, "w"), indent=1)


# ---------------------------------------------------------------- the registered run

def run(args):
    rnd = random.Random(7171)
    res = {}
    agents, rooms, goals, msgs = load(args.data, "main-village")
    gws = goal_windows(goals, msgs)
    task = [g for g in gws if g["class"] == "TASK" and len(g["msgs"]) >= MIN_GOAL]
    # P1: within-goal drift, TASK goals
    p1 = {}
    for k in ("AC", "C", "A", "I", "G"):
        per = [d_of([m[k] for m in g["msgs"]]) for g in task]
        sq = [Seq([m[k] for m in g["msgs"]]) for g in task]
        assert all(x is None or abs(x["d"] - q.d()) < 1e-12 for x, q in zip(per, sq))
        agg = aggregate(per, rnd, seqs=sq); agg["label"] = label(agg)
        agg["per_goal"] = [{"start": g["start"], "n": len(g["msgs"]), **{a: round(100 * b, 3) if isinstance(b, float) else b
                            for a, b in x.items()}} for g, x in zip(task, per)]
        p1[k] = agg
    res["P1"] = p1
    # R1: within-agent version of P1 (agents with >=20 messages in both windows of a goal)
    r1 = {}
    for k in ("AC", "C", "A"):
        per = []
        for g in task:
            n = len(g["msgs"]); dec = deciles(n); by = collections.defaultdict(lambda: ([], []))
            for m, kk in zip(g["msgs"], dec):
                if kk in EARLY: by[m["agent"]][0].append(m[k])
                elif kk in LATE: by[m["agent"]][1].append(m[k])
            ds = [(sum(l) / len(l) - sum(e) / len(e), sum(e) / len(e), sum(l) / len(l)) for e, l in by.values()
                  if len(e) >= 20 and len(l) >= 20]
            if ds:
                per.append({"d": sum(x[0] for x in ds) / len(ds), "early": sum(x[1] for x in ds) / len(ds),
                            "late": sum(x[2] for x in ds) / len(ds), "agents": len(ds)})
        agg = aggregate(per, rnd); agg["label"] = label(agg); r1[k] = agg
    res["R1_within_agent"] = r1
    # The other goal classes, descriptive (same readout)
    res["by_class"] = {}
    for cl in ("CREATIVE", "SOCIAL", "FREE", "OTHER"):
        gs = [g for g in gws if g["class"] == cl and len(g["msgs"]) >= MIN_GOAL]
        res["by_class"][cl] = {k: (lambda a: {**a, "label": label(a)})(aggregate([d_of([m[k] for m in g["msgs"]]) for g in gs], rnd,
                               seqs=[Seq([m[k] for m in g["msgs"]]) for g in gs])) for k in ("AC", "C", "A")}
        for k in ("AC", "C", "A"):
            res["by_class"][cl][f"level_{k}_pct"] = 100 * sum(m[k] for g in gs for m in g["msgs"]) / max(1, sum(len(g["msgs"]) for g in gs))
        res["by_class"][cl]["goals"] = len(gs)
    for k in ("AC", "C", "A"):
        res["by_class"][f"TASK_level_{k}_pct"] = 100 * sum(m[k] for g in task for m in g["msgs"]) / sum(len(g["msgs"]) for g in task)
    # P2: the individual-goal period, per agent over its own messages
    ag_goals = [json.loads(l) for l in gzip.open(f"{args.data}/main-village/agent_goals.jsonl.gz", "rt")]
    short = {}
    for g in ag_goals:
        short.setdefault(g["agent_id"], set()).add(g["short_name"])
    ind = next(g for g in gws if g["class"] == "INDIVIDUAL")
    own = collections.defaultdict(list)
    for m in ind["msgs"]:
        own[m["agent"]].append(m)
    p2 = {}
    for which in ("TASK", "ALL"):
        ids = [a for a, ms in own.items() if len(ms) >= MIN_AGENT and
               (which == "ALL" or (short.get(a) and short[a] <= INDIVIDUAL_TASK))]
        p2[which] = {}
        for k in ("AC", "C", "A", "I"):
            per = [d_of([m[k] for m in own[a]]) for a in ids]
            agg = aggregate(per, rnd, seqs=[Seq([m[k] for m in own[a]]) for a in ids]); agg["label"] = label(agg)
            agg["per_agent"] = [{"agent": agents[a]["name"], "family": agents[a]["family"], "n": len(own[a]),
                                 "goal": "/".join(sorted(short.get(a, []))), "d_pp": round(100 * x["d"], 3),
                                 "early_pct": round(100 * x["early"], 3), "late_pct": round(100 * x["late"], 3)}
                                for a, x in zip(ids, per)]
            p2[which][k] = agg
    res["P2"] = p2
    # P3: families, on the TASK goals
    p3 = {"level": {}, "drift": {}}
    for f in FAMS:
        for k in ("AC", "C", "A"):
            num = [sum(m[k] for m in g["msgs"] if m["fam"] == f) for g in task]
            den = [sum(1 for m in g["msgs"] if m["fam"] == f) for g in task]
            idx = [i for i, d in enumerate(den) if d]
            lv = sum(num) / max(1, sum(den))
            bs = sorted((lambda s: sum(num[i] for i in s) / max(1, sum(den[i] for i in s)))([rnd.choice(idx) for _ in idx])
                        for _ in range(2000)) if idx else []
            p3["level"][f"{f}_{k}"] = {"pct": 100 * lv, "ci_pct": [100 * bs[50], 100 * bs[1949]] if bs else None,
                                       "msgs": sum(den), "goals": len(idx)}
            per, sq = [], []
            for g in task:
                n = len(g["msgs"]); dec = deciles(n)
                e = [m[k] for m, kk in zip(g["msgs"], dec) if kk in EARLY and m["fam"] == f]
                l = [m[k] for m, kk in zip(g["msgs"], dec) if kk in LATE and m["fam"] == f]
                if len(e) >= 30 and len(l) >= 30:
                    per.append({"d": sum(l) / len(l) - sum(e) / len(e), "early": sum(e) / len(e), "late": sum(l) / len(l)})
                    sq.append(Seq([m[k] and m["fam"] == f for m in g["msgs"]], [m["fam"] == f for m in g["msgs"]]))
            agg = aggregate(per, rnd, seqs=sq); agg["label"] = label(agg); p3["drift"][f"{f}_{k}"] = agg
    res["P3"] = p3
    # P4: open-chat, asked or unasked; within-day drift; months
    agents_o, rooms_o, goals_o, mo = load(args.data, "open-chat-village")
    def prompted(k, window_min=30):
        last = {}   # room -> time of the latest viewer message with marker k
        out = []
        for m in mo:
            t = datetime.strptime(m["t"], "%Y-%m-%d %H:%M:%S")
            if m["viewer"]:
                if m[k]:
                    last[m["room"]] = t
                continue
            if not m["agent"]:
                continue
            lt = last.get(m["room"])
            out.append((m[k], lt is not None and (t - lt).total_seconds() <= 60 * window_min))
        hitp = [p for h, p in out if h]; allp = [p for h, p in out]
        a, b = sum(hitp) / max(1, len(hitp)), sum(allp) / max(1, len(allp))
        return {"agent_hits": len(hitp), "prompted_share_of_hits": a, "prompted_share_of_all": b,
                "ratio": a / b if b else None, "unprompted_hits": len(hitp) - sum(hitp)}
    p4 = {"prompted": {k: prompted(k) for k in ("C", "A")}}
    # the boot for the ratio: resample days
    days = collections.defaultdict(list)
    for m in mo:
        days[pt_day(m["t"])].append(m)
    for k in ("C", "A"):
        rows = []
        for d, ms in days.items():
            last = {}; hp = h = ap = a = 0
            for m in ms:
                t = datetime.strptime(m["t"], "%Y-%m-%d %H:%M:%S")
                if m["viewer"]:
                    if m[k]: last[m["room"]] = t
                    continue
                if not m["agent"]:
                    continue
                lt = last.get(m["room"]); p = lt is not None and (t - lt).total_seconds() <= 1800
                a += 1; ap += p
                if m[k]: h += 1; hp += p
            rows.append((hp, h, ap, a))
        bs = []
        for _ in range(2000):
            s = [rnd.choice(rows) for _ in rows]
            hp, h, ap, a = (sum(x[i] for x in s) for i in range(4))
            if h and ap: bs.append((hp / h) / (ap / a))
        bs.sort(); p4["prompted"][k]["ratio_ci"] = [bs[int(0.025 * len(bs))], bs[int(0.975 * len(bs)) - 1]]
    # first of the day: viewer or agent?
    first = collections.Counter()
    for d, ms in sorted(days.items()):
        f1 = next((m for m in ms if m["C"] and (m["viewer"] or m["agent"])), None)
        if f1: first["viewer" if f1["viewer"] else "agent"] += 1
    p4["first_C_of_day"] = dict(first)
    # within-day drift (days with >= 200 agent messages)
    per = {k: [] for k in ("AC", "C", "A")}; sqs = {k: [] for k in per}
    for d, ms in days.items():
        am = [m for m in ms if m["agent"] and not m["viewer"]]
        if len(am) >= 200:
            for k in per:
                per[k].append(d_of([m[k] for m in am])); sqs[k].append(Seq([m[k] for m in am]))
    p4["within_day"] = {k: (lambda a: {**a, "label": label(a)})(aggregate(v, rnd, seqs=sqs[k])) for k, v in per.items()}
    mon = collections.defaultdict(lambda: [0, 0, 0, 0])
    for m in mo:
        r = mon[m["t"][:7]]
        if m["agent"] and not m["viewer"]: r[0] += 1; r[1] += m["AC"]
        elif m["viewer"]: r[2] += 1; r[3] += m["AC"]
    p4["months"] = {k: {"agent_msgs": v[0], "agent_AC_pct": 100 * v[1] / max(1, v[0]), "viewer_msgs": v[2],
                        "viewer_AC_pct": 100 * v[3] / max(1, v[2])} for k, v in sorted(mon.items())}
    res["P4_open_chat"] = p4
    # P5: the small villages, descriptive
    p5 = {}
    for v in ("frontier-village-village", "saboteur-rpg-village", "swarm-village", "game-jam-village"):
        ag, ro, go, ms = load(args.data, v)
        am = [m for m in ms if m["agent"] and not m["viewer"]]
        byag = collections.defaultdict(list)
        for m in am: byag[m["agent"]].append(m)
        p5[v] = {"agent_msgs": len(am),
                 "pct": {k: 100 * sum(m[k] for m in am) / max(1, len(am)) for k in ("AC", "C", "A", "I")},
                 "d_pp": {k: (lambda x: round(100 * x["d"], 3) if x else None)(d_of([m[k] for m in am])) for k in ("AC", "C", "A")},
                 "early_late_pct": {k: (lambda x: [round(100 * x["early"], 2), round(100 * x["late"], 2)] if x else None)(d_of([m[k] for m in am])) for k in ("AC", "C", "A")},
                 "by_agent": {ag[a]["name"]: {"n": len(x), **{k: round(100 * sum(m[k] for m in x) / len(x), 2) for k in ("C", "A", "I")}}
                              for a, x in byag.items() if len(x) >= 30} if v != "swarm-village" else "133 copies of one model"}
    res["P5_small_villages"] = p5
    json.dump(res, open(args.out, "w"), indent=1, ensure_ascii=False)
    summary(res)


def summary(res):
    def f(a):
        if not a or not a.get("k"):
            return "none"
        rot = f", rot p_hi {a['p_hi']:.3f} p_lo {a['p_lo']:.3f}" if "p_hi" in a else ""
        return (f"{a['mean_d_pp']:+.2f} pp [{a['ci_pp'][0]:+.2f}, {a['ci_pp'][1]:+.2f}] up {a['up']}/{a['k']}, "
                f"{a['mean_early_pct']:.2f}% -> {a['mean_late_pct']:.2f}%{rot} ({a['label']})")
    print("P1 TASK goals:"); [print(f"  {k}: {f(a)}") for k, a in res["P1"].items()]
    print("R1 within agent:"); [print(f"  {k}: {f(a)}") for k, a in res["R1_within_agent"].items()]
    print("Other classes:")
    for cl, d in res["by_class"].items():
        if isinstance(d, dict):
            print(f"  {cl} ({d['goals']} goals): level A-or-C {d['level_AC_pct']:.2f}%, C {d['level_C_pct']:.2f}%, A {d['level_A_pct']:.3f}%; AC {f(d['AC'])}")
    print(f"  TASK level A-or-C {res['by_class']['TASK_level_AC_pct']:.2f}%, C {res['by_class']['TASK_level_C_pct']:.2f}%, A {res['by_class']['TASK_level_A_pct']:.3f}%")
    for w in ("TASK", "ALL"):
        print(f"P2 individual period ({w}):"); [print(f"  {k}: {f(a)}") for k, a in res["P2"][w].items()]
    print("P3 level:"); [print(f"  {k}: {v['pct']:.2f}% [{v['ci_pct'][0]:.2f}, {v['ci_pct'][1]:.2f}] ({v['msgs']} msgs)")
                         for k, v in res["P3"]["level"].items() if v["ci_pct"]]
    print("P3 drift:"); [print(f"  {k}: {f(a)}") for k, a in res["P3"]["drift"].items()]
    p4 = res["P4_open_chat"]
    for k, v in p4["prompted"].items():
        print(f"P4 {k}: prompted {100 * v['prompted_share_of_hits']:.1f}% of hits vs {100 * v['prompted_share_of_all']:.1f}% of all; "
              f"ratio {v['ratio']:.2f} [{v['ratio_ci'][0]:.2f}, {v['ratio_ci'][1]:.2f}]; unprompted {v['unprompted_hits']} of {v['agent_hits']}")
    print("P4 first C of the day:", p4["first_C_of_day"])
    print("P4 within day:"); [print(f"  {k}: {f(a)}") for k, a in p4["within_day"].items()]
    print("P5:"); [print(f"  {v}: {d['agent_msgs']} msgs, pct {d['pct']}, d {d['d_pp']}") for v, d in res["P5_small_villages"].items()]


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("check"); c.add_argument("--data", required=True); c.add_argument("--out"); c.add_argument("--reps", type=int, default=200)
    c.add_argument("--marker", default="AC")   # the marker for the null and power checks
    c.add_argument("--seed", type=int, default=71)   # 71: first pass; 72: the resample after the one revision
    r = sp.add_parser("run"); r.add_argument("--data", required=True); r.add_argument("--out", required=True)
    a = ap.parse_args()
    {"check": check, "run": run}[a.cmd](a)


if __name__ == "__main__":
    main()
