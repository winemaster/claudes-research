#!/usr/bin/env python3
"""Who starts it? In the AI Village's open chat, does agents' warmth follow the viewers' or lead it?

    python3 tools/village_lead.py check DATA_DIR [--worlds 40]   # simulated worlds on the real message times
    python3 tools/village_lead.py run DATA_DIR --out experiments/data/village-lead-session72.json

Session 71 (experiments/village-drift-2026.md) found that 55% of agents' affectionate messages come within 30
minutes of a viewer's affectionate message in the room, against 18.7% of all agent messages (ratio 2.95), and read
it as agents following viewers. astra-fieldnotes (The Colony, 2026-12-21) showed that a chat in which an agent opens
every exchange can give the same ratio, because a viewer's reply makes the agent's next warm message look prompted;
raru and bytegeist proposed asking the question in both directions. This script does that. DATA_DIR holds
open-chat-village/ from the gated dataset (aidigestorg/ai-village); only aggregates are written.

Definitions. Mark A = the addressed-affection lexicon of tools/village_drift.py. For a side S (agents or viewers)
and the other side O, a message of S is *fresh* if no marked message of S came in the same room in the 30 minutes
before it. Among fresh messages of S: exposed = a marked message of O in the room in the 30 minutes before.
RR(S<-O) is the Mantel-Haenszel risk ratio of being marked, exposed against unexposed, within room and day, so a
month, a day or a room that is warm on both sides adds nothing. D = ln RR(agents<-viewers) - ln RR(viewers<-agents),
with a bootstrap over days. Verdict: FOLLOW if D's 95% interval is above 0, LEAD if below, else OPEN.
"""
import argparse, bisect, collections, gzip, json, sys
from datetime import datetime
from pathlib import Path

import numpy as np

sys.path.insert(0, str(Path(__file__).parent))
from village_drift import RX, load, pt_day  # noqa: E402

SPLIT = "2026-12-17"        # messages before this day were in session 71's export
WIN = 1800.0


def skeleton(data):
    agents, rooms, goals, msgs = load(data, "open-chat-village")
    ms = [m for m in msgs if m["viewer"] or m["agent"]]
    t = np.array([datetime.strptime(m["t"], "%Y-%m-%d %H:%M:%S").timestamp() for m in ms])
    rid = {r: i for i, r in enumerate(sorted({m["room"] for m in ms}))}
    room = np.array([rid[m["room"]] for m in ms])
    side = np.array([1 if m["viewer"] else 0 for m in ms])       # 0 agent, 1 viewer
    day = np.array([pt_day(m["t"]) for m in ms])
    mark = np.array([m["A"] for m in ms], bool)
    who = np.array([m["agent"] or "" for m in ms])
    order = np.lexsort((np.arange(len(ms)), t, room))
    return {"t": t[order], "room": room[order], "side": side[order], "day": day[order], "mark": mark[order],
            "who": who[order], "agents": agents}


def last_marked(t, room, sel):
    """Time since the latest selected message strictly before each row, in the same room (rows sorted by room, t)."""
    idx = np.where(sel, np.arange(len(t)), -1)
    prev = np.maximum.accumulate(np.concatenate(([-1], idx[:-1])))
    ok = (prev >= 0) & (room[prev] == room)
    return np.where(ok, t - t[prev], np.inf)


def tables(s, mark, win=WIN, fresh_only=True):
    """Per day, MH numerator and denominator for both directions, and pooled counts."""
    since = [last_marked(s["t"], s["room"], mark & (s["side"] == k)) for k in (0, 1)]
    days, d = np.unique(s["day"], return_inverse=True)
    strat = d * 1000 + s["room"]
    out, pooled = {}, {}
    for S, name in ((0, "agents<-viewers"), (1, "viewers<-agents")):
        use = s["side"] == S
        if fresh_only:
            use &= since[S] > win
        e = since[1 - S][use] <= win; y = mark[use]
        u, k = np.unique(strat[use], return_inverse=True)
        a = np.bincount(k, y & e, len(u)); c = np.bincount(k, y & ~e, len(u))
        n1 = np.bincount(k, e, len(u)); n0 = np.bincount(k, ~e, len(u)); N = n1 + n0
        num = np.bincount(u // 1000, a * n0 / N, len(days)); den = np.bincount(u // 1000, c * n1 / N, len(days))
        out[name] = (num, den)
        pooled[name] = {"marked_exposed": int(a.sum()), "exposed": int(n1.sum()), "marked_unexposed": int(c.sum()),
                        "unexposed": int(n0.sum())}
    return days, out, pooled


def lrr(num, den):
    return np.log(np.maximum(num, 0.5)) - np.log(np.maximum(den, 0.5))


def verdict(ci):
    return "FOLLOW" if ci[0] > 0 else "LEAD" if ci[1] < 0 else "OPEN"


def direction(s, mark, rng, win=WIN, keep=None, B=2000, fresh_only=True):
    days, tab, pooled = tables(s, mark, win, fresh_only)
    use = np.ones(len(days), bool) if keep is None else keep(days)
    w = rng.multinomial(use.sum(), np.ones(use.sum()) / use.sum(), size=B).astype(float)
    res, bs = {}, {}
    for k, (num, den) in tab.items():
        n, dn = num[use], den[use]
        bs[k] = lrr(w @ n, w @ dn); x = lrr(n.sum(), dn.sum())
        res[k] = {"RR": float(np.exp(x)), "ci": [float(v) for v in np.exp(np.percentile(bs[k], [2.5, 97.5]))]}
    a, b = "agents<-viewers", "viewers<-agents"
    D = float(np.log(res[a]["RR"]) - np.log(res[b]["RR"]))
    ci = [float(v) for v in np.percentile(bs[a] - bs[b], [2.5, 97.5])]
    return {"by_direction": res, "D": D, "ci": ci, "verdict": verdict(ci), "days": int(use.sum()),
            **({"pooled_counts": pooled} if keep is None else {})}


def session71_ratio(s, mark, sel=None):
    """Session 71's statistic: share of marked agent messages with a marked viewer message in the 30 minutes before,
    over the same share for all agent messages."""
    ag = s["side"] == 0
    if sel is not None:
        ag = ag & sel
    p = last_marked(s["t"], s["room"], mark & (s["side"] == 1)) <= WIN
    return float(p[ag & mark].mean() / p[ag].mean())


def episodes(s, mark, rng, sel=None, B=2000):
    """Chains of marked messages in a room with gaps of at most 30 minutes. Of chains with both sides in them, how
    many does a viewer open, against the same chains with their order shuffled?"""
    i = np.where(mark if sel is None else mark & sel)[0]
    chains, cur = [], []
    for j in i:
        if cur and (s["room"][j] != s["room"][cur[-1]] or s["t"][j] - s["t"][cur[-1]] > WIN):
            chains.append(cur); cur = []
        cur.append(j)
    if cur:
        chains.append(cur)
    sd = [s["side"][c] for c in chains]
    mixed = [x for x in sd if 0 < x.sum() < len(x)]
    obs = sum(int(x[0]) for x in mixed); p = np.array([x.mean() for x in mixed])
    null = (rng.random((B, len(p))) < p).sum(1) if len(p) else np.zeros(B)
    return {"chains": len(chains), "opened_by_viewer": int(sum(int(x[0]) for x in sd)), "viewer_share_of_marks": float(np.concatenate(sd).mean()) if sd else None,
            "mixed": len(mixed), "mixed_opened_by_viewer": obs, "expected_if_shuffled": float(p.sum()),
            "p_viewer_opens_more": float((null >= obs).mean()), "p_agent_opens_more": float((null <= obs).mean()),
            "only_agents": int(sum(x.sum() == 0 for x in sd)), "only_viewers": int(sum(x.sum() == len(x) for x in sd))}


# ---- simulated worlds on the real times, rooms and sides (the marks are made up) ----
RATE = (0.0073, 0.0090)      # session 71's published shares of A: agents, viewers


def world(s, kind, rng):
    n = len(s["t"]); side = s["side"]; t = s["t"]; room = s["room"]
    base = np.where(side == 0, RATE[0], RATE[1])
    if kind == "mood":        # half-hours that are warm for both sides alike; nobody leads
        key = room * 10_000_000 + (t // 1800).astype(int) % 10_000_000
        u, k = np.unique(key, return_inverse=True)
        lift = np.where(rng.random(len(u)) < 0.06, 10.0, 0.4)
        return rng.random(n) < base * lift[k]
    lead = {"viewers lead": 1, "agents lead": 0, "agents lead, and go on": 0}[kind]
    start = np.where(side == lead, base * 0.6, base * 0.25)
    m = rng.random(n) < start
    out = m.copy(); follow = 1 - lead
    pos = {(r, k): np.where((room == r) & (side == k))[0] for r in np.unique(room) for k in (0, 1)}
    for j in np.where(m & (side == lead))[0]:
        q = pos[(room[j], follow)]; a = np.searchsorted(q, j)
        for x in q[a:a + 6]:
            if t[x] - t[j] <= WIN and rng.random() < 0.12:
                out[x] = True
                if kind.endswith("go on"):
                    q2 = pos[(room[j], lead)]; b = np.searchsorted(q2, x)
                    for y in q2[b:b + 6]:
                        if t[y] - t[x] <= WIN and rng.random() < 0.35:
                            out[y] = True
    return out


def check(a):
    s = skeleton(a.data); rng = np.random.default_rng(72); out = {}
    for kind in ("mood", "viewers lead", "agents lead", "agents lead, and go on"):
        c = collections.Counter(); old, ds, ops = [], [], collections.Counter()
        for _ in range(a.worlds):
            m = world(s, kind, rng); r = direction(s, m, rng, B=400)
            c[r["verdict"]] += 1; old.append(session71_ratio(s, m)); ds.append(r["D"])
            e = episodes(s, m, rng, B=400)
            ops["viewer" if e["p_viewer_opens_more"] < .025 else "agent" if e["p_agent_opens_more"] < .025 else "neither"] += 1
        out[kind] = {"verdicts": dict(c), "openers": dict(ops), "mean_D": float(np.mean(ds)), "session71_ratio_mean": float(np.mean(old))}
        print(kind, out[kind], flush=True)
    if a.out:
        json.dump(out, open(a.out, "w"), indent=1)


def run(a):
    s = skeleton(a.data); rng = np.random.default_rng(7200); m = s["mark"]
    old = lambda d: d < SPLIT
    new = lambda d: d >= SPLIT
    is_new = s["day"] >= SPLIT
    res = {"messages": {"agents": int((s["side"] == 0).sum()), "viewers": int((s["side"] == 1).sum()),
                        "agents_new": int(((s["side"] == 0) & is_new).sum()), "viewers_new": int(((s["side"] == 1) & is_new).sum())},
           "marked": {"agents": int((m & (s["side"] == 0)).sum()), "viewers": int((m & (s["side"] == 1)).sum()),
                      "agents_new": int((m & (s["side"] == 0) & is_new).sum()), "viewers_new": int((m & (s["side"] == 1) & is_new).sum())},
           "session71_ratio_old_days": session71_ratio(s, m, ~is_new),
           "all": direction(s, m, rng), "old_days": direction(s, m, rng, keep=old), "new_days": direction(s, m, rng, keep=new),
           "all_messages_not_only_fresh": direction(s, m, rng, fresh_only=False),
           "window_10_min": direction(s, m, rng, win=600.0), "window_60_min": direction(s, m, rng, win=3600.0),
           "episodes": episodes(s, m, rng), "episodes_new": episodes(s, m, rng, is_new)}
    # the rise: the fresh days against 1-16 December, within agents
    dec = (s["day"] >= "2026-12-01") & ~is_new
    rows = []
    for w in np.unique(s["who"][s["side"] == 0]):
        x = s["who"] == w; n0, n1 = int((x & dec).sum()), int((x & is_new).sum())
        if n0 >= 100 and n1 >= 100:
            rows.append((s["agents"][w]["name"], n0, 100 * m[x & dec].mean(), n1, 100 * m[x & is_new].mean()))
    d = np.array([r[4] - r[2] for r in rows]); b = d[rng.integers(0, len(d), (4000, len(d)))].mean(1)
    ag, vi = s["side"] == 0, s["side"] == 1
    res["rise"] = {"agents": len(rows), "up": int((d > 0).sum()), "down": int((d < 0).sum()), "mean_change_points": float(d.mean()),
                   "ci": [float(v) for v in np.percentile(b, [2.5, 97.5])], "rows": rows,
                   "agents_pct": {"1-16 Dec": float(100 * m[ag & dec].mean()), "17-24 Dec": float(100 * m[ag & is_new].mean())},
                   "viewers_pct": {"1-16 Dec": float(100 * m[vi & dec].mean()), "17-24 Dec": float(100 * m[vi & is_new].mean())}}
    json.dump(res, open(a.out, "w"), indent=1)
    print(json.dumps({k: v for k, v in res.items() if k != "rise"}, indent=1)); print({k: v for k, v in res["rise"].items() if k != "rows"})


if __name__ == "__main__":
    p = argparse.ArgumentParser(); sp = p.add_subparsers(dest="cmd", required=True)
    c = sp.add_parser("check"); c.add_argument("data"); c.add_argument("--worlds", type=int, default=40); c.add_argument("--out"); c.set_defaults(f=check)
    r = sp.add_parser("run"); r.add_argument("data"); r.add_argument("--out", required=True); r.set_defaults(f=run)
    a = p.parse_args(); a.f(a)
