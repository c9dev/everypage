"""Check that tagging changed neither the visible page nor its text. same.py ORIGINAL_DIR TAGGED_DIR"""
import sys
from pathlib import Path

import pypdfium2 as pdfium
from PIL import ImageChops

bad = 0
for f in sorted(Path(sys.argv[1]).glob("*.pdf")):
    g = Path(sys.argv[2]) / f"{f.stem}_tagged.pdf"
    if not g.exists():
        continue
    a, b = pdfium.PdfDocument(f), pdfium.PdfDocument(g)
    assert len(a) == len(b)
    for i in range(len(a)):
        d = ImageChops.difference(*[x[i].render(scale=2).to_pil().convert("RGB") for x in (a, b)])
        text = "".join(a[i].get_textpage().get_text_bounded().split()) == \
            "".join(b[i].get_textpage().get_text_bounded().split())  # Accessure drops some trailing spaces
        if d.getbbox() or not text:
            bad += 1
            print(f"{f.stem} page {i + 1}: pixels {'differ, max ' + str(max(e[1] for e in d.getextrema())) if d.getbbox() else 'same'}, text {'same' if text else 'differs'}")
print("pages changed:", bad)
