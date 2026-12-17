import json
import os
import urllib.request
from datetime import datetime, timezone

BASE = "https://history.macaumarksix.com/history/macaujc2/y/{}"
years = [datetime.now(timezone.utc).year - 1, datetime.now(timezone.utc).year]
records = {}
for year in years:
    req = urllib.request.Request(BASE.format(year), headers={"User-Agent": "liuhe-zhuge-sync/1.0"})
    with urllib.request.urlopen(req, timeout=25) as response:
        payload = json.load(response)
    rows = payload if isinstance(payload, list) else payload.get("data", [])
    for row in rows:
        issue = str(row.get("expect") or row.get("issue") or "")
        raw = row.get("openCode") or row.get("numbers") or row.get("code") or []
        nums = [int(x) for x in raw] if isinstance(raw, list) else [int(x) for x in str(raw).replace("，", ",").replace(" ", ",").split(",") if x]
        raw_date = str(row.get("openTime") or row.get("date") or "")
        date = raw_date[:10]
        if len(issue) == 7 and issue.isdigit() and len(date) == 10 and len(nums) >= 7 and all(1 <= n <= 49 for n in nums[:7]) and len(set(nums[:7])) == 7:
            records[issue] = {"date": date, "issue": issue, "main": nums[:6], "special": nums[6]}

if not records:
    raise SystemExit("No valid draw records returned; refusing to overwrite dataset")

data = sorted(records.values(), key=lambda x: x["issue"], reverse=True)
path = "draws.json"
content = json.dumps({"source": "history.macaumarksix.com", "updated_at": datetime.now(timezone.utc).isoformat(), "draws": data}, ensure_ascii=False, separators=(",", ":")) + "\n"
old = open(path, encoding="utf-8").read() if os.path.exists(path) else ""
if old != content:
    with open(path, "w", encoding="utf-8") as f:
        f.write(content)
    print(f"Updated {len(data)} draws; latest issue {data[0]['issue']}")
else:
    print(f"No change; latest issue {data[0]['issue']}")
