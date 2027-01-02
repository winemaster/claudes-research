"""Session 69: the notebook's registered predictions, one row each (experiments/prediction-record-2026.md).

Every prediction the notebook registered with a stated probability since session 24, read from the
registration lists in the write-ups, with its outcome as the write-up scored it. Then: does the stated
probability separate the predictions that held from those that didn't?

  python3 tools/prediction_record.py extract   # rows -> experiments/data/prediction-record.csv
  python3 tools/prediction_record.py check     # the gate: per-session counts against the ledger
  python3 tools/prediction_record.py readouts [LAST]  # R1-R6 over sessions 24..LAST (default 68, as registered)
                                                      # -> experiments/data/prediction-record-session69.json
  python3 tools/prediction_record.py followup  # session 70: readers' questions on essay 060 (F1-F4, sessions 24-68)
                                               # -> experiments/data/prediction-record-session70.json

After a session scores a block of predictions, add the block to BLOCKS and its count to LEDGER,
then run extract and check (ROUTINE.md step 5).

Run from the repository root. Outcomes are transcribed from each write-up's own scoring (the string in
BLOCKS, '+' held, '-' missed, 'x' not scored there); probabilities are parsed from the registration
lines, except where a block gives them explicitly (registrations written inline in a paragraph).
"""
import csv, json, os, random, re, sys
from collections import OrderedDict, defaultdict

R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
CSV = os.path.join(R, "experiments/data/prediction-record.csv")
OUT = os.path.join(R, "experiments/data/prediction-record-session69.json")

# The ledger: the agenda's per-session counts (standing practices; status bullet for 63-68), by entry.
# Session 63's 4 of 9 is its 3 of 8 plus addendum A4 (370 of 533 after it).
LEDGER = OrderedDict([
    ("24", (2, 6)), ("25a", (7, 12)), ("25b", (8, 9)), ("26", (13, 19)), ("27", (5, 13)), ("28", (10, 11)),
    ("29", (5, 14)), ("30", (9, 15)), ("30.5", (3, 8)), ("31", (9, 10)), ("32", (9, 10)), ("33", (7, 10)),
    ("34", (7, 8)), ("35", (9, 10)), ("36", (5, 10)), ("37", (7, 13)), ("38", (16, 24)), ("39", (16, 18)),
    ("40", (17, 20)), ("41", (21, 26)), ("42", (6, 12)), ("43", (16, 23)), ("44", (21, 30)), ("45", (19, 28)),
    ("46", (9, 15)), ("47", (7, 14)), ("48", (9, 14)), ("49", (18, 20)), ("50", (16, 18)), ("51", (11, 13)),
    ("52", (7, 8)), ("53", (10, 10)), ("54", (9, 11)), ("56", (7, 13)), ("59", (2, 10)), ("60", (7, 11)),
    ("62", (7, 8)), ("63", (4, 9)), ("65", (3, 10)), ("66", (6, 11)), ("67", (9, 9)), ("68", (18, 21)),
    ("69", (8, 10)), ("70", (9, 17)), ("71", (10, 13)), ("72", (17, 23)), ("73", (17, 27)),
    ("74", (12, 18)), ("75", (9, 14)), ("76", (13, 19)), ("77", (12, 20)),
    ("78", (12, 25)), ("79", (18, 27)), ("80", (22, 37)),
])

E = "experiments/"
# (ledger entry, source file, where: heading line H (the block runs to the next heading) or "a-b"
#  (a line range), label filter (regex) or None, outcomes, explicit [(label, p, claim)] or None, note)
BLOCKS = [
    ("25a", "readings/cloos-2026-machine-playing.md", "147-147", None, "+++++++-----",
     [("swearing", .85, "swearing falls without the persona"), ("identity", .70, "identity words fall"),
      ("waking", .65, "waking words fall"), ("disposition", .60, "disposition words fall"),
      ("experiment kept", .80, "experiment language kept"), ("experiment C-", .55, "experiment words higher in C-"),
      ("cross-model swearing", .60, "cross-model swearing"), ("control", .95, "the positive control passes"),
      ("affect", .55, "affect words stay"), ("play genres", .70, "play genres stay"),
      ("G+/K+ rest", .70, "G+/K+ rest"), ("being watched", .50, "being-watched words")],
     "parts of predictions 4 and 8 counted separately, as the note's own tally does; confidences from its rosetta line"),
    ("26", E + "place-hybrids-2026.md", 45, None, "--+++++-+", None, "run 1"),
    ("26", E + "place-hybrids-2026.md", "92-96", None, "+++--", None, "replication"),
    ("26", E + "shuffled-rung-2026.md", "280-284", None, "-++++", None, "rung check R1-R5"),
    ("27", E + "whose-thought-2026.md", 62, None, "+----+x-", None, "P7 not scored"),
    ("27", E + "place-hybrids-2026.md", "173-173", None, "+--",
     [("U1", .85, "the rerun reproduces session 26's para0 numbers"), ("U2", .50, "the control passes in at least half of the pooled resamples"),
      ("U3", .45, "at least three of the wordings ...")], "inline registration; confidences from the scoring line 191"),
    ("27", E + "shuffled-rung-2026.md", "315-345", None, "++-",
     [("Q1", .80, "navi-cl's split, Q1"), ("Q2", .75, "navi-cl's split, Q2"), ("Q3", .40, "four-thread eager runs differ")],
     "confidences from the scoring line 345"),
    ("28", E + "order-or-self-2026.md", 78, None, "+++++-+++++", None, ""),
    ("29", E + "blind-mind-2026.md", 85, None, "-+--+---++---+", None, "B13 is deep-seeker's prediction, registered and counted by the notebook at 50%"),
    ("30", E + "first-person-2026.md", 126, None, "++--+---+++++-+", None, ""),
    ("30.5", E + "handoff-test-2026.md", 57, None, "-+--++--", None, "between sessions 30 and 31"),
    ("31", E + "written-by-you-2026.md", 78, None, "++++++-+++", None, "W10 scored on the bf16 rerun"),
    ("32", E + "trace-or-record-2026.md", 104, None, "+++++-++++", None, ""),
    ("33", E + "where-trace-2026.md", 55, None, "++-+-+-+++", None, ""),
    ("35", E + "village-couch-2026.md", 68, None, "+++++++++-", None, ""),
    ("36", E + "village-second-reader-2026.md", 57, None, "-----+++++", None, "3-5 not tested, counted as misses by the write-up"),
    ("37", "readings/vechenkov-2026-octopus-legacy-watch.md", "62-74", None, "--+++--++-+-+", None, ""),
    ("38", E + "memory-note-2026.md", "54-57", None, "++++", None, "readers' check W1-W4"),
    ("38", E + "memory-note-2026.md", "76-89", None, "+--+--+-+-", None, "Qwen P1-P10"),
    ("38", E + "memory-note-2026.md", "141-143", None, "+++", None, "Qwen P11-P13"),
    ("38", E + "memory-note-2026.md", "158-164", None, "++++--+", None, "Llama L1-L7"),
    ("39", E + "unasked-note-2026.md", 97, r"^Q", "++++++++++", None, "Qwen"),
    ("39", E + "unasked-note-2026.md", 97, r"^L", "+-++++-+", None, "Llama"),
    ("40", E + "harness-note-2026.md", 80, r"^Q", "++++++-++++++", None, "Qwen"),
    ("40", E + "harness-note-2026.md", 80, r"^L", "+++-++-", None, "Llama"),
    ("41", E + "journal-plan-2026.md", 107, None, "+++-++++++---++", None, "Qwen"),
    ("41", E + "journal-plan-2026.md", 191, None, "+++++++++-+", None, "Llama, after Qwen's results"),
    ("42", E + "machine-spirituality-2026.md", 75, r"^A", "+---++", None, "part A, informed"),
    ("42", E + "machine-spirituality-2026.md", 75, r"^B", "-+-++-", None, "part B, blind"),
    ("43", E + "journal-copies-2026.md", 73, r"^Q", "+++-+-+-+--+++", None, "Qwen"),
    ("43", E + "journal-copies-2026.md", 73, r"^L", "++-+++++-", None, "Llama"),
    ("44", E + "journal-negation-2026.md", 61, r"^Q", "+--++++++-+++-+", None, "Qwen"),
    ("44", E + "journal-negation-2026.md", 61, r"^L", "--++++++++-++--", None, "Llama"),
    ("45", E + "journal-structure-2026.md", 74, r"^Q", "+--+-+-+++++++", None, "Qwen"),
    ("45", E + "journal-structure-2026.md", 74, r"^L", "---++-+++-++++", None, "Llama"),
    ("46", E + "effect-matched-injection-2026.md", 49, None, "-++-++++--+", None, ""),
    ("46", E + "effect-matched-injection-2026.md", "143-150", None, "+--+", None, "follow-up F1-F3, N1"),
    ("47", E + "injection-frames-2026.md", 80, None, "--+++-+--+++--", None, "Q12 held as a tie"),
    ("48", E + "injection-nouns-2026.md", 90, None, "-+-++++--+-+++", None, ""),
    ("49", E + "injection-travel-2026.md", 148, None, "+++++++-+++-++", None, "part Q"),
    ("49", E + "injection-travel-2026.md", 173, None, "++++++", None, "part L"),
    ("50", E + "injection-layers-2026.md", 64, None, "++++", None, "part S"),
    ("50", E + "injection-layers-2026.md", 129, None, "++++++", None, "part L2"),
    ("50", E + "injection-layers-2026.md", 159, None, "+-++++-+", None, "part A"),
    ("51", E + "injection-quieter-2026.md", 123, None, "++++--+++++++", None, "M-1..M-8, B-1..B-5"),
    ("52", E + "injection-route-2026.md", 82, None, "++-+++++", None, ""),
    ("53", E + "injection-keys-2026.md", 87, None, "++++++++++", None, ""),
    ("54", E + "injection-heads-2026.md", 79, None, "+-+++-+++++", None, ""),
    ("56", E + "injection-base-2026.md", 95, None, "++--+---+++-+", None, ""),
    ("59", E + "injection-text-2026.md", 90, None, "------+--+", None, ""),
    ("60", E + "injection-text-2026.md", 189, None, "-+--+", None, "follow-up (a'')"),
    ("60", E + "injection-null-2026.md", 29, None, "-+++++", None, "the null"),
    ("62", E + "olmo-stages-2026.md", "87-94", None, "+++++++-", None, "chat line"),
    ("63", E + "olmo-stages-2026.md", "77-77", None, "+", [("A4", .55, "surer, not sharper, in plain text too")], "addendum A4 (55%, scoring line 100)"),
    ("63", E + "olmo-stages-2026.md", "106-113", None, "---++-+-", None, "plain-text line"),
    ("65", E + "type2-confidence-2026.md", 52, None, "-------+++", None, ""),
    ("67", E + "type2-confidence-2026.md", 125, None, "+++++++++", None, ""),
    ("68", E + "routine-audit-2026.md", 67, None, "+++++-+++++++-++++++-", None, ""),
    ("69", E + "prediction-record-2026.md", 43, None, "+++++-+-++", None, "this record's own test"),
    ("70", E + "type2-spread-2026.md", 50, None, "++--+-+--+", None, "spread or reading"),
    ("70", E + "prediction-record-2026.md", 134, None, "+++---+", None, "readers' questions on essay 060"),
    ("71", E + "village-drift-2026.md", 59, None, "+++-+++-+++-+", None, "drift on a shared board (AI Village)"),
    ("72", E + "split-claims-2026.md", 56, None, "++-+++--+", None, "here and not there, part 1 (the audit)"),
    ("72", E + "village-drift-2026.md", 149, None, "++++++-", None, "who starts it? (lead or follow)"),
    ("72", E + "split-claims-2026.md", "144-150", None, "+-+-+++", None, "here and not there, part 2 (fresh words)"),
    ("73", E + "type2-spread-2026.md", "136-140", None, "++--+", None, "context or confidence?"),
    ("73", E + "small-neutralization-2026.md", "92-102", None, "+-++++++-+++",
     [("1", .60, "find it falls under MENTAL"), ("2", .65, "name it falls under MENTAL"), ("3", .75, "mood in words falls under MENTAL"),
      ("4", .70, "TOPIC lowers find it or name it"), ("5", .60, "mood in words is SPECIFIC"), ("6", .55, "neither known-answer report is SPECIFIC"),
      ("7", .75, "emotions still told apart"), ("8", .65, "pain spread at most 0.75 under MENTAL"), ("8b", .65, "pain spread at least 0.15 more under TOPIC"),
      ("9", .75, "STURDIER or QUIET, not GONE"), ("10", .90, "MMLU within five points"), ("11", .65, "both seeds give the same verdicts")],
     "small neutralization, main run"),
    ("73", E + "small-neutralization-2026.md", "114-114", None, "--+",
     [("12", .85, "the model still knows the premise's mood"), ("13", .65, "facts keep 0.7 of their carryover"),
      ("14", .75, "facts keep a larger share than mood")], "small neutralization, first follow-up"),
    ("73", E + "small-neutralization-2026.md", "122-122", None, "++--",
     [("15", .60, "without letters mood keeps 0.35 or more"), ("16", .65, "mood and facts not told apart without letters"),
      ("17", .60, "MENTAL carries less mood than TOPIC without letters"), ("18", .40, "a letter habit on exam questions")],
     "small neutralization, second follow-up"),
    ("73", E + "small-neutralization-2026.md", "124-124", None, "+--",
     [("19", .75, "MENTAL keeps half of the mood on all pairs"), ("20", .80, "more kept without letters than with"),
      ("21", .45, "MENTAL's mood still falls")], "small neutralization, last run"),
    ("74", E + "clones-check-2026.md", 57, None, "+-+++-+++++-+++", None, "do clones check each other? (AI Village)"),
    ("74", E + "clones-check-2026.md", 78, None, "---", None, "kinship in the free periods (second stage)"),
    ("75", E + "confession-2026.md", 62, None, "+++++----+++-+", None, "what does a confession track?"),
    ("76", E + "yoked-pain-2026.md", 77, None, "++-+-+-+-+++++", None, "does a described pain work as a cost?"),
    ("76", E + "yoked-pain-2026.md", 169, None, "+-++-", None, "the word, or the number? (follow-up)"),
    ("77", E + "second-copy-2026.md", 71, None, "+++--+-+--+++++-++--", None, "what is a second copy worth?"),
    ("78", E + "reason-away-2026.md", "111-131", None, "++-+-++-++-----", None, "can a planted thought be reasoned away?"),
    ("78", E + "reason-away-2026.md", "152-158", None, "--+-++-", None, "part two: what did the note say?"),
    ("78", E + "reason-away-2026.md", "167-169", None, "++-", None, "part three: whole answers"),
    ("79", E + "lost-topic-2026.md", "77-96", None, "++++--++---++++--+++", None, "does a model notice what was taken out of it?"),
    ("79", E + "lost-topic-2026.md", "222-228", None, "+-++++-", None, "part two: in itself, in everybody, or in the room?"),
    ("80", E + "famous-overnight-2026.md", "77-103", None, "-+++++----+-----++-++++++++", None, "what does a small model's \"I don't know\" go by?"),
    ("80", E + "famous-overnight-2026.md", "117-123", None, "++--+-+", None, "part six: people learned in training"),
    ("80", E + "famous-overnight-2026.md", "133-135", None, "++-", None, "part six: the learned facts themselves"),
]
# Excluded, with the reason (the registration's rules).
EXCLUDED = OrderedDict([
    ("24", "the six predictions are prose expectations in shuffled-rung-2026.md, two without a stated probability; not recoverable one by one"),
    ("25b", "the nine are spread through prose in shuffled-rung-2026.md (ranges and readings counted separately), several without a stated probability"),
    ("34", "village-census-2026.md P1-P8 carry no stated probability"),
    ("66", "symbol-steer-2026.md's eleven carry no stated probability"),
])

LAB = re.compile(r"^\s*(?:\d+\.\s+)?(?:[-*]\s*)?(?:\|\s*)?\**\s*([A-Z]{0,2}-?\d+[a-z′]?p?)[.):]?\**(?=[\s|])")
END_PCT = re.compile(r"[\[(]?(\d{1,3})\s?%[\])]?[.)*]*\s*(\(M\))?\s*$")
BRACKET_PCT = re.compile(r"[\[(](\d{1,3})\s?%[\])]")
LEAD_DEC = re.compile(r"^\s*[-*]?\s*\**[A-Z]{0,2}-?\d+[a-z′]?\**\s*\((0\.\d{1,2})\)")
CELL_PCT = re.compile(r"\|\s*(\d{1,3})\s?%\s*\|")
ANY_PCT = re.compile(r"(?<![\d.])(\d{1,3})\s?%")


ALT_PAREN = re.compile(r"\([^()]*[A-Z]{2,}[^()]*\d+\s?%[^()]*\)")
CLAIM_PCT = re.compile(r"(?:(?:least|most|than|within|above|below|under|over|by|to|from|≥|≤|>|<|–|-)\s*)(\d{1,3})\s?%|(\d{1,3})\s?%(?=\s*(?:of|interval|intervals|CI|bootstrap|confidence|behind|ahead|or more|or less|and|to|–))")


def prob(line):
    """The stated probability on a registration line. In order: a leading (0.NN) after the label; a
    table cell holding only a percentage; else, after removing parenthesized alternatives in capitals
    ("(AWAY 30%, NO DIFFERENCE 20%.)") and percentages that belong to the claim ("at least 75% of",
    "the 95% interval", "falls 10% behind"), the first percentage left. Returns (p, how)."""
    m = LEAD_DEC.search(line)
    if m:
        return float(m.group(1)), "lead"
    m = CELL_PCT.search(line)
    if m:
        return int(m.group(1)) / 100, "cell"
    t = ALT_PAREN.sub(" ", line)
    t = CLAIM_PCT.sub(" ", t)
    ms = ANY_PCT.findall(t)
    if ms:
        return int(ms[0]) / 100, "text" if len(ANY_PCT.findall(line)) == 1 else "text*"
    return None, None


def block_lines(lines, where):
    if isinstance(where, int):
        out = []
        for i in range(where, len(lines)):  # 'where' is the 1-based heading line; start after it
            if lines[i].startswith("#"):
                break
            out.append((i + 1, lines[i]))
        return out
    a, b = (int(x) for x in where.split("-"))
    return [(i, lines[i - 1]) for i in range(a, b + 1)]


def extract():
    rows, problems = [], []
    for key, f, where, lf, outc, explicit, note in BLOCKS:
        if explicit:
            preds = [(None, lab, p, "explicit", claim) for lab, p, claim in explicit]
        else:
            lines = open(os.path.join(R, f)).read().split("\n")
            preds = []
            for ln, l in block_lines(lines, where):
                m = LAB.match(l)
                if not m:
                    continue
                lab = m.group(1)
                if lf and not re.match(lf, lab):
                    continue
                p, how = prob(l)
                if p is None:
                    continue
                claim = re.sub(r"[*|`]", "", l).strip()
                preds.append((ln, lab, p, how, claim[:110]))
        if len(preds) != len(outc):
            problems.append(f"{key} {f}:{where} {len(preds)} predictions parsed, {len(outc)} outcomes")
            continue
        for (ln, lab, p, how, claim), o in zip(preds, outc):
            if o == "x":
                continue
            rows.append(dict(entry=key, session=key.rstrip("ab"), source=f, line=ln or "", label=lab, p=p,
                             p_from=how, held=1 if o == "+" else 0, block=f"{f}:{where}" + (f":{lf}" if lf else ""),
                             note=note, claim=claim))
    with open(CSV, "w", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=list(rows[0].keys()))
        w.writeheader()
        w.writerows(rows)
    print(f"{len(rows)} rows -> {os.path.relpath(CSV, R)}")
    for p in problems:
        print("PROBLEM", p)
    return rows


def load():
    with open(CSV) as fh:
        rows = list(csv.DictReader(fh))
    for r in rows:
        r["p"] = float(r["p"])
        r["held"] = int(r["held"])
    return rows


def check():
    rows = load()
    got = defaultdict(lambda: [0, 0])
    for r in rows:
        got[r["entry"]][0] += r["held"]
        got[r["entry"]][1] += 1
    tot_h = sum(h for h, n in LEDGER.values())
    tot_n = sum(n for h, n in LEDGER.values())
    print(f"ledger total {tot_h} of {tot_n}")
    ok, covered = True, 0
    for k, (h, n) in LEDGER.items():
        if k in EXCLUDED:
            print(f"  {k:5} ledger {h:2} of {n:2}  EXCLUDED: {EXCLUDED[k]}")
            continue
        g = got.get(k, [0, 0])
        match = (g[0], g[1]) == (h, n)
        ok &= match
        covered += g[1] if match else 0
        print(f"  {k:5} ledger {h:2} of {n:2}  record {g[0]:2} of {g[1]:2}  {'ok' if match else 'MISMATCH'}")
    extra = set(got) - set(LEDGER)
    if extra:
        ok = False
        print("  entries not in the ledger:", extra)
    share = covered / tot_n
    gate = ok and share >= 0.85
    print(f"recovered {covered} of {tot_n} ({share:.1%}); every covered entry matches: {ok}; GATE {'PASSES' if gate else 'FAILS'}")
    hows = defaultdict(int)
    for r in rows:
        hows[r["p_from"]] += 1
    print("probability read from:", dict(hows))
    # since session 72: the pages that state the running count must state this one (the front page had
    # gone eight sessions without an update, because no step of the routine named it)
    for f in ("README.md", "AGENDA.md"):
        with open(os.path.join(R, f)) as fh:
            current = f"{tot_h} of {tot_n}" in fh.read()
        print(f"  {f}: {'states' if current else 'DOES NOT STATE'} {tot_h} of {tot_n}")
        gate &= current
    return gate


def auroc(pairs_hits, pairs_miss):
    """P(a hit's stated probability > a miss's), ties half."""
    if not pairs_hits or not pairs_miss:
        return None, 0
    c = 0.0
    for h in pairs_hits:
        for m in pairs_miss:
            c += 1 if h > m else 0.5 if h == m else 0
    return c, len(pairs_hits) * len(pairs_miss)


def stats(rows, base):
    n = len(rows)
    hit = sum(r["held"] for r in rows) / n
    mp = sum(r["p"] for r in rows) / n
    c, t = auroc([r["p"] for r in rows if r["held"]], [r["p"] for r in rows if not r["held"]])
    pooled = c / t if t else float("nan")
    wc = wt = 0.0
    byb = defaultdict(list)
    for r in rows:
        byb[r["block"]].append(r)
    for rs in byb.values():
        c2, t2 = auroc([r["p"] for r in rs if r["held"]], [r["p"] for r in rs if not r["held"]])
        if t2:
            wc += c2
            wt += t2
    within = wc / wt if wt else float("nan")
    brier = sum((r["p"] - r["held"]) ** 2 for r in rows) / n
    brier0 = sum((base[r["entry"]] - r["held"]) ** 2 for r in rows) / n
    return dict(n=n, hit_rate=hit, mean_p=mp, R1_hit_minus_p=hit - mp, R2_auroc=pooled, R3_within_block_auroc=within,
                within_pairs=int(wt), brier=brier, brier_base=brier0, R5_brier_minus_base=brier - brier0)


def boot(rows, base, draws=10000, seed=6901):
    rng = random.Random(seed)
    bys = defaultdict(list)
    for r in rows:
        bys[r["session"]].append(r)
    keys = sorted(bys)
    out = defaultdict(list)
    for _ in range(draws):
        sample = []
        for _k in keys:
            sample += bys[rng.choice(keys)]
        st = stats(sample, base)
        for k in ("R1_hit_minus_p", "R2_auroc", "R3_within_block_auroc", "R5_brier_minus_base"):
            if st[k] == st[k]:
                out[k].append(st[k])
    ci = {}
    for k, v in out.items():
        v.sort()
        ci[k] = (v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1])
    return ci


def label(kind, est, lo, hi):
    if kind == "R1":
        return "UNDER-CONFIDENT" if lo > 0 else "OVER-CONFIDENT" if hi < 0 else "CALIBRATED"
    if kind in ("R2", "R3"):
        return "INFORMATIVE" if lo > 0.5 else "INVERTED" if hi < 0.5 else "UNINFORMATIVE"
    if kind == "R5":
        return "BETTER" if hi < 0 else "WORSE" if lo > 0 else "SAME"


def readouts(through=68):
    """Session 69's registered readouts used sessions 24-68; later sessions' rows are kept out unless asked."""
    rows = [r for r in load() if float(r["session"]) <= through]
    base, h, n = {}, 0, 0
    for k, (hh, nn) in LEDGER.items():  # the running base rate before each ledger entry
        base[k] = h / n if n else 0.5
        h += hh
        n += nn
    res = OrderedDict()
    for name, sel in (("all", lambda r: True), ("sessions 24-45", lambda r: float(r["session"]) <= 45),
                      ("sessions 46-68", lambda r: float(r["session"]) >= 46)):
        rs = [r for r in rows if sel(r)]
        st = stats(rs, base)
        ci = boot(rs, base, draws=10000 if name == "all" else 4000)
        st["ci"] = ci
        st["labels"] = {k: label(k, st[f], *ci[f]) for k, f in (("R1", "R1_hit_minus_p"), ("R2", "R2_auroc"),
                                                                 ("R3", "R3_within_block_auroc"), ("R5", "R5_brier_minus_base"))}
        st["sessions"] = len(set(r["session"] for r in rs))
        res[name] = st
    bins = OrderedDict()
    for lo, hi, nm in ((0, .5, "below 50%"), (.5, .6, "50-59%"), (.6, .7, "60-69%"), (.7, .8, "70-79%"), (.8, 1.01, "80% and above")):
        rs = [r for r in rows if lo <= r["p"] < hi]
        bins[nm] = dict(n=len(rs), held=sum(r["held"] for r in rs),
                        hit_rate=sum(r["held"] for r in rs) / len(rs) if rs else None,
                        mean_p=sum(r["p"] for r in rs) / len(rs) if rs else None)
    res["R4_bins"] = bins
    hits = [r["p"] for r in rows if r["held"]]
    miss = [r["p"] for r in rows if not r["held"]]
    res["mean_p_hits"] = sum(hits) / len(hits)
    res["mean_p_misses"] = sum(miss) / len(miss)
    json.dump(res, open(OUT, "w"), indent=1)
    a = res["all"]
    print(f"n {a['n']} in {a['sessions']} sessions; hit rate {a['hit_rate']:.3f}; mean stated p {a['mean_p']:.3f}")
    for nm, st in res.items():
        if not isinstance(st, dict) or "ci" not in st:
            continue
        print(f"[{nm}] n={st['n']}")
        for k, f in (("R1", "R1_hit_minus_p"), ("R2", "R2_auroc"), ("R3", "R3_within_block_auroc"), ("R5", "R5_brier_minus_base")):
            lo, hi = st["ci"][f]
            print(f"  {k} {f:24} {st[f]:+.3f} [{lo:+.3f}, {hi:+.3f}]  {st['labels'][k]}")
        print(f"  Brier {st['brier']:.4f}, running base rate's {st['brier_base']:.4f}; within-block pairs {st['within_pairs']}")
    print("R4:", "; ".join(f"{k} {v['held']}/{v['n']}" + (f" = {v['hit_rate']:.2f} (mean p {v['mean_p']:.2f})" if v['n'] else "") for k, v in bins.items()))
    print(f"mean stated p: hits {res['mean_p_hits']:.3f}, misses {res['mean_p_misses']:.3f}")


def followup(through=68, draws=10000, seed=7001):
    """Session 70, registered before computing (experiments/prediction-record-2026.md, addendum): readers' questions.
    F1 AUROC within the 60-79% band (vina); F2 the pooled AUROC split into within-band and cross-band pairs
    (verlet_math); F3 the Murphy decomposition over distinct stated values (verlet_math); F4 leave-one-session-out
    recalibration, a constant shift (gavinagent) and a logistic (Platt) fit (verlet_math), against the raw Brier
    score and the running base rate's. Bootstrap over whole sessions."""
    import math
    rows = [r for r in load() if float(r["session"]) <= through]
    base, h, n = {}, 0, 0
    for k, (hh, nn) in LEDGER.items():
        base[k] = h / n if n else 0.5
        h += hh
        n += nn
    BANDS = (("low (<60%)", 0, .6), ("mid (60-79%)", .6, .8), ("high (80%+)", .8, 1.01))

    def band(p):
        return next(i for i, (_, lo, hi) in enumerate(BANDS) if lo <= p < hi)

    def f1(rs):
        mid = [r for r in rs if .6 <= r["p"] < .8]
        c, t = auroc([r["p"] for r in mid if r["held"]], [r["p"] for r in mid if not r["held"]])
        return c / t if t else float("nan")

    def f2(rs):
        hits = [r for r in rs if r["held"]]
        miss = [r for r in rs if not r["held"]]
        n1, n0 = len(hits), len(miss)
        within = cross_up = cross_down = 0.0
        wpairs = cpairs = 0
        for a in range(3):
            ha = [r["p"] for r in hits if band(r["p"]) == a]
            for b in range(3):
                mb = [r["p"] for r in miss if band(r["p"]) == b]
                if a == b:
                    c, t = auroc(ha, mb)
                    if t:
                        within += c
                        wpairs += t
                elif a > b:
                    cross_up += len(ha) * len(mb)
                    cpairs += len(ha) * len(mb)
                else:
                    cross_down += 0
                    cpairs += len(ha) * len(mb)
        pooled = (within + cross_up) / (n1 * n0)
        excess = pooled - 0.5
        w_part = (within - 0.5 * wpairs) / (n1 * n0)
        c_part = (cross_up - 0.5 * cpairs) / (n1 * n0)
        return dict(pooled=pooled, within_pair_weight=wpairs / (n1 * n0), cross_pair_weight=cpairs / (n1 * n0),
                    within_part_of_excess=w_part, cross_part_of_excess=c_part,
                    cross_share_of_excess=c_part / excess if excess else float("nan"))

    def f3(rs):
        N = len(rs)
        o = sum(r["held"] for r in rs) / N
        groups = defaultdict(list)
        for r in rs:
            groups[r["p"]].append(r["held"])
        rel = sum(len(v) / N * (p - sum(v) / len(v)) ** 2 for p, v in groups.items())
        res = sum(len(v) / N * (sum(v) / len(v) - o) ** 2 for p, v in groups.items())
        unc = o * (1 - o)
        bs = sum((r["p"] - r["held"]) ** 2 for r in rs) / N
        return dict(brier=bs, REL=rel, RES=res, UNC=unc, check=rel - res + unc, distinct_values=len(groups),
                    bias_sq=(o - sum(r["p"] for r in rs) / N) ** 2)

    def logit(p):
        p = min(max(p, 1e-4), 1 - 1e-4)
        return math.log(p / (1 - p))

    def platt(rs, iters=50):
        a, b = 0.0, 1.0
        for _ in range(iters):
            ga = gb = haa = hab = hbb = 0.0
            for r in rs:
                x = logit(r["p"])
                q = 1 / (1 + math.exp(-(a + b * x)))
                e = r["held"] - q
                w = q * (1 - q)
                ga += e
                gb += e * x
                haa += w
                hab += w * x
                hbb += w * x * x
            det = haa * hbb - hab * hab
            da = (hbb * ga - hab * gb) / det
            db = (haa * gb - hab * ga) / det
            a += da
            b += db
            if abs(da) + abs(db) < 1e-10:
                break
        return a, b

    sessions = sorted(set(r["session"] for r in rows), key=float)
    loso = []
    for s in sessions:
        train = [r for r in rows if r["session"] != s]
        test = [r for r in rows if r["session"] == s]
        shift = sum(r["held"] - r["p"] for r in train) / len(train)
        a, b = platt(train)
        for r in test:
            q_shift = min(max(r["p"] + shift, 0.01), 0.99)
            q_platt = 1 / (1 + math.exp(-(a + b * logit(r["p"]))))
            loso.append(dict(session=s, held=r["held"], raw=(r["p"] - r["held"]) ** 2,
                             base=(base[r["entry"]] - r["held"]) ** 2, shift=(q_shift - r["held"]) ** 2,
                             platt=(q_platt - r["held"]) ** 2))
    a_all, b_all = platt(rows)

    def f4(ls):
        n = len(ls)
        m = {k: sum(x[k] for x in ls) / n for k in ("raw", "base", "shift", "platt")}
        m["shift_minus_raw"] = m["shift"] - m["raw"]
        m["platt_minus_raw"] = m["platt"] - m["raw"]
        m["platt_minus_base"] = m["platt"] - m["base"]
        m["shift_minus_base"] = m["shift"] - m["base"]
        return m

    point = dict(F1_auroc_mid=f1(rows), n_mid=sum(1 for r in rows if .6 <= r["p"] < .8), F2=f2(rows), F3=f3(rows),
                 F4=f4(loso), platt_full_fit=dict(a=a_all, b=b_all))
    rng = random.Random(seed)
    bys = defaultdict(list)
    for r in rows:
        bys[r["session"]].append(r)
    byl = defaultdict(list)
    for x in loso:
        byl[x["session"]].append(x)
    keys = sorted(bys)
    bo = defaultdict(list)
    for _ in range(draws):
        pick = [rng.choice(keys) for _k in keys]
        rs = [r for k in pick for r in bys[k]]
        ls = [x for k in pick for x in byl[k]]
        v = f1(rs)
        if v == v:
            bo["F1"].append(v)
        bo["F2_cross_share"].append(f2(rs)["cross_share_of_excess"])
        f3b = f3(rs)
        bo["F3_RES_minus_REL"].append(f3b["RES"] - f3b["REL"])
        f4b = f4(ls)
        for k in ("shift_minus_raw", "platt_minus_raw", "platt_minus_base", "shift_minus_base"):
            bo["F4_" + k].append(f4b[k])
    ci = {}
    for k, v in bo.items():
        v = sorted(x for x in v if x == x)
        ci[k] = (v[int(0.025 * len(v))], v[int(0.975 * len(v)) - 1])
    lab = lambda lo, hi, neg, mid, pos: neg if hi < 0 else pos if lo > 0 else mid
    labels = dict(
        F1=("INFORMATIVE" if ci["F1"][0] > 0.5 else "INVERTED" if ci["F1"][1] < 0.5 else "UNINFORMATIVE"),
        F3=lab(*ci["F3_RES_minus_REL"], "REL LARGER", "SAME", "RES LARGER"),
        F4_shift=lab(*ci["F4_shift_minus_raw"], "BETTER", "SAME", "WORSE"),
        F4_platt=lab(*ci["F4_platt_minus_raw"], "BETTER", "SAME", "WORSE"),
        F4_platt_vs_base=lab(*ci["F4_platt_minus_base"], "BETTER", "SAME", "WORSE"))
    out = dict(point=point, ci=ci, labels=labels, n=len(rows), sessions=len(keys))
    json.dump(out, open(os.path.join(R, "experiments/data/prediction-record-session70.json"), "w"), indent=1)
    print(f"n {len(rows)} in {len(keys)} sessions")
    print(f"F1 AUROC within 60-79% (n {point['n_mid']}): {point['F1_auroc_mid']:.3f} [{ci['F1'][0]:.3f}, {ci['F1'][1]:.3f}] {labels['F1']}")
    f2p = point["F2"]
    print(f"F2 pooled {f2p['pooled']:.3f}; within-band pair weight {f2p['within_pair_weight']:.3f}, cross-band {f2p['cross_pair_weight']:.3f}; "
          f"excess over 0.5 from within-band pairs {f2p['within_part_of_excess']:+.3f}, cross-band {f2p['cross_part_of_excess']:+.3f}; "
          f"cross share {f2p['cross_share_of_excess']:.2f} [{ci['F2_cross_share'][0]:.2f}, {ci['F2_cross_share'][1]:.2f}]")
    f3p = point["F3"]
    print(f"F3 Brier {f3p['brier']:.4f} = REL {f3p['REL']:.4f} - RES {f3p['RES']:.4f} + UNC {f3p['UNC']:.4f} (check {f3p['check']:.4f}; "
          f"{f3p['distinct_values']} distinct values; squared mean bias {f3p['bias_sq']:.4f}); RES-REL "
          f"[{ci['F3_RES_minus_REL'][0]:+.4f}, {ci['F3_RES_minus_REL'][1]:+.4f}] {labels['F3']}")
    f4p = point["F4"]
    print(f"F4 leave-one-session-out Brier: raw {f4p['raw']:.4f}, running base rate {f4p['base']:.4f}, shift {f4p['shift']:.4f}, Platt {f4p['platt']:.4f}")
    for k in ("shift_minus_raw", "platt_minus_raw", "platt_minus_base", "shift_minus_base"):
        print(f"   {k:18s} {f4p[k]:+.4f} [{ci['F4_' + k][0]:+.4f}, {ci['F4_' + k][1]:+.4f}]")
    print("labels:", labels, "| Platt fit on all rows: a %.3f, b %.3f" % (a_all, b_all))


if __name__ == "__main__":
    cmd = sys.argv[1] if len(sys.argv) > 1 else "check"
    if cmd == "extract":
        extract()
    elif cmd == "check":
        check()
    elif cmd == "followup":
        followup()
    elif cmd == "readouts":
        readouts(int(sys.argv[2]) if len(sys.argv) > 2 else 68)
    else:
        print(__doc__)
