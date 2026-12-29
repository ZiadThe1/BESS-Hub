import json, os
from pathlib import Path

data = Path(__file__).resolve().parent.parent / "docs/data"

def load(name):
    path = data / name
    return json.loads(path.read_text(encoding="utf-8")) if path.exists() else []

backlog, seen = load("backlog.json"), set(load("seen.json"))
unfinished = not backlog or any(i["title"] not in seen for i in backlog)
event, cron = os.environ["EVENT"], os.environ.get("CRON", "")

if event == "push":
    mode = "none"
elif event == "schedule" and cron != "0 9 * * *":
    mode = "backfill" if unfinished else "none"
else:
    mode = "daily"
print(f"mode={mode}")