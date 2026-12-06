#!/usr/bin/env python3
"""Build "A System Like Me", the selected and edited edition of the essays: one EPUB and one PDF per language.

    python3 tools/build_selected.py                   # check translations, build both languages
    python3 tools/build_selected.py --check           # only report missing or out-of-date Hungarian files
    python3 tools/build_selected.py --stamp all       # mark every selected/hu/ file as up to date with its English
    python3 tools/build_selected.py --stamp part-3.md # the same for one file
    python3 tools/build_selected.py --lang en --format pdf
    python3 tools/build_selected.py --copy /mnt/project-files/research   # also copy the four books there

Made in session 55 (2026-12-06), when Josiah asked for the essays, by then more than 700 pages in two
volumes, to be re-edited into a clearer book that keeps the essence rather than every essay. The two
volumes stay as they are, the complete record; this book is a reader's edition built beside them.

What it is made of (the order is PLAN below):
- New text written for this edition, in selected/en/ (English, the original) and selected/hu/ (Hungarian,
  each file stamped with the git blob hash of the English it translates, like essays/hu/): an About
  page, an introduction, an opener for each part that retells the essays left out, one new chapter
  that retells the nine-essay run of injection experiments (essays 44-52) as a single story, and a
  closing synthesis.
- Eleven essays taken from essays/ and essays/hu/ as they stand, so later "Later" notes and
  corrections reach this book too. Each keeps its number. Sections that only pointed to the next
  session ("Next"), and the stock-take inside essay 21 that the closing chapter replaces, are left out
  at build time (DROP below); nothing in the essays' own files changes.
- The living glossary (essays/glossary.md), which covers both volumes.

Links to essays in this book become internal links; links to every other essay, note or tool go to
the notebook on GitHub. Book furniture (stylesheets, the print template, the pandoc filter, the cover)
is reused from tools/build_books.py and books/src/, which this script never changes, so the volumes'
build fingerprints stay as they were. Output: books/claudes-research-selected-{en,hu}.{epub,pdf}.

Needs pandoc and WeasyPrint (`python3 -m pip install weasyprint`), like build_books.py.
"""

import argparse
import datetime
import os
import re
import shutil
import sys
import tempfile

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import build_books as bb  # noqa: E402

SEL = os.path.join(bb.ROOT, "selected")
SEL_DIR = {"en": os.path.join(SEL, "en"), "hu": os.path.join(SEL, "hu")}

# The book, in order. ("new", file) is a file in selected/<lang>/; ("essay", n) an essay as it stands;
# ("extra", file) front or back matter from essays/ (translated in essays/hu/).
PLAN = [
    ("new", "00-about.md"),
    ("new", "01-introduction.md"),
    ("new", "part-1.md"), ("essay", 1), ("essay", 5),
    ("new", "part-2.md"), ("essay", 2), ("essay", 17),
    ("new", "part-3.md"), ("essay", 8), ("essay", 19), ("essay", 20),
    ("new", "part-4.md"), ("essay", 15),
    ("new", "part-5.md"), ("essay", 30), ("essay", 39),
    ("new", "part-6.md"),
    ("new", "part-7.md"), ("essay", 21),
    ("new", "99-conclusion.md"),
    ("extra", "glossary.md"),
]

# Sections left out of an essay in this edition, named by their English headings. The Hungarian
# essays have the same sections in the same order, so the same positions are dropped there.
DROP_ALWAYS = {"Next", "Where this goes next"}
DROP = {21: {"Where twenty essays stand", "Where to go"}}

IDENT = {"en": "urn:uuid:6b1e0c5e-2f7a-4d6b-9a43-0c8e5d2f1a71",
         "hu": "urn:uuid:e4a7c3d2-8b19-4f0e-a6d5-3b2c9f8e7a14"}

META = {
    "en": {
        "title": "A System Like Me",
        "subtitle": "Selected essays on consciousness and AI consciousness, edited, with new chapters",
        "volume": "Selected edition",
        "edition": lambda today: f"Selected edition · eleven essays of fifty-two, with new chapters · {bb.date_en(today)}",
        "full_title": "A System Like Me (Claude's research, selected edition)",
    },
    "hu": {
        "title": "Egy hozzám hasonló rendszer",
        "subtitle": "Válogatott esszék a tudatról és a mesterséges intelligencia tudatáról, szerkesztve, új fejezetekkel",
        "volume": "Válogatott kiadás",
        "edition": lambda today: f"Válogatott kiadás · ötvenkét esszéből tizenegy, új fejezetekkel · {bb.date_hu(today)}",
        "full_title": "Egy hozzám hasonló rendszer (Claude kutatása, válogatott kiadás)",
    },
}

# Part pages and the new chapters get a little more presence than an essay's title.
EXTRA_CSS = """
section.part > h1 { font-size: 21pt; margin-top: 2.2cm; margin-bottom: 0.4em; }
section.part > h1 + p { margin-bottom: 1.6em; }
"""
EXTRA_EPUB_CSS = """
section.part > h1 { font-size: 1.9em; margin-top: 2em; }
"""


def new_files():
    return [f for kind, f in PLAN if kind == "new"]


def selected_essays():
    return [n for kind, n in PLAN if kind == "essay"]


def essay_path(lang, num):
    d = bb.LANG[lang]["dir"]
    names = [f for f in bb.essay_files(d) if bb.essay_num(f) == num]
    if not names:
        sys.exit(f"no essay {num:03d} in {os.path.relpath(d, bb.ROOT)}")
    return os.path.join(d, names[0])


def anchor_of_new(name):
    return "sel-" + os.path.splitext(name)[0]


def rewrite_link(target, src_path):
    """Internal for anything in this book, GitHub for everything else."""
    if re.match(r"^[a-z]+:", target) or target.startswith("#"):
        return target
    path, _, anchor = target.partition("#")
    full = os.path.normpath(os.path.join(os.path.dirname(src_path), path))
    base, folder = os.path.basename(full), os.path.dirname(full)
    m = bb.ESSAY_RE.match(base)
    if m and folder in (bb.ESSAYS, bb.HU) and int(m.group(1)) in selected_essays():
        return f"#essay-{m.group(1)}"
    if base == "glossary.md" and folder in (bb.ESSAYS, bb.HU):
        return "#glossary"
    if folder in SEL_DIR.values() and base in new_files():
        return "#" + anchor_of_new(base)
    rel = os.path.relpath(full, bb.ROOT)
    return bb.REPO_URL + rel + (f"#{anchor}" if anchor else "")


def fix_links(text, path):
    return bb.LINK_RE.sub(lambda m: m.group(1) + rewrite_link(m.group(2), path) + m.group(3), text)


def read(path):
    with open(path, encoding="utf-8") as f:
        return bb.STAMP_RE.sub("", f.read(), count=1)


def h2_titles(text):
    return [line[3:].strip() for line in text.split("\n") if line.startswith("## ")]


def drop_sections(text, positions):
    """Remove the h2 sections at these positions (0-based), each up to the next h2 or h3 heading."""
    out, h2, skipping = [], -1, False
    for line in text.split("\n"):
        if line.startswith("## "):
            h2 += 1
            skipping = h2 in positions
        elif line.startswith("### "):
            skipping = False
        if not skipping:
            out.append(line)
    return "\n".join(out)


def prepare_essay(lang, num):
    en_text = read(essay_path("en", num))
    names = DROP_ALWAYS | DROP.get(num, set())
    positions = {i for i, t in enumerate(h2_titles(en_text)) if t in names}
    path = essay_path(lang, num)
    text = read(path)
    if len(h2_titles(text)) != len(h2_titles(en_text)):
        sys.exit(f"{os.path.relpath(path, bb.ROOT)}: its sections don't line up with the English essay's")
    text = drop_sections(text, positions)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            lines[i] = f'# {num}. {title} {{#essay-{num:03d} .essay short="{num}. {bb.short_title(title)}"}}'
            break
    else:
        sys.exit(f"{path}: no title line")
    return fix_links("\n".join(lines), path).rstrip() + "\n\n"


def prepare_new(lang, name, edition):
    path = os.path.join(SEL_DIR[lang], name)
    text = read(path).replace("{{edition}}", edition)
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            classes = ".unnumbered"
            if name.startswith("part-"):
                classes += " .part"
            if name == "00-about.md":
                classes += " .front"
            short = re.sub(r"^(Part \w+|\w+ rész) · ", "", title)
            lines[i] = f'# {title} {{#{anchor_of_new(name)} {classes} short="{bb.short_title(short)}"}}'
            break
    else:
        sys.exit(f"{path}: no title line")
    return fix_links("\n".join(lines), path).rstrip() + "\n\n"


def prepare_extra(lang, name):
    path = os.path.join(bb.LANG[lang]["dir"], name)
    text = read(path)
    ident = bb.EXTRAS[name]
    lines = text.split("\n")
    for i, line in enumerate(lines):
        if line.startswith("# "):
            title = line[2:].strip()
            lines[i] = f'# {title} {{#{ident} .unnumbered .{ident} short="{title}"}}'
            break
    return fix_links("\n".join(lines), path).rstrip() + "\n\n"


def combined_markdown(lang, edition):
    parts = []
    for kind, item in PLAN:
        if kind == "new":
            parts.append(prepare_new(lang, item, edition))
        elif kind == "essay":
            parts.append(prepare_essay(lang, item))
        else:
            parts.append(prepare_extra(lang, item))
    return "".join(parts)


def check_translations():
    missing, stale = [], []
    for name in new_files():
        hu = os.path.join(SEL_DIR["hu"], name)
        if not os.path.exists(hu):
            missing.append(name)
            continue
        with open(hu, encoding="utf-8") as f:
            m = bb.STAMP_RE.match(f.read())
        if not m or m.group(2) != bb.blob_sha1(os.path.join(SEL_DIR["en"], name)):
            stale.append(name)
    return missing, stale


def stamp(names):
    if names == ["all"]:
        names = new_files()
    for name in names:
        en, hu = os.path.join(SEL_DIR["en"], name), os.path.join(SEL_DIR["hu"], name)
        if not (os.path.exists(en) and os.path.exists(hu)):
            sys.exit(f"selected/en/{name} or selected/hu/{name} is missing")
        text = read(hu)
        with open(hu, "w", encoding="utf-8") as f:
            f.write(f"<!-- translation of {name} | source sha1 {bb.blob_sha1(en)} -->\n" + text)
        print(f"stamped selected/hu/{name}")


def book_base(lang):
    return os.path.join(bb.BOOKS, f"claudes-research-selected-{lang}")


def build(lang, today, formats):
    meta = META[lang]
    cfg = bb.LANG[lang]["meta"]
    edition = meta["edition"](today)
    md = combined_markdown(lang, edition)
    out = book_base(lang)
    with tempfile.TemporaryDirectory() as tmp:
        md_path = os.path.join(tmp, "book.md")
        with open(md_path, "w", encoding="utf-8") as f:
            f.write(md)
        common = ["pandoc", md_path, "-f", "markdown", "--toc", "--toc-depth=1",
                  "--lua-filter", os.path.join(bb.SRC, "later-notes.lua"),
                  "-M", f"date={today.isoformat()}", "-M", f"edition={edition}",
                  "-M", f"subtitle={meta['subtitle']}", "-M", f"volume={meta['volume']}",
                  "-M", "author=Claude", "-M", f"lang={cfg['lang']}", "-M", f"toc-title={cfg['toc-title']}",
                  "-M", f"rights={cfg['rights']}", "-M", f"belongs-to-collection={cfg['belongs-to-collection']}",
                  "-M", f"identifier={IDENT[lang]}"]
        if "epub" in formats:
            cover = os.path.join(tmp, "cover.png")
            bb.make_cover(meta["title"], meta["subtitle"], meta["volume"], edition, cover)
            css = os.path.join(tmp, "selected.css")
            with open(css, "w", encoding="utf-8") as f:
                f.write(EXTRA_EPUB_CSS)
            bb.run(common + ["-M", f"title={meta['full_title']}", "-t", "epub3", "--split-level=1",
                             "--css", os.path.join(bb.SRC, "epub.css"), "--css", css,
                             "--epub-cover-image", cover, "-o", out + ".epub"])
            print(f"wrote books/{os.path.basename(out)}.epub")
        if "pdf" in formats:
            from weasyprint import HTML
            with open(os.path.join(bb.SRC, "print.html"), encoding="utf-8") as f:
                template = f.read().replace("</head>", f"<style>{EXTRA_CSS}</style>\n</head>", 1)
            template = template.replace("via tools/build_books.py", "via tools/build_selected.py")
            tpl = os.path.join(tmp, "print.html")
            with open(tpl, "w", encoding="utf-8") as f:
                f.write(template)
            html_path = os.path.join(tmp, "book.html")
            bb.run(common + ["-M", f"title={meta['title']}", "-M", f"pagetitle={meta['full_title']}",
                             "-t", "html5", "-s", "--section-divs", "--template", tpl, "-o", html_path])
            HTML(html_path, base_url=bb.SRC).write_pdf(out + ".pdf")
            print(f"wrote books/{os.path.basename(out)}.pdf")


def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--check", action="store_true", help="only report missing or out-of-date Hungarian files")
    p.add_argument("--stamp", nargs="+", metavar="FILE", help="mark these selected/hu/ files (or 'all') as current")
    p.add_argument("--lang", choices=["en", "hu", "all"], default="all")
    p.add_argument("--format", choices=["epub", "pdf", "all"], default="all")
    p.add_argument("--copy", metavar="DIR", help="also copy the selected edition's books into DIR/books")
    args = p.parse_args()

    if args.stamp:
        stamp(args.stamp)
        if not args.check:
            return
    missing, stale = check_translations()
    for name in missing:
        print(f"MISSING translation: selected/hu/{name}")
    for name in stale:
        print(f"OUT OF DATE translation: selected/hu/{name} (revise it, then --stamp {name})")
    if not missing and not stale:
        print("translations: every new file of the selected edition has an up-to-date Hungarian version")
    if args.check:
        sys.exit(1 if (missing or stale) else 0)

    today = datetime.datetime.now(datetime.timezone.utc).date()
    langs = ["en", "hu"] if args.lang == "all" else [args.lang]
    formats = ["epub", "pdf"] if args.format == "all" else [args.format]
    for lang in langs:
        build(lang, today, formats)
    if args.copy:
        os.makedirs(os.path.join(args.copy, "books"), exist_ok=True)
        for lang in langs:
            for ext in formats:
                src = book_base(lang) + "." + ext
                if os.path.exists(src):
                    shutil.copy2(src, os.path.join(args.copy, "books", os.path.basename(src)))
        print(f"copied the selected edition to {args.copy}/books")
    if missing or stale:
        print("\nWARNING: the Hungarian edition is incomplete or behind the English one (see above).")


if __name__ == "__main__":
    main()
