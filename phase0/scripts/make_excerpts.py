"""Cut the real documents down to the tested pages. Usage: make_excerpts.py DOWNLOADS OUTDIR"""
import sys
from pathlib import Path

import pikepdf

SRC = {
    "r1_doj_rule": ("2024-07758.pdf", [7, 11, 36]),
    "r2_noaa_limits": ("2024-07744.pdf", [4, 5]),
    "r3_osha_notice": ("2024-07742.pdf", [1, 2]),
    "r4_logic_mill": ("2301.00200v1.pdf", [1, 5]),
    "r5_hair_disease": ("2301.00122v1.pdf", [3, 5]),
    # holdout: chosen after the AI prompt was frozen
    "h1_malware": ("2301.00153v1.pdf", [5, 8]),
    "h2_concepts": ("2301.00189v1.pdf", [1, 2]),
    "h3_trading": ("2301.00170v1.pdf", [1, 9]),
}


def strip_tags(pdf):
    """Remove the structure tree and every marked-content operator."""
    for k in ("/StructTreeRoot", "/MarkInfo", "/Lang"):
        if k in pdf.Root:
            del pdf.Root[k]
    for page in pdf.pages:
        ops = [(o, op) for o, op in pikepdf.parse_content_stream(page)
               if str(op) not in ("BDC", "BMC", "EMC")]
        page.Contents = pdf.make_stream(pikepdf.unparse_content_stream(ops))
        for k in ("/StructParents", "/Tabs"):
            if k in page:
                del page[k]


for name, (f, pages) in SRC.items():
    pdf = pikepdf.open(Path(sys.argv[1]) / f)
    if "/StructTreeRoot" in pdf.Root:
        print(f"{f} is already tagged: stripping its tags for the test")
        strip_tags(pdf)
    keep = {p - 1 for p in pages}
    for i in reversed(range(len(pdf.pages))):
        if i not in keep:
            del pdf.pages[i]
    for k in ("/Outlines", "/Dests", "/Names", "/OpenAction", "/PageLabels"):
        if k in pdf.Root:
            del pdf.Root[k]
    for page in pdf.pages:  # links pointing at removed pages
        if "/Annots" in page:
            page.Annots = pdf.make_indirect(pikepdf.Array(
                [a for a in page.Annots if a.get("/A") and "/URI" in a.A]))
    pdf.remove_unreferenced_resources()
    pdf.save(Path(sys.argv[2]) / f"{name}.pdf")
