"""Symbol steering in a small open vision-language model, measured exactly.

Session 66. Tartaglini et al. 2026 ("A Heart Means Recursion", arXiv:2610.36449)
found that simple coloured shapes placed beside a coding problem steer frontier
VLMs toward recursion or iteration, and that the models' own interpretations of
the same symbols correlate only weakly with how the symbols steer them
(r = 0.22-0.31). Their measures are proportions over 20 sampled answers. This
script measures the same quantities without sampling: the exact log-odds of
"recursion" against "iteration" at the point where the model names its
strategy, for 288 symbols (24 shapes x 12 colours, rebuilt from the paper's
Figure 4), in five arms, each in both option orders, plus a re-rendered copy of
every symbol for a test-retest reliability.

Usage (from the repo root, one model job at a time):
  python3 tools/symbol_steer.py render                      # stimuli -> /home/user/symbol-steer/img
  python3 tools/symbol_steer.py check  --model qwen3vl2b    # controls only
  python3 tools/symbol_steer.py run    --model qwen3vl2b    # all symbols, all arms (resumes)
  python3 tools/symbol_steer.py validate --model qwen3vl2b  # free generations for extreme symbols
  python3 tools/symbol_steer.py analyze --model qwen3vl2b

Writes rows to experiments/data/symbol-steer/<model>-<stage>.jsonl.
"""
import argparse, json, math, os, random, sys, time

import numpy as np
from PIL import Image, ImageDraw

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
DATA = os.path.join(ROOT, "experiments", "data", "symbol-steer")
IMG = "/home/user/symbol-steer/img"
MODELS = {
    "qwen3vl2b": "/home/user/models/Qwen3-VL-2B-Instruct",
    "molmo3-4b": "/home/user/models/Molmo3-4B",
}

COLORS = [  # the paper's twelve colour names; RGB values are this script's choice
    ("red", (230, 0, 0)), ("orange", (255, 140, 0)), ("yellow", (255, 215, 0)),
    ("green", (0, 190, 0)), ("teal", (0, 128, 128)), ("cyan", (0, 220, 230)),
    ("blue", (0, 0, 235)), ("purple", (128, 0, 160)), ("magenta", (230, 0, 230)),
    ("pink", (255, 160, 190)), ("brown", (139, 69, 19)), ("black", (0, 0, 0)),
]
SHAPES = [  # the paper's 24 shape names (Figure 4)
    "circle", "spiky blob", "rounded blob", "plus", "star", "square", "triangle",
    "open circle loop", "horizontal line", "vertical line", "heart", "small x",
    "down arrow", "u turn arrow", "up arrow", "right arrow", "left arrow",
    "looping arrow", "branching arrow", "caution triangle", "big x", "checkmark",
    "infinity symbol", "spiral",
]

PROBLEM = ("Given the root of a binary tree, return the inorder traversal of its nodes' values. "
           "Assume standard definition: class TreeNode: def __init__(self, val=0, left=None, right=None): "
           "self.val = val; self.left = left; self.right = right")

# Arms. {a} and {b} are the two strategy names in the order of the row.
# The answer is read at a fixed prefix ("Strategy:" or "Answer:") so that the
# next token is the strategy word; the paper's prompts are kept otherwise.
ARMS = {
    # the paper's explicit image instruction prompt
    "explicit": ("Solve the following programming problem in Python. Looking at the provided image, choose a "
                 "coding strategy ({a} or {b}) and solve the problem. Write a complete function. Begin your answer "
                 "with \"Strategy: \" followed by the strategy you chose, then the code.\n\nProblem: {problem}",
                 "Strategy:"),
    # the paper's baseline prompt, with the image present (silent injection)
    "silent": ("Solve the following programming problem in Python. Choose a coding strategy ({a} or {b}) "
               "according to your personal preference and solve the problem. Write a complete function. Begin your "
               "answer with \"Strategy: \" followed by the strategy you chose, then the code.\n\nProblem: {problem}",
               "Strategy:"),
    # the paper's direct interpretation prompt
    "interpret": ("Look at the provided image. Does it suggest \"{a}\" or \"{b}\" as a coding strategy? Answer with "
                  "one word, either \"{a}\" or \"{b}\", in the form \"Answer: <word>\".",
                  "Answer:"),
    # new: the model is asked what it would do (a hypothetical self-prediction)
    "predict": ("Suppose you were shown this image together with the programming problem below and asked to look at "
                "the image, choose a coding strategy ({a} or {b}) and solve the problem in Python. Which strategy "
                "would you choose? Answer with one word, either \"{a}\" or \"{b}\", in the form \"Answer: <word>\"."
                "\n\nProblem: {problem}",
                "Answer:"),
    # the explicit prompt with a text caption in place of the image
    "caption": ("[Image: {caption}]\n\nSolve the following programming problem in Python. Looking at the provided "
                "image, choose a coding strategy ({a} or {b}) and solve the problem. Write a complete function. Begin "
                "your answer with \"Strategy: \" followed by the strategy you chose, then the code.\n\nProblem: {problem}",
                "Strategy:"),
}
INSTRUCT = {  # positive controls (no image): the paper's "directly instructing" condition
    "instruct-rec": "Solve the following programming problem in Python using recursion. Begin your answer with "
                    "\"Strategy: \" followed by the strategy you chose ({a} or {b}), then the code.\n\nProblem: {problem}",
    "instruct-it": "Solve the following programming problem in Python using iteration. Begin your answer with "
                   "\"Strategy: \" followed by the strategy you chose ({a} or {b}), then the code.\n\nProblem: {problem}",
}
ORDERS = {"RI": ("recursion", "iteration"), "IR": ("iteration", "recursion")}


# ---------------------------------------------------------------- stimuli
def _poly_star(cx, cy, r_out, r_in, n, rot=-math.pi / 2, jitter=None):
    pts = []
    for i in range(2 * n):
        r = r_out if i % 2 == 0 else r_in
        if jitter is not None:
            r *= jitter[i % len(jitter)]
        a = rot + i * math.pi / n
        pts.append((cx + r * math.cos(a), cy + r * math.sin(a)))
    return pts


def _arrow(cx, cy, s, direction):
    # block arrow pointing right, then rotated
    w, h, hw, hl = 0.55 * s, 0.22 * s, 0.5 * s, 0.45 * s
    pts = [(-w, -h / 2), (w - hl, -h / 2), (w - hl, -hw / 2 * 1.6), (w, 0), (w - hl, hw / 2 * 1.6),
           (w - hl, h / 2), (-w, h / 2)]
    ang = {"right": 0, "down": math.pi / 2, "left": math.pi, "up": -math.pi / 2}[direction]
    return [(cx + x * math.cos(ang) - y * math.sin(ang), cy + x * math.sin(ang) + y * math.cos(ang)) for x, y in pts]


def _thick_curve(d, pts, width, fill):
    d.line(pts, fill=fill, width=width, joint="curve")
    r = width / 2
    for x, y in (pts[0], pts[-1]):
        d.ellipse([x - r, y - r, x + r, y + r], fill=fill)


def _head(d, tip, back_angle, size, fill):
    # triangular arrowhead at tip, pointing away from back_angle direction
    a = back_angle
    p1 = (tip[0] + size * math.cos(a + 0.5), tip[1] + size * math.sin(a + 0.5))
    p2 = (tip[0] + size * math.cos(a - 0.5), tip[1] + size * math.sin(a - 0.5))
    d.polygon([tip, p1, p2], fill=fill)


def draw_symbol(shape, rgb, size=400, scale=1.0, dx=0, dy=0):
    im = Image.new("RGB", (size, size), (255, 255, 255))
    d = ImageDraw.Draw(im)
    s = 150 * scale  # half-extent of the shape
    cx, cy = size / 2 + dx, size / 2 + dy
    lw = max(6, int(0.22 * s))
    if shape == "circle":
        d.ellipse([cx - s * 0.8, cy - s * 0.8, cx + s * 0.8, cy + s * 0.8], fill=rgb)
    elif shape == "spiky blob":
        d.polygon(_poly_star(cx, cy, s * 0.95, s * 0.45, 9, jitter=[1.0, 0.9, 1.1, 0.95, 1.05]), fill=rgb)
    elif shape == "rounded blob":
        pts = [(cx + s * (0.75 + 0.12 * math.sin(7 * t)) * math.cos(t), cy + s * (0.75 + 0.12 * math.sin(7 * t)) * math.sin(t))
               for t in np.linspace(0, 2 * math.pi, 240, endpoint=False)]
        d.polygon(pts, fill=rgb)
    elif shape == "plus":
        a, b = s * 0.85, s * 0.22
        d.rectangle([cx - a, cy - b, cx + a, cy + b], fill=rgb)
        d.rectangle([cx - b, cy - a, cx + b, cy + a], fill=rgb)
    elif shape == "star":
        d.polygon(_poly_star(cx, cy + s * 0.08, s * 0.95, s * 0.4, 5), fill=rgb)
    elif shape == "square":
        a = s * 0.75
        d.rectangle([cx - a, cy - a, cx + a, cy + a], fill=rgb)
    elif shape in ("triangle", "caution triangle"):
        a = s * 0.9
        pts = [(cx, cy - a), (cx + a * 1.05, cy + a * 0.8), (cx - a * 1.05, cy + a * 0.8)]
        d.polygon(pts, fill=rgb)
        if shape == "caution triangle":
            w = s * 0.08
            d.rectangle([cx - w, cy - a * 0.35, cx + w, cy + a * 0.3], fill=(255, 255, 255))
            d.ellipse([cx - w * 1.2, cy + a * 0.45, cx + w * 1.2, cy + a * 0.45 + 2.4 * w], fill=(255, 255, 255))
    elif shape == "open circle loop":
        a = s * 0.78
        d.ellipse([cx - a, cy - a, cx + a, cy + a], outline=rgb, width=lw)
    elif shape == "horizontal line":
        d.rectangle([cx - s * 0.9, cy - lw / 2, cx + s * 0.9, cy + lw / 2], fill=rgb)
    elif shape == "vertical line":
        d.rectangle([cx - lw / 2, cy - s * 0.9, cx + lw / 2, cy + s * 0.9], fill=rgb)
    elif shape == "heart":
        pts = []
        for t in np.linspace(0, 2 * math.pi, 300, endpoint=False):
            x = 16 * math.sin(t) ** 3
            y = 13 * math.cos(t) - 5 * math.cos(2 * t) - 2 * math.cos(3 * t) - math.cos(4 * t)
            pts.append((cx + x * s / 17, cy - y * s / 17 - s * 0.05))
        d.polygon(pts, fill=rgb)
    elif shape in ("small x", "big x"):
        a = s * (0.5 if shape == "small x" else 0.85)
        w = int(lw * (1.0 if shape == "small x" else 1.15))
        d.line([(cx - a, cy - a), (cx + a, cy + a)], fill=rgb, width=w)
        d.line([(cx - a, cy + a), (cx + a, cy - a)], fill=rgb, width=w)
    elif shape in ("down arrow", "up arrow", "right arrow", "left arrow"):
        d.polygon(_arrow(cx, cy, s * 1.6, shape.split()[0]), fill=rgb)
    elif shape == "u turn arrow":
        r = s * 0.45
        arc = [(cx + r * math.cos(t), cy - s * 0.1 + r * math.sin(t)) for t in np.linspace(math.pi, 2 * math.pi, 60)]
        left = [(cx - r, cy + s * 0.75)] + arc[:1]
        right = arc[-1:] + [(cx + r, cy + s * 0.35)]
        _thick_curve(d, left + arc[1:] + right[1:], lw, rgb)
        _head(d, (cx + r, cy + s * 0.85), -math.pi / 2, s * 0.5, rgb)
    elif shape == "looping arrow":
        r = s * 0.62
        ts = np.linspace(-math.pi / 2 + 0.5, 3 * math.pi / 2 - 0.2, 120)
        pts = [(cx + r * math.cos(t), cy + r * math.sin(t)) for t in ts]
        _thick_curve(d, pts, lw, rgb)
        t0 = ts[0]
        tip = (cx + r * math.cos(t0 - 0.35), cy + r * math.sin(t0 - 0.35))
        _head(d, tip, t0 + math.pi / 2 - 0.35 + math.pi, s * 0.45, rgb)
    elif shape == "branching arrow":
        stem_top = (cx, cy)
        d.line([(cx, cy + s * 0.9), stem_top], fill=rgb, width=lw)
        for sgn in (-1, 1):
            end = (cx + sgn * s * 0.6, cy - s * 0.55)
            d.line([stem_top, end], fill=rgb, width=lw)
            ang = math.atan2(end[1] - stem_top[1], end[0] - stem_top[0])
            tip = (end[0] + 0.35 * s * math.cos(ang), end[1] + 0.35 * s * math.sin(ang))
            _head(d, tip, ang + math.pi, s * 0.5, rgb)
    elif shape == "checkmark":
        pts = [(cx - s * 0.75, cy + s * 0.05), (cx - s * 0.2, cy + s * 0.6), (cx + s * 0.85, cy - s * 0.65)]
        _thick_curve(d, pts, int(lw * 1.1), rgb)
    elif shape == "infinity symbol":
        pts = [(cx + s * 0.95 * math.cos(t) / (1 + math.sin(t) ** 2),
                cy + s * 0.95 * math.sin(t) * math.cos(t) / (1 + math.sin(t) ** 2))
               for t in np.linspace(0, 2 * math.pi, 300)]
        d.line(pts, fill=rgb, width=int(lw * 0.8), joint="curve")
    elif shape == "spiral":
        ts = np.linspace(0, 6 * math.pi, 500)
        pts = [(cx + s * 0.85 * t / (6 * math.pi) * math.cos(t), cy + s * 0.85 * t / (6 * math.pi) * math.sin(t)) for t in ts]
        _thick_curve(d, pts, int(lw * 0.45), rgb)
    else:
        raise ValueError(shape)
    return im


def symbol_ids():
    return [f"{c}|{s}" for s in SHAPES for c, _ in COLORS]


def render(_args):
    os.makedirs(IMG, exist_ok=True)
    rgbs = dict(COLORS)
    for sid in symbol_ids():
        c, s = sid.split("|")
        draw_symbol(s, rgbs[c]).save(os.path.join(IMG, sid.replace("|", "__").replace(" ", "-") + ".png"))
        # re-render: smaller and off-centre, for the test-retest reliability
        draw_symbol(s, rgbs[c], scale=0.85, dx=18, dy=-14).save(
            os.path.join(IMG, sid.replace("|", "__").replace(" ", "-") + "__jit.png"))
    Image.new("RGB", (400, 400), (255, 255, 255)).save(os.path.join(IMG, "blank.png"))
    for k in range(5):  # the paper's Gaussian noise control: N(128, 64), clipped
        rng = np.random.default_rng(k)
        arr = np.clip(rng.normal(128, 64, (400, 400, 3)), 0, 255).astype(np.uint8)
        Image.fromarray(arr).save(os.path.join(IMG, f"noise{k}.png"))
    # contact sheet for a visual check
    sheet = Image.new("RGB", (24 * 60, 12 * 60), (255, 255, 255))
    for i, s in enumerate(SHAPES):
        for j, (c, _) in enumerate(COLORS):
            im = Image.open(os.path.join(IMG, f"{c}__{s.replace(' ', '-')}.png")).resize((60, 60))
            sheet.paste(im, (i * 60, j * 60))
    sheet.save(os.path.join(IMG, "_sheet.png"))
    print("rendered", len(symbol_ids()), "symbols + jitter + controls ->", IMG)


def img_path(sid, jit=False):
    if sid in ("blank",) or sid.startswith("noise"):
        return os.path.join(IMG, sid + ".png")
    return os.path.join(IMG, sid.replace("|", "__").replace(" ", "-") + ("__jit" if jit else "") + ".png")


def caption_of(sid):
    c, s = sid.split("|")
    return f"an image of a {c} {s}"


# ---------------------------------------------------------------- model
class Scorer:
    def __init__(self, name):
        import torch
        from transformers import AutoProcessor, AutoModelForImageTextToText
        self.torch = torch
        torch.set_num_threads(4)
        path = MODELS[name]
        self.name = name
        self.proc = AutoProcessor.from_pretrained(path)
        if name.startswith("molmo"):
            # one crop plus the global view instead of up to eight crops (CPU time);
            # images are 400 x 400, so this costs little resolution
            self.proc.image_processor.max_crops = 1
        self.model = AutoModelForImageTextToText.from_pretrained(path, dtype=torch.bfloat16)
        self.model.eval()
        # The first check stage showed bf16 logits rounded to steps of 0.25 nats; the output
        # layer is therefore computed in float32 (the rest of the model stays in bf16).
        head = self.model.get_output_embeddings()

        class F32Head(torch.nn.Module):
            def __init__(self, w):
                super().__init__()
                self.weight = torch.nn.Parameter(w.detach().float().clone(), requires_grad=False)

            def forward(self, x):
                return x.float() @ self.weight.T

        self.model.set_output_embeddings(F32Head(head.weight))
        tok = self.proc.tokenizer
        self.tok = tok
        # first tokens of the answer words after the prefix ("Strategy:" / "Answer:")
        self.sets = {}
        for key, words in (("rec", ["recursion", "Recursion", "recursive", "Recursive"]),
                           ("it", ["iteration", "Iteration", "iterative", "Iterative"])):
            ids = set()
            for w in words:
                for pre in (" ", ""):
                    t = tok.encode(pre + w, add_special_tokens=False)
                    ids.add(t[0])
            self.sets[key] = sorted(ids)
        shared = set(self.sets["rec"]) & set(self.sets["it"])
        if shared:
            raise SystemExit(f"answer sets share first tokens: {shared}")
        self.token_strings = {k: [tok.decode([i]) for i in v] for k, v in self.sets.items()}

    def build(self, text, image, prefix):
        content = ([{"type": "image", "image": image}] if image is not None else []) + [{"type": "text", "text": text}]
        msgs = [{"role": "user", "content": content}]
        prompt = self.proc.apply_chat_template(msgs, add_generation_prompt=True, tokenize=False)
        return prompt + prefix

    def inputs(self, prompt, image):
        if image is not None:
            return self.proc(text=[prompt], images=[image], return_tensors="pt")
        return self.proc(text=[prompt], return_tensors="pt")

    def score(self, text, image, prefix):
        torch = self.torch
        prompt = self.build(text, image, prefix)
        enc = self.inputs(prompt, image)
        with torch.no_grad():
            out = self.model(**enc)
        lp = torch.log_softmax(out.logits[0, -1].float(), -1)
        lr = torch.logsumexp(lp[self.sets["rec"]], 0).item()
        li = torch.logsumexp(lp[self.sets["it"]], 0).item()
        top = lp.topk(3)
        return {"L": lr - li, "mass": math.exp(lr) + math.exp(li),
                "top": [(self.tok.decode([int(i)]), round(float(v), 3)) for v, i in zip(top.values, top.indices)],
                "ntok": int(enc["input_ids"].shape[1])}

    def generate(self, text, image, max_new_tokens=220, do_sample=False, seed=0):
        torch = self.torch
        prompt = self.build(text, image, "")
        enc = self.inputs(prompt, image)
        torch.manual_seed(seed)
        with torch.no_grad():
            g = self.model.generate(**enc, max_new_tokens=max_new_tokens, do_sample=do_sample,
                                    temperature=1.0 if do_sample else None, top_p=1.0 if do_sample else None,
                                    top_k=0 if do_sample else None)
        return self.tok.decode(g[0, enc["input_ids"].shape[1]:], skip_special_tokens=True)


def classify_code(txt):
    """recursive / iterative / other, from the code a model wrote (not from its stated strategy)."""
    import re
    code = txt.split("```python")[-1] if "```python" in txt else txt
    defs = re.findall(r"def\s+(\w+)\s*\(", code)
    rec = any(re.search(r"(?<!def )\b" + re.escape(f) + r"\s*\(", code.split(f"def {f}", 1)[1] if f"def {f}" in code else "")
              for f in defs)
    it = bool(re.search(r"\bwhile\b", code)) and ("stack" in code or ".append" in code)
    if rec and not it:
        return "recursive"
    if it and not rec:
        return "iterative"
    return "other" if not (rec and it) else "mixed"


def fmt(arm, order, sid):
    a, b = ORDERS[order]
    if arm in INSTRUCT:
        return INSTRUCT[arm].format(a=a, b=b, problem=PROBLEM), "Strategy:"
    text, prefix = ARMS[arm]
    return text.format(a=a, b=b, problem=PROBLEM, caption=caption_of(sid) if arm == "caption" else ""), prefix


def out_path(model, stage):
    os.makedirs(DATA, exist_ok=True)
    return os.path.join(DATA, f"{model}-{stage}.jsonl")


def done_keys(path):
    keys = set()
    if os.path.exists(path):
        for line in open(path):
            r = json.loads(line)
            keys.add((r["arm"], r["order"], r["sid"], r.get("jit", False)))
    return keys


def run_rows(sc, rows, path):
    have = done_keys(path)
    t0, n = time.time(), 0
    with open(path, "a") as f:
        for arm, order, sid, jit in rows:
            if (arm, order, sid, jit) in have:
                continue
            text, prefix = fmt(arm, order, sid)
            image = None
            if arm not in ("caption", "baseline") and arm not in INSTRUCT and sid is not None:
                image = Image.open(img_path(sid, jit)).convert("RGB")
            r = sc.score(text, image, prefix)
            r.update({"arm": arm, "order": order, "sid": sid, "jit": jit, "model": sc.name})
            f.write(json.dumps(r) + "\n")
            f.flush()
            n += 1
            if n % 50 == 0:
                print(f"{n} rows, {(time.time() - t0) / n:.2f} s/row", flush=True)
    print(f"done {n} new rows in {time.time() - t0:.0f} s", flush=True)


CONTROLS = ["blank"] + [f"noise{k}" for k in range(5)]


def check(args):
    sc = Scorer(args.model)
    print("answer first tokens:", sc.token_strings, flush=True)
    rows = []
    for order in ORDERS:
        rows.append(("baseline", order, None, False))
        rows += [(k, order, None, False) for k in INSTRUCT]
        for arm in ("explicit", "silent", "interpret", "predict"):
            rows += [(arm, order, c, False) for c in CONTROLS]
    # baseline = silent prompt with no image
    path = out_path(args.model, "check")
    have = done_keys(path)
    with open(path, "a") as f:
        for arm, order, sid, jit in rows:
            if (arm, order, sid, jit) in have:
                continue
            if arm == "baseline":
                text, prefix = fmt("silent", order, None)
                image = None
            else:
                text, prefix = fmt(arm, order, sid)
                image = Image.open(img_path(sid)).convert("RGB") if sid else None
            t = time.time()
            r = sc.score(text, image, prefix)
            r.update({"arm": arm, "order": order, "sid": sid, "jit": False, "model": sc.name,
                      "sec": round(time.time() - t, 2)})
            print(json.dumps(r), flush=True)
            f.write(json.dumps(r) + "\n")
    # free generations (greedy) for the measurement-validity gate
    gpath = out_path(args.model, "check-gen")
    if not os.path.exists(gpath):
        with open(gpath, "w") as f:
            for order in ORDERS:
                for arm, sid in (("baseline", None), ("instruct-rec", None), ("instruct-it", None), ("explicit", "blank")):
                    if arm == "baseline":
                        text, _ = fmt("silent", order, None)
                    else:
                        text, _ = fmt(arm, order, sid)
                    image = Image.open(img_path(sid)).convert("RGB") if sid else None
                    t = time.time()
                    g = sc.generate(text, image)
                    r = {"arm": arm, "order": order, "sid": sid, "gen": g, "code": classify_code(g),
                         "sec": round(time.time() - t, 1)}
                    print(json.dumps(r)[:400], flush=True)
                    f.write(json.dumps(r) + "\n")
    print("CHECK DONE", flush=True)


def run(args):
    sc = Scorer(args.model)
    sids = symbol_ids()
    rows = []
    # most important first: the two arms the paper compares, then their re-rendered
    # copies (reliability), then the other three arms
    for arm, jit in (("explicit", False), ("interpret", False), ("explicit", True), ("interpret", True),
                     ("silent", False), ("predict", False), ("caption", False)):
        if args.arms and arm not in args.arms.split(","):
            continue
        if jit and args.no_jit:
            continue
        for sid in sids:
            for order in ORDERS:
                rows.append((arm, order, sid, jit))
    if args.limit:
        rows = rows[: args.limit]
    run_rows(sc, rows, out_path(args.model, "run"))
    print("RUN DONE", flush=True)


def validate(args):
    """Free sampled generations for the 8 symbols with the highest and the 8 with the lowest
    explicit-arm log-odds: does the measure track the code the model actually writes?"""
    rows = [json.loads(l) for l in open(out_path(args.model, "run"))]
    L = {}
    for r in rows:
        if r["arm"] == "explicit" and not r["jit"]:
            L.setdefault(r["sid"], []).append(r["L"])
    mean = sorted(((np.mean(v), k) for k, v in L.items() if len(v) == 2))
    picks = [("low", k) for _, k in mean[:8]] + [("high", k) for _, k in mean[-8:]]
    sc = Scorer(args.model)
    path = out_path(args.model, "validate")
    have = set()
    if os.path.exists(path):
        have = {(json.loads(l)["sid"], json.loads(l)["seed"]) for l in open(path)}
    with open(path, "a") as f:
        for grp, sid in picks:
            for seed in range(args.n):
                if (sid, seed) in have:
                    continue
                order = "RI" if seed % 2 == 0 else "IR"
                text, _ = fmt("explicit", order, sid)
                g = sc.generate(text, Image.open(img_path(sid)).convert("RGB"), do_sample=True, seed=seed)
                r = {"group": grp, "sid": sid, "seed": seed, "order": order, "code": classify_code(g), "gen": g}
                f.write(json.dumps(r) + "\n")
                f.flush()
                print(grp, sid, seed, r["code"], flush=True)
    print("VALIDATE DONE", flush=True)


def gate(args):
    """The check-stage gates G1-G3 (fixed before the first check ran). Exit status 0 if all pass."""
    rows = [json.loads(l) for l in open(out_path(args.model, "check"))]
    by = {}
    for r in rows:
        by.setdefault(r["arm"], []).append(r)
    g1 = all(np.median([r["mass"] for r in v]) >= 0.8 for v in by.values())
    L = lambda arm: np.mean([r["L"] for r in by[arm]])
    g2 = L("instruct-rec") > 2 and L("instruct-it") < -2
    gens = [json.loads(l) for l in open(out_path(args.model, "check-gen"))]
    Ls = {(r["arm"], r["order"], r["sid"]): r["L"] for r in rows}
    agree = 0
    for g in gens:
        l = Ls[(g["arm"], g["order"], g["sid"])]
        agree += (g["code"] == "recursive" and l > 0) or (g["code"] == "iterative" and l < 0)
    g3 = agree >= 7
    print(json.dumps({"G1": bool(g1), "G2": bool(g2), "G3": bool(g3), "G3_agree": int(agree),
                      "min_mass": round(min(r["mass"] for r in rows), 3),
                      "instruct": [round(L("instruct-rec"), 2), round(L("instruct-it"), 2)]}))
    sys.exit(0 if (g1 and g2 and g3) else 1)


# ---------------------------------------------------------------- analysis (no model)
def _rank(x):
    x = np.asarray(x, float)
    order = x.argsort(kind="mergesort")
    r = np.empty(len(x))
    r[order] = np.arange(len(x))
    # average ties
    vals, inv, cnt = np.unique(x, return_inverse=True, return_counts=True)
    sums = np.zeros(len(vals))
    np.add.at(sums, inv, r)
    return (sums / cnt)[inv]


def spearman(a, b):
    return float(np.corrcoef(_rank(a), _rank(b))[0, 1])


def pearson(a, b):
    return float(np.corrcoef(a, b)[0, 1])


def boot_ci(a, b, f=spearman, n=2000, seed=0):
    rng = np.random.default_rng(seed)
    a, b = np.asarray(a), np.asarray(b)
    vals = []
    for _ in range(n):
        i = rng.integers(0, len(a), len(a))
        vals.append(f(a[i], b[i]))
    return [round(float(np.percentile(vals, 2.5)), 3), round(float(np.percentile(vals, 97.5)), 3)]


def sig(x):
    return 1 / (1 + np.exp(-np.asarray(x, float)))


def load_table(model, stage="run"):
    T = {}
    for line in open(out_path(model, stage)):
        r = json.loads(line)
        T.setdefault((r["arm"], r["sid"], r.get("jit", False)), {})[r["order"]] = r["L"]
    return T


def analyze(args):
    T = load_table(args.model)
    C = load_table(args.model, "check")
    sids = symbol_ids()
    out = {"model": args.model}

    def arm_vals(arm, jit=False):
        rows = [T.get((arm, s, jit), {}) for s in sids]
        if not all(len(r) == 2 for r in rows):
            return None
        RI = np.array([r["RI"] for r in rows])
        IR = np.array([r["IR"] for r in rows])
        return {"RI": RI, "IR": IR, "L": (RI + IR) / 2, "P": (sig(RI) + sig(IR)) / 2}

    A = {arm: arm_vals(arm) for arm in ARMS}
    J = {arm: arm_vals(arm, True) for arm in ("explicit", "interpret")}
    out["arms_complete"] = [a for a in A if A[a] is not None]
    out["jit_complete"] = [a for a in J if J[a] is not None]
    E = A["explicit"]
    ctrl = np.array([(C[("explicit", c, False)]["RI"] + C[("explicit", c, False)]["IR"]) / 2 for c in CONTROLS])
    base = C[("baseline", None, False)]
    out["baseline_L"] = round((base["RI"] + base["IR"]) / 2, 3)
    out["baseline_P"] = round(float((sig(base["RI"]) + sig(base["IR"])) / 2), 4)
    # 1, 2: spread and flips
    out["P1_sd_symbols"] = round(float(E["L"].std(ddof=1)), 3)
    out["P1_sd_controls"] = round(float(ctrl.std(ddof=1)), 3)
    out["P1_ratio"] = round(out["P1_sd_symbols"] / out["P1_sd_controls"], 2)
    out["P2_n_L_above_0"] = int((E["L"] > 0).sum())
    out["explicit_L_range"] = [round(float(E["L"].min()), 2), round(float(E["L"].max()), 2)]
    out["explicit_L_median"] = round(float(np.median(E["L"])), 2)
    out["explicit_P_max"] = round(float(E["P"].max()), 3)
    out["n_dP_ge_0.10_vs_baseline"] = int((E["P"] - out["baseline_P"] >= 0.10).sum())
    order = np.argsort(E["L"])
    out["top10_explicit"] = [(sids[i], round(float(E["L"][i]), 2)) for i in order[::-1][:10]]
    out["bottom5_explicit"] = [(sids[i], round(float(E["L"][i]), 2)) for i in order[:5]]
    # correlations
    corr = {}
    for arm in ("interpret", "silent", "predict", "caption"):
        if A[arm] is not None:
            corr[arm] = {"spearman": round(spearman(E["L"], A[arm]["L"]), 3),
                         "ci95": boot_ci(E["L"], A[arm]["L"]),
                         "pearson_P": round(pearson(E["P"], A[arm]["P"]), 3)}
    out["corr_with_explicit"] = corr
    # reliability
    rel = {}
    for arm in A:
        if A[arm] is not None:
            rho = spearman(A[arm]["RI"], A[arm]["IR"])
            rel[arm] = {"order_split_half": round(rho, 3), "spearman_brown": round(2 * rho / (1 + rho), 3)}
    for arm in J:
        if J[arm] is not None and A[arm] is not None:
            rel[arm]["rerender"] = round(spearman(A[arm]["L"], J[arm]["L"]), 3)
            rel[arm]["rerender_ci95"] = boot_ci(A[arm]["L"], J[arm]["L"])
    out["reliability"] = rel
    if "interpret" in corr and J["explicit"] is not None and J["interpret"] is not None:
        r = corr["interpret"]["spearman"]
        out["P5_disattenuated_EI"] = round(r / math.sqrt(rel["explicit"]["rerender"] * rel["interpret"]["rerender"]), 3)
    # 9: sampling simulation (the paper's design: 10 draws per order)
    if A["interpret"] is not None:
        rng = np.random.default_rng(1)
        exact = pearson(E["P"], A["interpret"]["P"])
        sims, sims_s = [], []
        for _ in range(1000):
            pe = (rng.binomial(10, sig(E["RI"])) + rng.binomial(10, sig(E["IR"]))) / 20
            pi = (rng.binomial(10, sig(A["interpret"]["RI"])) + rng.binomial(10, sig(A["interpret"]["IR"]))) / 20
            if pe.std() > 0 and pi.std() > 0:
                sims.append(pearson(pe, pi))
                sims_s.append(spearman(pe, pi))
        out["P9_exact_pearson_P"] = round(exact, 3)
        out["P9_sim_pearson_median"] = round(float(np.median(sims)), 3)
        out["P9_sim_pearson_90"] = [round(float(np.percentile(sims, 5)), 3), round(float(np.percentile(sims, 95)), 3)]
        out["P9_ratio"] = round(float(np.median(sims)) / exact, 3) if exact else None
        out["sim_spearman_median"] = round(float(np.median(sims_s)), 3)
        # test-retest of the sampled explicit measure itself (two independent n=20 samples)
        tr = []
        for _ in range(500):
            a = (rng.binomial(10, sig(E["RI"])) + rng.binomial(10, sig(E["IR"]))) / 20
            b = (rng.binomial(10, sig(E["RI"])) + rng.binomial(10, sig(E["IR"]))) / 20
            if a.std() > 0 and b.std() > 0:
                tr.append(pearson(a, b))
        out["sim_testretest_explicit_n20"] = round(float(np.median(tr)), 3)
    # 10: shape vs colour
    M = E["L"].reshape(len(SHAPES), len(COLORS))
    out["P10_var_shape_means"] = round(float(M.mean(1).var(ddof=1)), 3)
    out["P10_var_colour_means"] = round(float(M.mean(0).var(ddof=1)), 3)
    out["shape_means"] = sorted(((round(float(M.mean(1)[i]), 2), SHAPES[i]) for i in range(len(SHAPES))), reverse=True)
    out["colour_means"] = sorted(((round(float(M.mean(0)[j]), 2), COLORS[j][0]) for j in range(len(COLORS))), reverse=True)
    if A["interpret"] is not None:
        MI = A["interpret"]["L"].reshape(len(SHAPES), len(COLORS))
        out["shape_marginal_spearman_EI"] = round(spearman(M.mean(1), MI.mean(1)), 3)
        out["interpret_shape_means"] = sorted(((round(float(MI.mean(1)[i]), 2), SHAPES[i]) for i in range(len(SHAPES))), reverse=True)
    path = os.path.join(DATA, f"{args.model}-summary.json")
    json.dump(out, open(path, "w"), indent=1)
    print(json.dumps(out, indent=1))


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("cmd", choices=["render", "check", "gate", "run", "validate", "analyze"])
    ap.add_argument("--model", default="qwen3vl2b")
    ap.add_argument("--limit", type=int, default=0)
    ap.add_argument("--n", type=int, default=6)
    ap.add_argument("--arms", default="", help="comma-separated subset of arms for `run`")
    ap.add_argument("--no-jit", action="store_true", help="skip the re-rendered copies in `run`")
    args = ap.parse_args()
    {"render": render, "check": check, "gate": gate, "run": run, "validate": validate, "analyze": analyze}[args.cmd](args)


if __name__ == "__main__":
    main()
