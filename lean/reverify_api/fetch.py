#!/usr/bin/env python3
"""Fetch today's task records for the 54 COVERAGE task ids, politely."""
import json, time, urllib.request, urllib.error, sys
from pathlib import Path

WS = Path("/home/yanshiqwq/.dsh/storages/session-workspaces/20261129-103729-4d0e")
OUT = WS / "handoff/leanproof/reverify_api/json"
OUT.mkdir(parents=True, exist_ok=True)
ids = [l.strip() for l in (WS/"handoff/leanproof/reverify_api/ids.txt").read_text().splitlines() if l.strip()]
log = []
for i, tid in enumerate(ids):
    dest = OUT / f"{tid}.json"
    if dest.exists() and dest.stat().st_size > 100:
        log.append(f"{tid}\tcached"); continue
    url = f"https://www.goldbach.tech/api/task?lemma={tid}"
    delay = 0.7
    for attempt in range(6):
        time.sleep(delay)
        try:
            req = urllib.request.Request(url, headers={"User-Agent": "goldbach-lean-audit/1.0"})
            with urllib.request.urlopen(req, timeout=30) as r:
                body = r.read().decode("utf-8")
                code = r.status
        except urllib.error.HTTPError as e:
            code = e.code; body = e.read().decode("utf-8", "replace")
        except Exception as e:
            code = 0; body = f"ERR {e}"
        if code == 200 and body.strip().startswith("{"):
            dest.write_text(body)
            log.append(f"{tid}\t200\tsaved")
            break
        if code == 429:
            delay = min(30, delay * 2)
            log.append(f"{tid}\t429\tattempt {attempt+1} backoff {delay}")
            continue
        log.append(f"{tid}\t{code}\t{body[:120]}")
        if code in (404,):
            dest.write_text(json.dumps({"__error__": 404, "raw": body}))
            break
        delay = min(10, delay * 2)
    else:
        log.append(f"{tid}\tFAILED")
print("\n".join(log))
print(f"done {len(ids)}")
