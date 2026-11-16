#!/bin/sh
# Save one run of the example brief and take the screenshots used in the project report (docs/img/).
# Needs the web app running on port 8000 and Google Chrome installed.
set -e
cd "$(dirname "$0")/.."
CHROME="/Applications/Google Chrome.app/Contents/MacOS/Google Chrome"
mkdir -p docs/img data/private
[ -f data/private/demo_run.json ] && [ -z "$FRESH" ] || .venv/bin/python - <<'PY'
import json, urllib.request
brief = open("examples/brief_vietnam_e2w.txt").read()
req = urllib.request.Request("http://localhost:8000/api/match", json.dumps({"brief": brief}).encode(), {"Content-Type": "application/json"})
res = json.load(urllib.request.urlopen(req, timeout=600))
res["brief"] = brief
json.dump(res, open("data/private/demo_run.json", "w"))
print("saved demo run:", res["name"], [s["label"] for s in res["slots"]])
PY
shot() { "$CHROME" --headless=new --disable-gpu --hide-scrollbars --force-device-scale-factor=2 --window-size="$3" \
          --virtual-time-budget=8000 --screenshot="docs/img/$1" "http://localhost:8000/$2" >/dev/null 2>&1; echo "docs/img/$1"; }
shot ui_overview.png "?demo=1" 1280,1500
shot ui_results.png "?demo=1&results=1" 1280,1100
shot ui_evidence.png "?demo=1&open=0" 1280,1700
shot ui_weights.png "?demo=1&weights=1" 1280,900
shot ui_guarantee_slot.png "?demo=1&slot=2&open=0" 1280,1700
shot ui_chip_hover.png "?demo=1&results=1&tip=5" 1280,560
