"""Relay timer: starts screener.yml on time.

Since 2026-11-27 GitHub's own cron often runs 5-13 hours late or not at all, but "Run workflow"
(workflow_dispatch) starts at once. So, as in the owner's other repos (jlaw-daily-report, daily-stock-brief ...):

  Each leg runs about 5 h 40 min and checks SCHEDULE every minute. When a slot is due and that mode has not run yet,
  it presses screener.yml's "Run workflow" with the built-in GITHUB_TOKEN (mode=close|premarket, source=timer).
  Before the leg ends it presses its own "Run workflow" to hand over. GitHub's cron in relay.yml only restarts
  the relay if it breaks; the cron in screener.yml is the backup and skips itself if the relay already ran.

Error alerts: the watchdog in yeohkj-dev/jlaw-daily-report (.github/watchdog.py) watches this repo's runs and this relay.
GitHub docs: events made with GITHUB_TOKEN don't start workflows, except workflow_dispatch and repository_dispatch.
Usage: python .github/relay.py            (on GitHub)
       python .github/relay.py --dry-run  (locally: shows what it would do, presses nothing; no token needed)
"""
import datetime as dt
import json
import os
import sys
import time
import urllib.parse
import urllib.request
from zoneinfo import ZoneInfo

REPO = os.environ.get("GITHUB_REPOSITORY", "yeohkj-dev/luk-screener")
TOKEN = os.environ.get("GITHUB_TOKEN", "")
DRY = "--dry-run" in sys.argv
RUN_MIN = 340            # minutes per leg (a GitHub job may run at most 6 hours)
MYT = ZoneInfo("Asia/Kuala_Lumpur")
MON_FRI, TUE_SAT = (0, 1, 2, 3, 4), (1, 2, 3, 4, 5)

# (workflow, mode, time zone, weekdays (0 = Mon), ["HH:MM"...], minutes after the slot it may still press,
#  minutes before the slot a run of the same mode counts as already done)
SCHEDULE = [
    ("screener.yml", "close", MYT, TUE_SAT, ["09:00"], 600, 60),       # close screen + paper trading (previous US session)
    ("screener.yml", "premarket", MYT, MON_FRI, ["21:00"], 60, 30),   # pre-market check (08:00 EST / 09:00 EDT)
]


def api(method, path, body=None):
    req = urllib.request.Request(f"https://api.github.com/repos/{REPO}{path}", method=method,
                                 data=json.dumps(body).encode() if body is not None else None,
                                 headers={"Accept": "application/vnd.github+json", "X-GitHub-Api-Version": "2022-11-28",
                                          "User-Agent": "relay", **({"Authorization": f"Bearer {TOKEN}"} if TOKEN else {})})
    with urllib.request.urlopen(req, timeout=30) as r:
        txt = r.read().decode()
        return json.loads(txt) if txt else {}


def ran_since(wf, mode, since_utc, until_utc):
    """Was a run of this workflow and mode created between since_utc and until_utc (cron, manual or relay)?
    The mode is in each run's name (screener.yml sets run-name to 'Luk screener · <mode>')."""
    rng = urllib.parse.quote(f"{since_utc:%Y-%m-%dT%H:%M:%SZ}..{until_utc:%Y-%m-%dT%H:%M:%SZ}")
    d = api("GET", f"/actions/workflows/{wf}/runs?per_page=20&created={rng}")
    return any(r.get("display_title", "").endswith(mode) for r in d.get("workflow_runs", []))


def dispatch(wf, inputs=None):
    if DRY:
        print(f"    [dry-run] would press Run workflow on {wf} {inputs or ''}", flush=True)
        return
    api("POST", f"/actions/workflows/{wf}/dispatches", {"ref": "main", **({"inputs": inputs} if inputs else {})})
    print(f"    pressed Run workflow on {wf} {inputs or ''}", flush=True)


def due_slots(now_utc):
    """Slots that are due and still inside their window: [(workflow, mode, slot UTC, lookback minutes)]."""
    out = []
    for wf, mode, tz, days, times, window, lookback in SCHEDULE:
        local = now_utc.astimezone(tz)
        for back in (0, 1):                                   # today and yesterday (windows that cross midnight)
            day = local.date() - dt.timedelta(days=back)
            if day.weekday() not in days:
                continue
            for t in times:
                hh, mm = map(int, t.split(":"))
                slot = dt.datetime(day.year, day.month, day.day, hh, mm, tzinfo=tz).astimezone(dt.timezone.utc)
                if slot <= now_utc <= slot + dt.timedelta(minutes=window):
                    out.append((wf, mode, slot, lookback))
    return out


def tick(now_utc, done):
    for wf, mode, slot, lookback in due_slots(now_utc):
        key = (wf, mode, slot)
        if key in done:
            continue
        try:
            when = f"{now_utc:%H:%M}Z {mode} slot {slot.astimezone(MYT):%m-%d %H:%M} MYT"
            if ran_since(wf, mode, slot - dt.timedelta(minutes=lookback), now_utc + dt.timedelta(minutes=1)):
                print(f"{when}: already ran, nothing to do", flush=True)
            else:
                print(f"{when}: not run yet, starting it", flush=True)
                dispatch(wf, {"mode": mode, "source": "timer"})
            done.add(key)
        except Exception as e:                               # GitHub API hiccup: try again next minute
            print(f"{now_utc:%H:%M}Z {wf} {mode}: GitHub API error {type(e).__name__} {e}; retrying next minute", flush=True)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    start, done = time.time(), set()
    print(f"Relay start: {REPO}, up to {RUN_MIN} min" + (" (dry-run)" if DRY else ""), flush=True)
    while True:
        tick(dt.datetime.now(dt.timezone.utc).replace(second=0, microsecond=0), done)
        if DRY or (time.time() - start) / 60 >= RUN_MIN:
            break
        time.sleep(60 - time.time() % 60 + 1)                # first second of the next minute
    if not DRY:
        try:
            dispatch("relay.yml")                             # hand over: next leg starts now (same group queues, no overlap)
        except Exception as e:
            print("Hand-over failed:", e, "(relay.yml's cron will restart it)", flush=True)
            return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
