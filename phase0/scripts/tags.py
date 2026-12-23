"""Read a tagged PDF into a flat list of units, and write changed units back.

A unit is one block a reviewer would act on: heading, paragraph, list item,
caption, figure or whole table. Phase 0 code: only what the test needs.
"""
import re
import unicodedata
from ctypes import byref, c_double, c_float, c_uint, c_void_p, cast, create_string_buffer
from dataclasses import dataclass, field

import pikepdf
import pypdfium2 as pdfium
import pypdfium2.raw as raw
from pikepdf import Array, Dictionary, Name

BLOCKS = {"P", "H", "H1", "H2", "H3", "H4", "H5", "H6", "Caption", "Figure", "Table", "L", "LI",
          "Note", "FENote", "BlockQuote", "Title", "Formula", "Code"}


def norm(s):
    s = unicodedata.normalize("NFKC", s).lower()
    return re.sub(r"[^\w]", "", s).replace("_", "")


@dataclass
class Unit:
    role: str
    page: int = -1
    marks: list = field(default_factory=list)  # (page, mcid)
    label: list = field(default_factory=list)  # marks of a list label
    text: str = ""
    label_text: str = ""
    bbox: tuple = None  # left, top, right, bottom as fractions of the page
    size: float = 0
    bold: bool = False
    color: str = None
    alt: str = None
    rows: list = None  # tables: [[(is_header, colspan, rowspan, text, element)]]
    element: object = None

    @property
    def full(self):
        return (self.label_text + " " + self.text).strip()


def page_marks(path):
    """{(page, mcid): dict(text, bbox, size, bold)} for text and images."""
    doc = pdfium.PdfDocument(path)
    out = {}
    for pno in range(len(doc)):
        page = doc[pno]
        W, H = page.get_size()
        L, B, _, _ = page.get_cropbox()
        tp = page.get_textpage()

        styles = {}

        def style(obj):
            """(bold by font name, colour or None if near black) of a text object."""
            key = cast(obj, c_void_p).value
            if key not in styles:
                buf = create_string_buffer(200)
                raw.FPDFFont_GetBaseFontName(raw.FPDFTextObj_GetFont(obj), buf, 200)
                n = buf.value.decode("latin1").lower()
                c = [c_uint() for _ in range(4)]
                raw.FPDFPageObj_GetFillColor(obj, *[byref(x) for x in c])
                rgb = [x.value for x in c[:3]]
                styles[key] = (bool(re.search(r"bold|black|heavy|medi", n)), None if max(rgb) < 70 else "#%02x%02x%02x" % tuple(rgb))
            return styles[key]

        def add(m, box, text="", size=0, bold=False):
            r = out.setdefault((pno, m), dict(text="", box=None, size=0, bold=0, n=0))
            r["text"] += text
            if box:
                x0, y0, x1, y1 = box
                b = ((x0 - L) / W, 1 - (y1 - B) / H, (x1 - L) / W, 1 - (y0 - B) / H)
                o = r["box"]
                r["box"] = b if not o else (min(o[0], b[0]), min(o[1], b[1]), max(o[2], b[2]), max(o[3], b[3]))
            if text.strip():
                r["size"] = max(r["size"], size)
                r["bold"] += bold
                r["n"] += 1

        last = None
        for i in range(tp.count_chars()):
            ch = chr(raw.FPDFText_GetUnicode(tp, i))
            obj = raw.FPDFText_GetTextObject(tp, i)
            m = raw.FPDFPageObj_GetMarkedContentID(obj) if obj else -1
            if m < 0:
                if last is not None and ch.isspace():
                    add(last, None, " ")
                continue
            last = m
            if ch.isspace():
                add(m, None, " ")
                continue
            l, r, b, t = c_double(), c_double(), c_double(), c_double()
            raw.FPDFText_GetCharBox(tp, i, byref(l), byref(r), byref(b), byref(t))
            e, f = c_float(), raw.FS_MATRIX()
            raw.FPDFTextObj_GetFontSize(obj, byref(e))
            raw.FPDFPageObj_GetMatrix(obj, byref(f))
            size = e.value * (abs(f.d) or abs(f.b) or 1)
            w = raw.FPDFText_GetFontWeight(tp, i)
            add(m, (l.value, b.value, r.value, t.value), ch, size, w >= 600 or style(obj)[0])
            out[(pno, m)]["color"] = style(obj)[1]
        for o in page.get_objects(max_depth=4):
            if o.type != raw.FPDF_PAGEOBJ_TEXT:
                m = raw.FPDFPageObj_GetMarkedContentID(o)
                if m >= 0:
                    try:
                        add(m, o.get_bounds())
                    except pdfium.PdfiumError:
                        pass
    return out


pdf_marks = {}  # id(pdf) -> marks, so callers can split units


def fill(u, marks):
    """Compute text, box and style of a unit from its marks."""
    ms = [marks[m] for m in u.marks if m in marks]
    u.text = re.sub(r"\s+", " ", " ".join(m["text"] for m in ms)).strip()
    u.label_text = " ".join(marks[m]["text"] for m in u.label if m in marks).strip()
    bs = [marks[m]["box"] for m in u.marks + u.label if m in marks and marks[m]["box"]]
    if bs:
        u.bbox = (min(b[0] for b in bs), min(b[1] for b in bs), max(b[2] for b in bs), max(b[3] for b in bs))
    u.size = max([m["size"] for m in ms], default=0)
    n = sum(m["n"] for m in ms)
    u.bold = n > 0 and sum(m["bold"] for m in ms) > n * 0.8
    cs = {m.get("color") for m in ms if m["n"]}
    u.color = cs.pop() if len(cs) == 1 else None
    if u.page < 0:
        u.page = (u.marks or u.label or [(-1, 0)])[0][0]
    return u


def _kids(e):
    k = e.get("/K")
    if k is None:
        return []
    return list(k) if isinstance(k, Array) else [k]


def _attr(e, key):
    a = e.get("/A")
    for d in (a if isinstance(a, Array) else [a] if a is not None else []):
        if isinstance(d, Dictionary) and key in d:
            return d[key]
    return None


def read(path):
    """Return (pikepdf document, units in structure order)."""
    pdf = pikepdf.open(path)
    marks = page_marks(path)
    pdf_marks[id(pdf)] = marks
    pages = {p.obj.objgen: i for i, p in enumerate(pdf.pages)}
    units = []

    def content(e, pg, sink, nested):
        """Collect marks below e into sink; pass nested block elements on."""
        if "/Pg" in e:
            pg = pages.get(e.Pg.objgen, pg)
        for k in _kids(e):
            if isinstance(k, int):
                sink.append((pg, int(k)))
            elif isinstance(k, Dictionary) and k.get("/Type") == Name.MCR:
                sink.append((pages.get(k.Pg.objgen, pg) if "/Pg" in k else pg, int(k.MCID)))
            elif isinstance(k, Dictionary) and "/S" in k:
                if str(k.S)[1:] in BLOCKS:
                    nested.append((k, pg))
                else:
                    content(k, pg, sink, nested)

    def finish(u):
        return fill(u, marks)

    def walk(e, pg):
        if "/Pg" in e:
            pg = pages.get(e.Pg.objgen, pg)
        s = str(e.S)[1:]
        if s == "Table":
            rows, sink = [], []

            def trs(x, pg):
                for k in _kids(x):
                    if not (isinstance(k, Dictionary) and "/S" in k):
                        continue
                    ks = str(k.S)[1:]
                    if ks == "TR":
                        row = []
                        for c in _kids(k):
                            if not (isinstance(c, Dictionary) and "/S" in c):
                                continue
                            ms = []
                            deep(c, pg, ms)
                            sink.extend(ms)
                            t = " ".join(marks[m]["text"] for m in ms if m in marks)
                            row.append((str(c.S) == "/TH", int(_attr(c, "/ColSpan") or 1),
                                        int(_attr(c, "/RowSpan") or 1), re.sub(r"\s+", " ", t).strip(), c))
                        rows.append(row)
                    elif ks == "Caption":
                        walk(k, pg)
                    else:
                        trs(k, pg)

            def deep(x, pg, ms):
                nested = []
                content(x, pg, ms, nested)
                for y, p in nested:
                    deep(y, p, ms)

            at = len(units)
            trs(e, pg)
            u = finish(Unit("Table", marks=sink, rows=rows, element=e))
            before = [x for x in units[at:] if x.bbox and u.bbox and x.bbox[1] < u.bbox[1]]
            units.insert(at + len(before), u)
            return
        if s == "LI":
            lbl, body, nested = [], [], []
            for k in _kids(e):
                if isinstance(k, Dictionary) and k.get("/S") == Name.Lbl:
                    content(k, pg, lbl, nested)
                elif isinstance(k, Dictionary) and "/S" in k:
                    if str(k.S)[1:] in BLOCKS:
                        nested.append((k, pg))
                    else:
                        content(k, pg, body, nested)
            if lbl or body:
                units.append(finish(Unit("LI", marks=body, label=lbl, element=e)))
            for k, p in nested:
                walk(k, p)
            return
        if s in BLOCKS and s != "L":
            sink, nested = [], []
            content(e, pg, sink, nested)
            if s == "Figure":
                for k, p in nested:  # text inside a figure belongs to the figure
                    content(k, p, sink, [])
                nested = []
            if sink:
                role = s if s in ("H1", "H2", "H3", "H4", "H5", "H6", "Caption", "Figure") else \
                    "H1" if s in ("H", "Title") else "P"
                alt = str(e.Alt) if "/Alt" in e else None
                units.append(finish(Unit(role, marks=sink, alt=alt, element=e)))
            for k, p in nested:
                walk(k, p)
            return
        for k in _kids(e):
            if isinstance(k, Dictionary) and "/S" in k:
                walk(k, pg)
            elif not isinstance(k, Dictionary) or "/MCID" in k:
                m = (pg, int(k)) if isinstance(k, int) else (pg, int(k.MCID))
                units.append(finish(Unit("P", marks=[m], element=e)))

    root = pdf.Root.StructTreeRoot
    for k in _kids(root):
        walk(k, 0)
    return pdf, units


def write(pdf, units, out, title=None, lang=None):
    """Rebuild the structure tree from units (roles, order, headers, alt) and save.

    Page content is untouched except that marks of 'Artifact' units are renamed.
    """
    root = pdf.Root.StructTreeRoot
    pages = list(pdf.pages)
    doc = pdf.make_indirect(Dictionary(Type=Name.StructElem, S=Name.Document, P=root))
    doc.K = Array([])
    parents = {}

    def elem(s, parent, marks=(), **kw):
        e = pdf.make_indirect(Dictionary(Type=Name.StructElem, S=Name("/" + s), P=parent, **kw))
        e.K = Array([])
        if marks:
            e.Pg = pages[marks[0][0]].obj
        for p, m in marks:
            e.K.append(Dictionary(Type=Name.MCR, Pg=pages[p].obj, MCID=m))
            parents[(p, m)] = e
        parent.K.append(e)
        return e

    def keep(e, parent):
        """Re-attach an existing element (tables) and index its marks."""
        e.P = parent
        parent.K.append(e)

        def idx(x, pg):
            if "/Pg" in x:
                pg = next(i for i, p in enumerate(pages) if p.obj.objgen == x.Pg.objgen)
            kids = []
            for k in _kids(x):
                if isinstance(k, int):
                    parents[(pg, int(k))] = x
                elif "/MCID" in k:
                    parents[(pg, int(k.MCID))] = x
                elif "/S" in k:
                    if k.S == Name.Caption:
                        continue  # captions are units of their own
                    idx(k, pg)
                kids.append(k)
            x.K = Array(kids)
        idx(e, 0)

    lst, artifacts = None, set()
    for u in units:
        if u.role != "LI":
            lst = None
        if u.role == "Artifact":
            artifacts.update(u.marks + u.label)
        elif u.role == "Table":
            top = 0
            while top < len(u.rows) and all(c[0] for c in u.rows[top]):
                top += 1
            for ri, r in enumerate(u.rows):
                for head, *_, c in r:
                    was = c.S == Name.TH
                    c.S = Name.TH if head else Name.TD
                    if head and not was:
                        scope = Dictionary(O=Name.Table, Scope=Name.Column if ri < top else Name.Row)
                        old = c.get("/A")
                        c.A = scope if old is None else Array([*(old if isinstance(old, Array) else [old]), scope])
            keep(u.element, doc)
        elif u.role == "LI":
            if lst is None:
                lst = elem("L", doc, A=Dictionary(O=Name.List, ListNumbering=Name.Disc if not re.search(
                    r"\d", u.label_text) else Name.Decimal))
            li = elem("LI", lst)
            if u.label:
                elem("Lbl", li, u.label)
            elem("LBody", li, u.marks)
        elif u.role == "Figure":
            kw = {"A": u.element.A} if "/A" in u.element else {}
            if u.alt:
                kw["Alt"] = pikepdf.String(u.alt)
            elem("Figure", doc, u.marks, **kw)
        else:
            elem(u.role, doc, u.label + u.marks)
    root.K = Array([doc])

    # content streams: turn removed marks into artifacts
    for pno, page in enumerate(pages):
        ids = {m for p, m in artifacts if p == pno}
        if not ids:
            continue
        ops = []
        for operands, op in pikepdf.parse_content_stream(page):
            if str(op) == "BDC" and isinstance(operands[1], Dictionary) and operands[1].get("/MCID", -1) in ids:
                ops.append(([Name.Artifact], pikepdf.Operator("BMC")))
            else:
                ops.append((operands, op))
        page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(ops))

    # parent tree: marks per page, everything else (links) kept
    nums = Array([])
    old = {}

    def collect(n):
        if "/Nums" in n:
            for i in range(0, len(n.Nums), 2):
                old[int(n.Nums[i])] = n.Nums[i + 1]
        for k in n.get("/Kids", []):
            collect(k)
    if "/ParentTree" in root:
        collect(root.ParentTree)
    for pno, page in enumerate(pages):
        ids = [m for p, m in parents if p == pno]
        if "/StructParents" in page and ids:
            old[int(page.StructParents)] = pdf.make_indirect(
                Array([parents.get((pno, m)) for m in range(max(ids) + 1)]))
    for k in sorted(old):
        nums.append(k)
        nums.append(old[k])
    root.ParentTree = pdf.make_indirect(Dictionary(Nums=nums))
    if lang:
        pdf.Root.Lang = pikepdf.String(lang)
    if title:
        with pdf.open_metadata(set_pikepdf_as_editor=False) as md:
            md["dc:title"] = title
        pdf.docinfo["/Title"] = pikepdf.String(title)
        pdf.Root.ViewerPreferences = Dictionary(DisplayDocTitle=True)
    pdf.save(out)


if __name__ == "__main__":
    import sys
    for i, u in enumerate(read(sys.argv[1])[1]):
        b = tuple(round(x, 2) for x in u.bbox) if u.bbox else None
        extra = "" if not u.rows else f" {len(u.rows)} rows, TH per row {[sum(c[0] for c in r) for r in u.rows]}"
        print(i, f"p{u.page + 1}", u.role, b, round(u.size, 1), "bold" if u.bold else "", repr(u.full[:70]), u.alt or "", extra)
