"""Wait until Yahoo's daily bars include the latest US session (first step of the close run).

Lesson of 2026-12-09: the 09:00 MYT run (4 h after the US close) got daily bars only up to 12-07 (Yahoo was also
rate-limiting, HTTP 429). The screen and the paper books were the same as the day before, so it looked like "no update".
Same approach as jlaw-daily-report's tools/wait_data.py: for a few big symbols, compare the date of the last daily bar
with the date of meta regularMarketTime (US Eastern). This handles holidays: on a holiday both dates are the last session.
If they all match, carry on. If not, check again every 5 minutes, up to --max-min (20 in the workflow). Then carry on:
STALE=1 goes to GITHUB_ENV, and the screener / paper engine add the missing day from TradingView (tv_fill.py).
The workflow's "Check the data is current" step fails (watchdog ⚠️ alert) only if TradingView could not fill it either.
Usage: python wait_data.py [--max-min 60] [--every-min 5]
"""
import datetime as dt
import os
import sys
import time
from zoneinfo import ZoneInfo

import yfinance as yf

SYMS = ["QQQ", "SPY", "AAPL", "MSFT", "NVDA"]
ET = ZoneInfo("America/New_York")


def status():
    """Return (all up to date?, details, latest bar date seen)."""
    lag, last_seen = [], None
    for s in SYMS:
        try:
            t = yf.Ticker(s)
            h = t.history(period="5d", interval="1d", auto_adjust=False)
            meta = t.history_metadata or {}
        except Exception as e:
            lag.append(f"{s}: no data ({type(e).__name__})")
            continue
        if h.empty:
            lag.append(f"{s}: no bars")
            continue
        last = h.index[-1].date()
        last_seen = max(last_seen or last, last)
        mt = meta.get("regularMarketTime")
        if mt is None:
            cur = None
        elif hasattr(mt, "tz_convert"):                # newer yfinance returns a pandas Timestamp
            cur = (mt.tz_localize("UTC") if mt.tzinfo is None else mt).tz_convert(ET).date()
        else:
            cur = dt.datetime.fromtimestamp(int(mt), dt.timezone.utc).astimezone(ET).date()
        if cur is None:
            lag.append(f"{s}: no market time")
        elif last < cur:
            lag.append(f"{s}: daily bars end {last}, latest price is {cur}")
    return (not lag), "; ".join(lag) or "daily bars are up to the latest session", last_seen


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    argv = sys.argv[1:]
    max_min = int(argv[argv.index("--max-min") + 1]) if "--max-min" in argv else 60
    every = int(argv[argv.index("--every-min") + 1]) if "--every-min" in argv else 5
    t0 = time.time()
    while True:
        ok, why, last = status()
        waited = (time.time() - t0) / 60
        print(f"[{dt.datetime.now(dt.timezone.utc):%H:%M} UTC, waited {waited:.0f} min] {why}", flush=True)
        if ok or waited + every > max_min:
            break
        time.sleep(every * 60)
    msg = (f"Yahoo daily bars are up to date ({last}; waited {waited:.0f} min)" if ok else
           f"After {waited:.0f} min Yahoo daily bars are still not updated: {why}. Carrying on with old data.")
    print(msg)
    if os.environ.get("GITHUB_STEP_SUMMARY"):
        with open(os.environ["GITHUB_STEP_SUMMARY"], "a", encoding="utf-8") as f:
            f.write(msg + "\n")
    if not ok and os.environ.get("GITHUB_ENV"):
        with open(os.environ["GITHUB_ENV"], "a", encoding="utf-8") as f:
            f.write("STALE=1\n")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
