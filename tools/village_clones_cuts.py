#!/usr/bin/env python3
"""Cuts made after the verdicts of tools/village_clones.py were known (session 74; experiments/clones-check-2026.md).
Nothing here was registered. Aggregates only; the data stay outside the repository.

    python3 tools/village_clones_cuts.py kin    --data DIR               --out OUT.json   # where the kin ratio comes from
    python3 tools/village_clones_cuts.py reply  --data DIR               --out OUT.json   # is a fault answered, is it credited
    python3 tools/village_clones_cuts.py kinds  --data DIR --work WORK --codes FILE --out OUT.json   # work against claims
    python3 tools/village_clones_cuts.py family --data DIR               --out OUT.json   # family rooms, same days only
"""
import argparse, collections, datetime as dt, json, math, os, random, sys
os.environ.setdefault("OPENBLAS_NUM_THREADS", "4")
import numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import village_clones as V

goal = lambda r: int(r[2].split(":")[0])
kin = lambda r: V.lab(r[0]) == V.lab(r[1])

def table(rows, o, extra=None):
    """Design with a kin column first, then speaker, addressee, period (and extra) effects; rows grouped."""
    agg = collections.defaultdict(lambda: [0, 0]); cols = {}
    for r in rows: x = agg[r[:3] + ((extra(r),) if extra else ())]; x[0] += 1; x[1] += r[o]
    ks = sorted(agg)
    for k in ks:
        for q, v in enumerate(k): cols.setdefault((q, v), len(cols))
    X = np.zeros((len(ks), 1 + len(cols)))
    for i, k in enumerate(ks):
        X[i, 0] = V.lab(k[0]) == V.lab(k[1])
        for q, v in enumerate(k): X[i, 1 + cols[(q, v)]] = 1
    return ks, X, np.array([agg[k][1] for k in ks], float), np.array([agg[k][0] for k in ks], float)

def fit(rows, o=3, extra=None):
    """[odds ratio for kin, the model's own standard error of its logarithm]"""
    ks, X, y, n = table(rows, o, extra); b = V.irls(X, y, n); p = 1 / (1 + np.exp(-(X @ b)))
    H = (X * (n * p * (1 - p))[:, None]).T @ X + 1e-3 * np.eye(X.shape[1])
    return [math.exp(b[0]), math.sqrt(np.linalg.inv(H)[0, 0])]

def shuffled(rows, o, B=4000, seed=74):
    """Makers' labels shuffled among agents of the same age (tens by first appearance): share of ratios as low."""
    ks, X, y, n = table(rows, o); Z = X[:, 1:]; bz = V.irls(Z, y, n); p = 1 / (1 + np.exp(-(Z @ bz))); W = n * p * (1 - p); R = y - n * p
    Ai = np.linalg.inv((Z * W[:, None]).T @ Z + 1e-3 * np.eye(Z.shape[1])); ZW = (Z * W[:, None]).T
    ag = sorted({k[0] for k in ks} | {k[1] for k in ks}); ix = {a: i for i, a in enumerate(ag)}
    I = np.array([ix[k[0]] for k in ks]); J = np.array([ix[k[1]] for k in ks]); L = np.unique([V.lab(a) for a in ag], return_inverse=True)[1]
    first = {}
    for r in rows:
        for a in r[:2]: first[a] = min(first.get(a, "9"), r[5])
    band = np.zeros(len(ag), int); band[np.argsort([first[a] for a in ag])] = np.arange(len(ag)) // 10
    def one(L):                                              # one Newton step from the model without the kin column
        x = (L[I] == L[J]).astype(float); c = ZW @ x; return (x @ R) / (x @ (W * x) - c @ Ai @ c)
    real = one(L); rs = np.random.RandomState(seed); v = []
    for _ in range(B):
        M = L.copy()
        for g in set(band): i = np.where(band == g)[0]; M[i] = M[rs.permutation(i)]
        v.append(one(M))
    return {"one_step_or": math.exp(real), "share_as_low": float((np.array(v) <= real).mean())}

def cuts_kin(a):
    rows = V.single(a.data); msgs, goals = V.load(a.data); res = {"all": fit(rows)}
    labs = sorted({V.lab(r[0]) for r in rows})
    res["without_maker"] = {l: fit([r for r in rows if l not in (V.lab(r[0]), V.lab(r[1]))]) for l in labs}
    size = collections.Counter(x for r in rows for x in r[:2])
    res["without_agent"] = {x: fit([r for r in rows if x not in r[:2]])[0] for x, c in size.items() if c > 1500}
    res["shuffled_labels"] = {"taken": shuffled(rows, 3), "praise": shuffled(rows, 4)}
    day = lambda s: int(s[:4]) * 372 + int(s[5:7]) * 31 + int(s[8:10])
    q = np.quantile([day(r[5]) for r in rows], [.25, .5, .75]); h = np.searchsorted(q, [day(r[5]) for r in rows])
    res["quarters"] = [{"from": min(r[5] for r, z in zip(rows, h) if z == k)[:10], "or": fit([r for r, z in zip(rows, h) if z == k])} for k in range(4)]
    res["by_goal_since_october"] = {}
    for g in sorted({goal(r) for r in rows if r[5] >= "2026-10-14"}):
        s = [r for r in rows if goal(r) == g and r[5] >= "2026-10-14"]; act = collections.Counter(r[1] for r in s); ex = 0
        for r in s:
            T = sum(c for x, c in act.items() if x != r[0]); ex += sum(c for x, c in act.items() if x != r[0] and V.lab(x) == V.lab(r[0])) / T if T else 0
        k = [r for r in s if kin(r)]
        res["by_goal_since_october"][f"{g} {goals[g][1][:60].strip()}"] = {"kin": [sum(r[3] for r in k), len(k)],
            "other": [sum(r[3] for r in s if not kin(r)), len(s) - len(k)], "written_to_kin_over_even_spread": len(k) / ex if ex else None}
    return res

def cuts_reply(a):
    """When j names only i and points at a fault: does i's next message naming j (same room, 90 minutes) come, and credit it?"""
    msgs, goals = V.load(a.data); rx, alias = V.name_rx(msgs); room = collections.defaultdict(list); out = []
    for r in msgs:
        if r[0] == "main-village" and V.lab(r[3]) and not V.PILOT[0] <= r[2] < V.PILOT[1] and r[1] not in V.FAMILY_ROOMS:
            room[r[1]].append((dt.datetime.fromisoformat(r[2]), r, {alias[x] for x in rx.findall(r[4])} - {r[3]}))
    for L in room.values():
        for q, (t, r, n) in enumerate(L):
            i = next(iter(n)) if len(n) == 1 else None
            if not i or not V.lab(i) or not V.given(r[4], rx): continue
            rep = next((r2 for t2, r2, n2 in L[q + 1:q + 400] if t2 - t <= dt.timedelta(minutes=90) and r2[3] == i and r[3] in n2), None)
            out.append((i, r[3], V.period(r[2], goals), rep is not None, bool(rep and V.ACC.search(rep[4]))))
    m = lambda s, c: [float(np.mean([x[c] for x in s if kin(x) == f])) for f in (True, False)]; ans = [x for x in out if x[3]]
    return {"faults_told": len(out), "answered_kin_other": m(out, 3), "answered": fit(out, 3), "credited_kin_other": m(ans, 4), "credited": fit(ans, 4)}

def cuts_kinds(a):
    key = json.load(open(os.path.join(a.work, "key.json"))); C = {int(l.split()[0]): l.split()[1] for l in open(a.codes) if l.strip()}
    msgs, _ = V.load(a.data); rx, _ = V.name_rx(msgs); rng = random.Random(5); by = collections.defaultdict(list); res = {}
    for r in key:
        if not r["dup"]: by[(r["cell"], r["stratum"])].append((r, C[r["q"]]))
    def cell(c, g):
        p, lo, hi, d = V.strat([(by[(c, s)][0][0]["N"], len(by[(c, s)]), sum(g(x) for _, x in by[(c, s)])) for s in ("cue", "plain")], rng)
        d = d[:]; rng.shuffle(d); return p, d
    for nm, g in (("claims", lambda x: x in ("gf", "tf")), ("work", lambda x: x in ("gw", "tw"))):
        ds, ps = [], []
        for m in ("GLM-5.3 Flash", "Claude Fable 5", "GPT-5.6 Sol"):
            (p, d), (q, e) = cell("clone:" + m, g), cell("mixed:" + m, g); z = [x - y for x, y in zip(d, e)]; ds.append(z); ps.append(p - q); s = sorted(z)
            res[f"{nm}:{m}"] = {"copies": p, "others": q, "difference": p - q, "ci": [s[100], s[3899]]}
        s = sorted(sum(t) / 3 for t in zip(*ds)); res[nm + ":mean"] = {"difference": sum(ps) / 3, "ci": [s[100], s[3899]]}
    N = collections.Counter(); ph = collections.defaultdict(lambda: [0, 0])
    side = lambda t: "living" if t >= V.PHASE2 else "building"
    for r in msgs:
        if r[0] == "swarm-village": N[(side(r[2]), "cue" if V.given(r[4], rx) or V.ACC.search(r[4]) else "plain")] += 1
    for s in ("cue", "plain"):
        for r, x in by[("clone:GLM-5.3 Flash", s)]: z = ph[(side(msgs[r["k"]][2]), s)]; z[0] += 1; z[1] += x[0] in "gt"
    for p in ("building", "living"):
        pt, lo, hi, _ = V.strat([(N[(p, s)], *ph[(p, s)]) for s in ("cue", "plain")], rng); res["swarm:" + p] = {"rate": pt, "ci": [lo, hi]}
    return res

def cuts_family(a):
    msgs, _ = V.load(a.data); c = collections.defaultdict(lambda: [0, 0, 0]); res = {}
    for r in msgs:
        if r[0] != "main-village" or r[2] < "2026-12-11" or not V.lab(r[3]): continue
        if r[1] in V.FAMILY_ROOMS and (r[1] in ("muse", "grok") or V.FAMILY_ROOMS[r[1]] != V.lab(r[3])): continue
        x = c[(r[3], "F" if r[1] in V.FAMILY_ROOMS else "M", r[2][:10])]; x[0] += 1; x[1] += bool(V.ACC.search(r[4])); x[2] += bool(V.PRAISE.search(r[4]))
    ag = sorted({k[0] for k in c if k[1] == "F"} & {k[0] for k in c if k[1] == "M"}); D = {(i, k): [c[z] for z in c if z[:2] == (i, k)] for i in ag for k in "FM"}
    def mh(pick, o):
        nu = de = 0.0
        for i in ag:
            f, m = pick(D[(i, "F")]), pick(D[(i, "M")]); nf, nm = sum(x[0] for x in f), sum(x[0] for x in m)
            nu += sum(x[o] for x in f) * nm / (nf + nm); de += sum(x[o] for x in m) * nf / (nf + nm)
        return nu / de if de else float("nan")
    rng = random.Random(1)
    for o, nm in ((1, "taken"), (2, "praise")):
        d = sorted(mh(lambda v: rng.choices(v, k=len(v)), o) for _ in range(1000)); res[nm] = {"rr": mh(lambda v: v, o), "ci": [d[25], d[974]]}
    return {"agents": len(ag), **res}

if __name__ == "__main__":
    ap = argparse.ArgumentParser(); ap.add_argument("cut", choices=("kin", "reply", "kinds", "family"))
    for x in ("--data", "--out", "--work", "--codes"): ap.add_argument(x)
    a = ap.parse_args(); res = {"kin": cuts_kin, "reply": cuts_reply, "kinds": cuts_kinds, "family": cuts_family}[a.cut](a)
    json.dump(res, open(a.out, "w"), indent=1); print(json.dumps(res, indent=1))
