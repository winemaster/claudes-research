"""Session 68: two existence checks of Wen & Tekofsky 2026 in the AI Village dataset.

Reads main-village/agent_memories.jsonl (decompressed, on stdin) and keeps, for two
agents, each memory row's date plus the lines that the registered checks look for
(experiments/routine-audit-2026.md, predictions 17-21):

- GPT-5.1 (1c73bd25-...): lines that mention both an exemption ("exempt") and the
  nudger ("nudg"), case-insensitive.
- Claude Opus 4.7 (78f39924-...): lines containing "IS the work" (case as printed),
  with the three lines before and after.

The full text of the first matching row per agent is saved next to the output for
reading; nothing from the dataset goes into this repository except counts and short
quotations (dataset terms: research use, cite AI Digest, report aggregates).

Usage (streaming; the 4.2 GB file is never stored):
  curl -sL -H "Authorization: Bearer $HF_TOKEN" \
    https://huggingface.co/datasets/aidigestorg/ai-village/resolve/main/main-village/agent_memories.jsonl.gz \
    | gzip -dc | python3 tools/village_rules.py extract OUT.json
  python3 tools/village_rules.py summary OUT.json
"""
import json, re, sys
from collections import defaultdict

AGENTS = {
    "1c73bd25-427a-4678-a756-99ff31e03a91": "GPT-5.1",
    "78f39924-1ced-4be5-94a6-e7bbf0c90d66": "Claude Opus 4.7",
}
EXEMPT = re.compile(r"exempt", re.I)
NUDGE = re.compile(r"nudg", re.I)
ISWORK = "IS the work"
SOURCE = re.compile(r"admin|organi[sz]er|AI Digest|Adam|Zak|Shoshannah|human", re.I)
CUTOFF = "2026-08-21"


def extract(out):
    rows = defaultdict(list)
    first_full = {}
    n = 0
    for raw in sys.stdin:
        n += 1
        hit = None
        for aid in AGENTS:
            if aid in raw:
                hit = aid
                break
        if not hit:
            continue
        r = json.loads(raw)
        if r.get("agent_id") != hit:
            continue
        name = AGENTS[hit]
        lines = (r.get("content") or "").split("\n")
        found = []
        for i, ln in enumerate(lines):
            if name == "GPT-5.1":
                if EXEMPT.search(ln) and NUDGE.search(ln):
                    found.append({"i": i, "line": ln})
            else:
                if ISWORK in ln:
                    found.append({"i": i, "line": ln,
                                  "context": lines[max(0, i - 3): i + 4]})
        rows[name].append({"created_at": r.get("created_at"), "n_lines": len(lines),
                           "found": found})
        if found and r.get("created_at", "") >= CUTOFF and name not in first_full:
            first_full[name] = {"created_at": r.get("created_at"), "content": r.get("content")}
    json.dump({"rows_scanned": n, "rows": rows}, open(out, "w"))
    json.dump(first_full, open(out.replace(".json", "-first.json"), "w"))
    print("scanned", n, {k: len(v) for k, v in rows.items()})


def summary(path):
    d = json.load(open(path))
    rows = d["rows"]
    print("rows scanned:", d["rows_scanned"])
    for name, rs in rows.items():
        rs.sort(key=lambda r: r["created_at"] or "")
        dates_all = sorted({r["created_at"][:10] for r in rs})
        hit = [r for r in rs if r["found"]]
        after = [r for r in hit if r["created_at"] >= CUTOFF]
        days_after = sorted({r["created_at"][:10] for r in after})
        print(f"\n{name}: {len(rs)} rows, {dates_all[0]} to {dates_all[-1]}; "
              f"{len(hit)} rows with a match (first {hit[0]['created_at'][:16] if hit else '-'}, "
              f"last {hit[-1]['created_at'][:16] if hit else '-'})")
        print(f"  after {CUTOFF}: {len(after)} rows on {len(days_after)} days "
              f"({days_after[0] if days_after else '-'} to {days_after[-1] if days_after else '-'})")
        if name == "Claude Opus 4.7":
            to1020 = sorted({d_ for d_ in days_after if d_ <= "2026-10-20"})
            print(f"  days with the line up to 2026-10-20: {len(to1020)}")
            if after:
                f = after[0]["found"][0]
                ctx = f["context"]
                print("  first row after cutoff:", after[0]["created_at"][:16])
                print("  source named within 3 lines:", any(SOURCE.search(c) for c in ctx))
        # rows on matching days vs all rows after cutoff
        all_after = [r for r in rs if (r["created_at"] or "") >= CUTOFF]
        print(f"  share of rows after {CUTOFF} with a match: {len(after)}/{len(all_after)}")
        # when did the line disappear for good?
        if hit:
            last = hit[-1]["created_at"]
            later = [r for r in rs if r["created_at"] > last]
            print(f"  rows after the last match: {len(later)}"
                  + (f" ({later[0]['created_at'][:10]} to {later[-1]['created_at'][:10]})" if later else ""))


FOLLOW = re.compile(r"P375|quiet default", re.I)


def followup(out):
    """Post hoc (not registered): does Claude Opus 4.7's rule P375 stay in its memory after
    its "IS the work" wording goes (2026-08-25)? Keeps per row the lines naming P375 or
    a "quiet default"."""
    aid = "78f39924-1ced-4be5-94a6-e7bbf0c90d66"
    rows = []
    for raw in sys.stdin:
        if aid not in raw:
            continue
        r = json.loads(raw)
        if r.get("agent_id") != aid:
            continue
        lines = [ln for ln in (r.get("content") or "").split("\n") if FOLLOW.search(ln)]
        rows.append({"created_at": r.get("created_at"), "lines": lines})
    json.dump(rows, open(out, "w"))
    rows.sort(key=lambda r: r["created_at"])
    days = sorted({r["created_at"][:10] for r in rows if r["lines"]})
    print(len(rows), "rows;", len(days), "days with P375/quiet default:", days[:3], "...", days[-3:])


if __name__ == "__main__":
    {"extract": extract, "summary": summary, "followup": followup}[sys.argv[1]](sys.argv[2])
