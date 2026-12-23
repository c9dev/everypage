"""Score every document in a folder of *_tagged.pdf. score_all.py DIR OUT.json [RATINGS.json]"""
import json
import sys
from collections import Counter
from pathlib import Path

from evaluate import score

ratings = json.loads(Path(sys.argv[3]).read_text()) if len(sys.argv) > 3 else None
res, agg = {}, Counter()
for t in sorted((Path(__file__).parent.parent / "truth").glob("*_*.txt")):
    f = Path(sys.argv[1]) / f"{t.stem}_tagged.pdf"
    if f.exists():
        r = res[t.stem] = score(f, t, ratings)
        agg.update(r["counts"])
        print(f"{t.stem:18} total {r['total']:3}  structure {r['structure']:3}  {r['counts']}")
print("ALL", sum(r["total"] for r in res.values()), "structure", sum(r["structure"] for r in res.values()), dict(agg))
Path(sys.argv[2]).write_text(json.dumps(res, indent=1, ensure_ascii=False))
