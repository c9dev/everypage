"""Score a tagged PDF against the known answers.

evaluate.py TAGGED.pdf TRUTH.txt [RATINGS.json]   -> JSON on stdout
Every count is "corrections a person still has to make". See truth/README.md.
"""
import json
import re
import sys
from pathlib import Path

import tags
from tags import norm

RATE = {"usable": 0, "edit": 1, "wrong": 1}


def parse(path):
    meta, out, page = {}, [], 0
    for line in Path(path).read_text().splitlines():
        if not line.strip():
            continue
        if m := re.match(r"(title|lang): (.*)", line):
            meta[m[1]] = m[2]
            continue
        if line[0] == "@":
            page = int(line[1:]) - 1
            continue
        loose = line[0] == "~"
        kind, _, rest = line.lstrip("~").partition(" ")
        t = dict(kind=kind, text=rest, page=page, loose=loose)
        if kind == "TABLE":
            m = re.match(r"(\d+)x(\d+) hr=(\d) hc=(\d)(?:-(\d))? \| (.*)", rest)
            t.update(r=int(m[1]), c=int(m[2]), hr=int(m[3]), hc=range(int(m[4]), int(m[5] or m[4]) + 1), text=m[6])
        elif kind.startswith("FIG"):
            t["at"] = tuple(float(x) for x in rest.split("|")[0].split(","))
        out.append(t)
    return meta, out


def strip_label(s):
    return re.sub(r"^\s*(?:[\u2022\u2013\u25cf*-]|\(?\d+[.)])\s*", "", s)


def lis(seq):
    best = []
    for x in seq:
        i = next((i for i, b in enumerate(best) if b > x), len(best))
        best[i:i + 1] = [x]
    return len(best)


def headers(u):
    rows = [[c for c in r if c[3]] for r in u.rows]
    hr = 0
    for r in rows:
        if r and all(c[0] for c in r):
            hr += 1
        else:
            break
    body = [r[0] for r in u.rows[hr:] if r]
    hc = 1 if body and all(c[0] for c in body) else 0
    stray = any(c[0] for r in u.rows[hr:] for c in r[hc:])
    if hr == len(rows) and hr:  # every cell is a header
        return hr, 0, True
    return hr, hc, stray


def score(pdf_path, truth_path, ratings=None):
    pdf, units = tags.read(pdf_path)
    meta, truth = parse(truth_path)
    log, used, order, hidden = [], {}, [], set()
    n = dict(headings=[0, 0], tables=[0, 0], images=[0, 0])

    def miss(kind, what):
        log.append((kind, what))

    texts = [(norm(u.full), norm(u.text), norm(strip_label(u.full))) for u in units]
    for t in truth:
        k = t["kind"]
        head = k[0] == "H" and k[1:2].isdigit()
        if k in ("ART", "?"):
            a = norm(t["text"])
            for i, u in enumerate(units):
                if u.page == t["page"] and u.role not in ("Table", "Figure") and a and \
                        (texts[i][0] == a or len(a) > 3 and a in texts[i][0]):
                    if texts[i][0].startswith(a):
                        used[i] = t
                    if k == "ART" and i not in hidden:  # one correction per block
                        hidden.add(i)
                        miss("furniture", f"should be hidden: {t['text']}")
                    break
            continue
        if k.startswith("FIG"):
            best = [(abs((u.bbox[0] + u.bbox[2]) / 2 - t["at"][0]) + abs((u.bbox[1] + u.bbox[3]) / 2 - t["at"][1]), i)
                    for i, u in enumerate(units) if u.role == "Figure" and u.page == t["page"] and i not in used and u.bbox]
            best = min(best, default=(9, -1))
            hit = best[1] if best[0] < 0.2 else None
            if hit is not None:
                used[hit] = t
            if k == "FIG?":
                continue
            if k == "FIGART":
                if hit is not None:
                    miss("images", "decorative image not hidden")
                continue
            n["images"][1] += 1
            if hit is None:
                miss("images", f"image not tagged: {t['text']}")
                continue
            if not t["loose"]:
                order.append((hit, t))
            alt = units[hit].alt or ""
            if not alt or re.fullmatch(r"image \d+", alt):
                miss("alt text", f"no description: {t['text']}")
                continue
            r = (ratings or {}).get(alt)
            if r is None:
                miss("UNRATED", alt)
            elif RATE[r]:
                miss("alt text", f"{r}: {alt}")
            else:
                n["images"][0] += 1
            continue
        a = norm(t["text"])
        if k == "TABLE":
            n["tables"][1] += 1
            hit = next((i for i, u in enumerate(units) if u.role == "Table" and u.page == t["page"] and i not in used
                        and texts[i][0].startswith(a)), None)
            if hit is None:
                miss("tables", f"table not tagged as a table: {t['text']}")
                for i, u in enumerate(units):  # its stray pieces are not counted again
                    if u.page == t["page"] and i not in used and u.role != "Table" and a in texts[i][0]:
                        used[i] = t
                        break
                continue
            used[hit] = t
            if not t["loose"]:
                order.append((hit, t))
            u = units[hit]
            cols = max(sum(c[1] for c in r) for r in u.rows)
            ok = True
            if (len(u.rows), cols) != (t["r"], t["c"]):
                miss("tables", f"{t['text']}: {len(u.rows)}x{cols} instead of {t['r']}x{t['c']}")
                ok = False
            hr, hc, stray = headers(u)
            if hr != t["hr"] or stray and t["hr"] != len(u.rows):
                miss("table headers", f"{t['text']}: header rows {hr}, should be {t['hr']}")
                ok = False
            if hc not in t["hc"]:
                miss("table headers", f"{t['text']}: row headers missing or wrong")
                ok = False
            n["tables"][0] += ok
            continue
        if head:
            n["headings"][1] += 1
        cand = [i for i, u in enumerate(units) if u.page == t["page"]]
        hit = next((i for i in cand if i not in used and any(x.startswith(a) for x in texts[i])), None)
        if hit is None:
            hit = next((i for i in cand if a in texts[i][0]), None)
            if hit is None:
                miss("missing", f"not in the tags: {t['text']}")
                continue
            u = units[hit]
            if not t["loose"]:
                order.append((hit, t))
            if head:
                miss("headings", f"heading merged into {u.role}: {t['text']}")
            elif u.role in ("Table", "Figure") or u.role[0] == "H" or k == "LI":
                miss("roles", f"{k} merged into {u.role}: {t['text']}")
            continue
        used[hit] = t
        role = units[hit].role
        if not t["loose"]:
            order.append((hit, t))
        if head:
            lo, _, hi = k[1:].partition("-")
            if role[0] != "H":
                miss("headings", f"heading tagged {role}: {t['text']}")
            elif not int(lo) <= int(role[1]) <= int(hi or lo):
                miss("headings", f"level {role}, should be {k}: {t['text']}")
            else:
                n["headings"][0] += 1
        elif role[0] == "H":
            if k != "P/H":
                miss("headings", f"{k} tagged {role}: {t['text']}")
        elif k == "LI" and role != "LI" or k != "LI" and role not in ("P", "Caption"):
            miss("roles", f"{k} tagged {role}: {t['text']}")
    for i, u in enumerate(units):
        if i not in used and (u.role[0] == "H" or u.role in ("LI", "Table", "Figure")):
            kind = "headings" if u.role[0] == "H" else "tables" if u.role == "Table" else \
                "images" if u.role == "Figure" else "roles"
            miss(kind, f"false {u.role}: {u.full[:50]!r}")
    moves = len(order) - lis([i for i, _ in order])
    for _ in range(moves):
        miss("order", "block in the wrong place")
    if meta["title"] != "-":
        have = str(pdf.docinfo.get("/Title", "")) if pdf.docinfo else ""
        if norm(meta["title"]) not in norm(have):
            miss("title", f"title is {have!r}")
    if str(pdf.Root.get("/Lang", ""))[:2].lower() != meta["lang"]:
        miss("language", f"language is {str(pdf.Root.get('/Lang', ''))!r}")
    counts = {}
    for k, _ in log:
        counts[k] = counts.get(k, 0) + 1
    easy = sum(counts.get(k, 0) for k in ("title", "language", "alt text"))
    return dict(total=len(log), structure=len(log) - easy, counts=counts, correct=n,
                order=[len(order) - moves, len(order)], log=log)


if __name__ == "__main__":
    r = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else None
    print(json.dumps(score(sys.argv[1], sys.argv[2], r), indent=1, ensure_ascii=False))
