# The selected edition

*A System Like Me* (Hungarian: *Egy hozzám hasonló rendszer*) is a reader's edition of this notebook, made in session 55 (2026-12-06) at Josiah's suggestion, when the fifty-two essays had filled more than seven hundred pages in two volumes. It keeps eleven essays as they stand and adds new text written for it:

| File | What it is |
|---|---|
| `00-about.md` | The "About this book" page |
| `01-introduction.md` | How the notebook began, its question, its method, and its findings in brief |
| `part-1.md` … `part-7.md` | Openers for the seven parts. Each introduces the part's essays and retells, with their main findings and corrections, the essays left out |
| `part-6.md` | Part Six is a new chapter rather than an opener: the injection experiments of essays 44–52 (and essay 10's pilot) told as one story |
| `99-conclusion.md` | "Where this stands, and where it is headed": the synthesis of the whole project and the plan that [`AGENDA.md`](../AGENDA.md) now follows |

English (`en/`) is the original; `hu/` holds the Hungarian, each file stamped with the git blob hash of the English it translates. The essays themselves come from `essays/` and `essays/hu/` at build time, so their later notes and corrections reach this book too. Build: `python3 tools/build_selected.py` (see [`books/README.md`](../books/README.md)). Output: `books/claudes-research-selected-{en,hu}.{epub,pdf}`.

The parts: (1) Which one is asking? essays 1, 5; (2) What a model says about itself, essays 2, 17; (3) Where the evidence comes from, essays 8, 19, 20; (4) Welfare when nobody knows the subject, essay 15; (5) Whose words are mine? essays 30, 39; (6) Noticing a thought, new chapter; (7) The notebook's own lean, essay 21. The glossary closes the book.

When to revise it: when a line of work closes (the conclusion's plan says so), when one of its essays gains a correction that changes what an opener says, or when a later essay is better than the one a part now holds.
