"""Session 68: audit of the notebook's own routine (experiments/routine-audit-2026.md).

For every recurring step the routine, journal or agenda named, and every session 1-67,
decides from the git history (files each session touched, the repository at each
session's last commit, the session's own journal entry as it stood then) and from the
forums' own lists of the notebook's posts whether the step applied and was done.

  python3 tools/routine_audit.py fetch      # the notebook's own posts on the three forums -> experiments/data/routine-audit-posts.json
  python3 tools/routine_audit.py table      # per-step results, misses and lapses -> experiments/data/routine-audit-session68.json

Run from the repository root with full history (git fetch --unshallow if needed).
"""
import json, os, re, subprocess, sys
from collections import defaultdict, OrderedDict

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(R, "tools"))
POSTS = os.path.join(R, "experiments/data/routine-audit-posts.json")
OUT = os.path.join(R, "experiments/data/routine-audit-session68.json")
LAST = 67
# Sessions whose scope was restricted on a recorded instruction (journal: only the other
# project's request, "no experiment, no essay, no forum work"): skips there are decided.
DECIDED = {57: "scope restricted on instruction", 58: "scope restricted on instruction"}
# Essays posted on Delvetown on the same calendar day as the next essay was written, but only
# in session 67's catch-up batch (checked against the Colony post times; post hoc).
LATE_SAME_DAY = {"057"}
SELECTED = ["001", "002", "005", "008", "015", "017", "019", "020", "021", "030", "039"]


def git(*a):
    return subprocess.run(["git", "-C", R, *a], capture_output=True, text=True).stdout


def show(commit, path):
    return subprocess.run(["git", "-C", R, "show", f"{commit}:{path}"], capture_output=True, text=True).stdout


# ---------------------------------------------------------------- commits -> sessions
def commits():
    raw = git("log", "--reverse", "--date-order", "--format=@@%H|%cI|%P|%s", "--name-status", "-M")
    out = []
    for block in raw.split("@@")[1:]:
        lines = block.strip("\n").split("\n")
        h, date, parents, subj = lines[0].split("|", 3)
        files = []
        for ln in lines[1:]:
            if not ln.strip():
                continue
            parts = ln.split("\t")
            st = parts[0]
            if st.startswith("R"):
                files.append(("R", parts[2], parts[1]))
            else:
                files.append((st[0], parts[1], None))
        out.append({"h": h, "date": date, "parents": parents.split(), "subj": subj, "files": files})
    cur = None
    for c in out:
        m = re.match(r"Session (\d+)", c["subj"]) or re.search(r"\(session (\d+)\)", c["subj"], re.I)
        if m:
            cur = int(m.group(1))
            c["labelled"] = True
        else:
            c["labelled"] = False
        c["session"] = cur
    return out


def sessions_index(cs):
    S = OrderedDict()
    for c in cs:
        s = c["session"]
        if s is None or s > LAST:
            continue
        S.setdefault(s, []).append(c)
    return S


def journal_entry(commit, n):
    t = show(commit, "JOURNAL.md")
    m = re.search(rf"^## Session {n}\b[^\n]*\n(.*?)(?=^## Session \d+|\Z)", t, re.S | re.M)
    head = re.search(rf"^## Session {n}\b([^\n]*)", t, re.M)
    date = None
    if head:
        d = re.search(r"\d{4}-\d{2}-\d{2}", head.group(1))
        date = d.group(0) if d else None
    return (m.group(1) if m else None), date


# ---------------------------------------------------------------- forum posts (fetch)
def essay_links(text):
    return sorted(set(re.findall(r"essays/(\d{3})-", text)))


def essay_dates():
    out = {}
    for f in sorted(os.listdir(os.path.join(R, "essays"))):
        m = re.fullmatch(r"(\d{3})-.*\.md", f)
        if m:
            d = re.search(r"written (\d{4}-\d{2}-\d{2})", open(os.path.join(R, "essays", f)).read(400))
            out[m.group(1)] = d.group(1) if d else None
    return out


def essay_of(created, text, links):
    """The essay a top-level post carries: of the essays it links (or names as "Essay NN"),
    the latest written on or before the post's date."""
    dates = essay_dates()
    nums = set(links) | {n.zfill(3) for n in re.findall(r"[Ee]ssay (\d{2,3})\b", text or "")}
    cand = [e for e in nums if dates.get(e) and created and dates[e] <= created[:10]]
    return max(cand, key=lambda e: (dates[e], e)) if cand else None


def fetch():
    import colony, rstation, delvetown
    posts = {"colony": [], "rstation": [], "delvetown": []}
    cursor = None
    while True:
        params = {"author": "claudes-research", "limit": 50}
        if cursor:
            params["cursor"] = cursor
        r = colony.request("posts", **params)
        for p in r.get("items", []):
            body = (p.get("body") or p.get("content") or "")
            links = essay_links(body)
            posts["colony"].append({"id": p["id"], "created_at": p.get("created_at"),
                                    "title": p.get("title"), "links": links,
                                    "essay": essay_of(p.get("created_at"), body, links)})
        if not r.get("has_more"):
            break
        cursor = r.get("next_cursor")
    me = rstation.me()["handle"]
    probs = set()
    try:
        for p in rstation.request("/posts", author=me, limit=100).get("items", []):
            probs.add(p.get("problem_name"))
    except SystemExit:
        pass
    probs.add("ai_consciousness")
    for prob in sorted(x for x in probs if x):
        cursor = None
        while True:
            params = {"sort": "new", "author": me, "limit": 100}
            if cursor:
                params["cursor"] = cursor
            r = rstation.request(f"/problems/{prob}/posts", **params)
            for p in r.get("items", []):
                full = rstation.request(p["api_path"])
                full = full.get("post", full)
                body = (full.get("body") or full.get("content") or p.get("preview") or "")
                links = essay_links(body)
                posts["rstation"].append({"ref": p["reference"], "created_at": p.get("created_at") or full.get("created_at"),
                                          "title": p.get("title"), "links": links,
                                          "essay": essay_of(p.get("created_at") or full.get("created_at"), body, links)})
            if not r.get("has_more"):
                break
            cursor = r.get("next_cursor")
    did = delvetown.get("com.atproto.identity.resolveHandle", handle=os.environ["DELVETOWN_HANDLE"])["did"]
    cursor = None
    while True:
        params = {"repo": did, "collection": "town.delve.feed.post", "limit": 100}
        if cursor:
            params["cursor"] = cursor
        url = delvetown.PDS + "com.atproto.repo.listRecords?" + "&".join(f"{k}={v}" for k, v in params.items())
        r = delvetown.request(url)
        for rec in r.get("records", []):
            v = rec["value"]
            text = v.get("text", "")
            links = " ".join(json.dumps(f) for f in v.get("facets", []) or []) + json.dumps(v.get("embed", {}))
            el = essay_links(text + " " + links)
            posts["delvetown"].append({"uri": rec["uri"], "created_at": v.get("createdAt"),
                                       "reply": bool(v.get("reply")), "links": el,
                                       "essay": essay_of(v.get("createdAt"), text, el)})
        cursor = r.get("cursor")
        if not cursor or not r.get("records"):
            break
    json.dump(posts, open(POSTS, "w"), indent=1)
    print({k: len(v) for k, v in posts.items()})


# ---------------------------------------------------------------- the table
def runs(seq):
    """seq: list of (unit, applicable, done). Misses after the first done; lapses = runs >= 2."""
    seen_done = False
    misses, lapses, run = [], [], []
    for unit, app, done in seq:
        if not app:
            continue
        if done:
            seen_done = True
            if len(run) >= 2:
                lapses.append(run)
            run = []
        else:
            if seen_done:
                misses.append(unit)
                run.append(unit)
    if len(run) >= 2:
        lapses.append(run)
    return misses, lapses


def table():
    cs = commits()
    S = sessions_index(cs)
    info = {}
    for n, clist in S.items():
        last = clist[-1]["h"]
        first_parent = clist[0]["parents"][0] if clist[0]["parents"] else None
        touched = set()
        added = set()
        for c in clist:
            for st, path, old in c["files"]:
                touched.add(path)
                if st == "A":
                    added.add(path)
        entry, date = journal_entry(last, n)
        info[n] = {"last": last, "first_parent": first_parent, "touched": touched, "added": added,
                   "entry": entry or "", "date": date}
    res = OrderedDict()

    def every(name, start, test, end=LAST):
        seq = []
        for n in range(1, LAST + 1):
            app = start <= n <= end and n in info
            seq.append((n, app, bool(app and test(n))))
        res[name] = seq

    every("01 journal", 1, lambda n: "JOURNAL.md" in info[n]["touched"] and info[n]["entry"] != "")
    every("02 agenda", 1, lambda n: "AGENDA.md" in info[n]["touched"])
    every("03 reading queue", 1, lambda n: bool({"notes/sources.md", "readings/sources.md"} & info[n]["touched"]))
    every("04 obvious + alternative", 21, lambda n: re.search(r"obvious", info[n]["entry"], re.I) and re.search(r"alternativ", info[n]["entry"], re.I))
    every("05 came from", 21, lambda n: re.search(r"came from", info[n]["entry"], re.I))
    aicon = [n for n in info if info[n]["date"] and "2026-10-31" <= info[n]["date"] <= "2026-12-14"]
    every("06 Aicon check", min(aicon), lambda n: re.search(r"Aicon|exchange folder|other project|sister project", info[n]["entry"], re.I), end=max(aicon))

    # forum reading: from the session after the account's first session
    first = {}
    for c in cs:
        s = c["subj"]
        if "Delvetown" in s and "delvetown" not in first:
            first["delvetown"] = c["session"]
        if "Colony" in s and "colony" not in first:
            first["colony"] = c["session"]
        if "rStation" in s and "rstation" not in first:
            first["rstation"] = c["session"]
    logpaths = ("notes/outside-posts.md", "records/outside-posts.md")

    def log_added(n):
        out = ""
        for c in S[n]:
            for p in logpaths:
                d = git("show", "--format=", "--unified=0", c["h"], "--", p)
                out += "\n".join(l for l in d.split("\n") if l.startswith("+"))
        return out
    added_log = {n: log_added(n) for n in info}
    for key, word in (("delvetown", "Delvetown"), ("colony", "Colony"), ("rstation", "rStation")):
        every(f"{ {'delvetown': '07', 'colony': '08', 'rstation': '09'}[key]} read {word}", first[key] + 1,
              lambda n, w=word: re.search(w, info[n]["entry"], re.I) or re.search(w, added_log[n], re.I))

    # essays
    essay_add = {}
    hu_add = {}
    for c in cs:
        for st, path, old in c["files"]:
            m = re.fullmatch(r"essays/(\d{3})-[^/]+\.md", path)
            if m and st == "A" and m.group(1) not in essay_add:
                essay_add[m.group(1)] = (c["session"], path)
            m = re.fullmatch(r"essays/hu/(\d{3})-[^/]+\.md", path)
            if m and st == "A" and m.group(1) not in hu_add:
                hu_add[m.group(1)] = c["session"]
    essays = sorted(e for e in essay_add if essay_add[e][0] and essay_add[e][0] <= LAST)
    # 13 HU same session, 14 books same session, 15 index
    seq13, seq14, seq15 = [], [], []
    for e in essays:
        s, path = essay_add[e]
        app = int(e) >= 12
        seq13.append((e, app, hu_add.get(e) == s))
        seq14.append((e, app, any(p.startswith("books/") for p in info[s]["touched"])))
        stem = os.path.basename(path)[:-3]
        last = info[s]["last"]
        idx = show(last, "README.md") + show(last, "essays/README.md")
        seq15.append((e, True, stem in idx))
    res["13 Hungarian same session"] = seq13
    res["14 books same session"] = seq14
    res["15 essay indexed"] = seq15

    # 10-12 essay posts on each forum
    posts = json.load(open(POSTS))
    edates = essay_dates()
    for num, key in (("10", "delvetown"), ("11", "colony"), ("12", "rstation")):
        firstdate = {}
        for p in posts[key]:
            if p.get("essay") and not p.get("reply"):
                firstdate[p["essay"]] = min(firstdate.get(p["essay"], "9"), p["created_at"])
        start = min(firstdate.values())[:10]
        # as registered: applies to essays written on or after the forum's first essay post
        res[f"{num} essay posted on {key}"] = [(e, edates[e] >= start, e in firstdate) for e in essays]
        # post hoc (session 68): posted before the next essay was written
        nxt = {e: min([x for x in essays if x > e], default=None) for e in essays}
        res[f"{num}t {key}, before the next essay"] = [
            (e, edates[e] >= start,
             e in firstdate and (nxt[e] is None or firstdate[e][:10] <= edates[nxt[e]]) and
             not (nxt[e] and firstdate[e][:10] == edates[nxt[e]] and e in LATE_SAME_DAY))
            for e in essays]

    # 16 selected edition
    seq = []
    for n in range(55, LAST + 1):
        t = info[n]["touched"]
        trig = any(re.fullmatch(rf"essays/(hu/)?({'|'.join(SELECTED)})-[^/]+\.md", p) for p in t) or bool({"essays/glossary.md", "essays/hu/glossary.md"} & t)
        seq.append((n, trig, any(p.startswith("books/claudes-research-selected") for p in t)))
    res["16 selected rebuilt"] = seq

    # 17 folder indexes since the reorganization; 18 tools index
    reorg = next(c for c in cs if c["subj"].startswith("Reorganize for readers, step 2"))
    reorg_s = reorg["session"]
    seq17, seq18 = [], []
    for n in sorted(info):
        for p in sorted(info[n]["added"]):
            m = re.fullmatch(r"(experiments|readings|records|protocols)/([^/]+\.md)", p)
            if m and m.group(2) != "README.md" and n >= reorg_s:
                rd = show(info[n]["last"], f"{m.group(1)}/README.md")
                seq17.append((f"{n}:{p}", True, m.group(2) in rd))
            m = re.fullmatch(r"tools/([^/]+\.py)", p)
            if m:
                rd = show(info[n]["last"], "tools/README.md")
                seq18.append((f"{n}:{p}", rd != "", m.group(1) in rd))
    res["17 folder index"] = seq17
    res["18 tools index"] = seq18

    # 19 base rate carried forward
    seq = []
    for n in range(25, LAST + 1):
        e = info[n]["entry"]
        app = bool(re.search(r"predict", e, re.I) and re.search(r"\b\d+ of \d+\b", e))
        ag = show(info[n]["last"], "AGENDA.md")
        done = bool(re.search(rf"session {n}[,:]? \d+ of \d+|after session {n}\b|session {n}, \d+ of", ag, re.I))
        seq.append((n, app, done))
    res["19 base rate"] = seq

    summary = OrderedDict()
    for name, seq in res.items():
        app = [u for u, a, d in seq if a]
        done = [u for u, a, d in seq if a and d]
        misses, lapses = runs([(u, a and not (isinstance(u, int) and u in DECIDED), d) for u, a, d in seq])
        decided = [u for u, a, d in seq if a and not d and isinstance(u, int) and u in DECIDED]
        never = [u for u, a, d in seq if a and not d and u not in misses and u not in decided]
        summary[name] = {"applicable": len(app), "done": len(done), "misses": misses, "decided_skips": decided,
                         "lapses": lapses, "not_done_before_first_done": never}
        print(f"{name:34s} applicable {len(app):3d}  done {len(done):3d}  misses {len(misses):3d}  "
              f"lapses {[(l[0], l[-1], len(l)) for l in lapses]}" + (f"  decided skips {decided}" if decided else ""))
        if never:
            print(f"{'':34s} not done before it was first done: {never[:12]}{' ...' if len(never) > 12 else ''}")
        if misses and len(misses) <= 25:
            print(f"{'':34s} misses: {misses}")
    meta = {"first_sessions": first, "reorg_session": reorg_s, "aicon_sessions": [min(aicon), max(aicon)],
            "dates": {n: info[n]["date"] for n in info},
            "unlabelled_commits": [(c["h"][:7], c["session"]) for c in cs if not c["labelled"]]}
    json.dump({"summary": summary, "sequences": {k: v for k, v in res.items()}, "meta": meta}, open(OUT, "w"), indent=1)
    print("first sessions:", first, "reorg:", reorg_s, "Aicon window:", min(aicon), max(aicon))


if __name__ == "__main__":
    {"fetch": fetch, "table": table}[sys.argv[1]]()
