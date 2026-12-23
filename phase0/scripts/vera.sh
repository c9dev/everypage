#!/bin/sh
# veraPDF PDF/UA-1 failed rules per file. vera.sh VERAPDF_CLI.jar DIR OUT.json
java -Xmx1g -jar "$1" -f ua1 --format json "$2" > "$3.raw" 2>/dev/null
python3 - "$3" <<'P'
import json, sys
from pathlib import Path
raw = json.loads(Path(sys.argv[1] + ".raw").read_text())
out = {}
for j in raw["report"]["jobs"]:
    name = Path(j["itemDetails"]["name"]).stem.removesuffix("_tagged")
    v = j.get("validationResult")
    if not v:
        out[name] = {"error": str(j.get("taskException"))[:200]}
        continue
    v = v[0] if isinstance(v, list) else v
    d = v["details"]
    out[name] = dict(failed_rules=d["failedRules"], failed_checks=d["failedChecks"],
                     rules={f"{r['clause']}-{r['testNumber']}": [r["failedChecks"], r["description"][:110]]
                            for r in d["ruleSummaries"] if r["ruleStatus"] == "FAILED"})
Path(sys.argv[1]).write_text(json.dumps(out, indent=1, sort_keys=True))
Path(sys.argv[1] + ".raw").unlink()
for n in sorted(out):
    print(n, out[n].get("failed_rules"), out[n].get("failed_checks"), out[n].get("error") or {k: x[0] for k, x in out[n]["rules"].items()})
P
