"""Fill in the latest US session from TradingView when Yahoo's daily bars are behind.

Why: on 2026-12-09 at 09:00 MYT Yahoo (rate-limited, HTTP 429) still served daily bars only up to 12-07, so the screen and
the paper books repeated the previous day. TradingView's screener endpoint (scanner.tradingview.com, free, no login; the
owner's jlaw-daily-report repo uses it too) gives each stock's open / high / low / close / volume for the latest session.
Yahoo stays the source of history (TradingView has no official history API); this only adds the one missing bar.

Rules (kept simple and safe):
- Only for US tickers (no '.' suffix such as .KL / .HK). Yahoo 'BRK-B' = TradingView 'BRK.B'.
- Never while a US regular session is in progress (Mon-Fri 09:30-16:15 ET): then TradingView's "close" is a live price.
- Session date = the latest trading day (weekday, not in HOLIDAYS) whose 16:00 ET close has passed. A bar is added only when Yahoo's last bar is older
  than that date AND TradingView's prices differ from Yahoo's last bar (on a market holiday they are the same, so no
  fake bar is added).
Usage from code: fill_latest(frames)  -> (number of tickers filled, session date or None)
Check by hand:   python tv_fill.py QQQ U PYPL
"""
import datetime as dt
import json
import sys
import urllib.request
from zoneinfo import ZoneInfo

import pandas as pd

SCAN = "https://scanner.tradingview.com/america/scan"
ET = ZoneInfo("America/New_York")
COLS = ["name", "exchange", "type", "open", "high", "low", "close", "volume"]
MAIN_EXCHANGES = ("NASDAQ", "NYSE", "AMEX", "CBOE")
# NYSE full-day holidays (add the next year's list each December). The price check below also guards unknown holidays.
HOLIDAYS = {dt.date.fromisoformat(d) for d in (
    "2026-01-01", "2026-01-19", "2026-02-16", "2026-04-03", "2026-05-25", "2026-06-19", "2026-07-03", "2026-09-07",
    "2026-11-26", "2026-12-25",
    "2027-01-01", "2027-01-18", "2027-02-15", "2027-03-26", "2027-05-31", "2027-06-18", "2027-07-05", "2027-09-06",
    "2027-11-25", "2027-12-24")}


def session_date(now=None):
    """Latest weekday whose regular session has closed; None while a session is in progress."""
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(ET)
    t = now.time()
    trading = lambda d: d.weekday() < 5 and d not in HOLIDAYS
    if trading(now.date()) and dt.time(9, 30) <= t < dt.time(16, 15):
        return None
    d = now.date()
    if not trading(d) or t < dt.time(9, 30):              # weekend/holiday, or before today's open: the last session was earlier
        d -= dt.timedelta(days=1)
    while not trading(d):
        d -= dt.timedelta(days=1)
    return d


def last_complete_session(now=None):
    """The latest session whose 16:00 ET close has passed (during a session: the previous trading day)."""
    d = session_date(now)
    if d is not None:
        return d
    now = (now or dt.datetime.now(dt.timezone.utc)).astimezone(ET)
    d = now.date() - dt.timedelta(days=1)
    while d.weekday() >= 5 or d in HOLIDAYS:
        d -= dt.timedelta(days=1)
    return d


def drop_partial(frames, now=None, log=print):
    """Remove an unfinished bar (today's session still trading). 2026-12-10: GitHub's backup cron ran the close screen
    14 h late, 1 h into the US session; Yahoo's half-day bar was treated as the 12-10 close and the paper books acted on it."""
    last = last_complete_session(now)
    n = 0
    for t, df in list(frames.items()):
        if len(df) and df.index[-1].date() > last:
            frames[t] = df[[d.date() <= last for d in df.index]]
            n += 1
    if n:
        log(f"Dropped an unfinished session bar (after {last}) for {n} tickers: the US market is still open.")
    return n


def tv_symbol(t):
    return t.replace("-", ".")


def latest_bars(tickers, timeout=30):
    """{yahoo ticker: {open, high, low, close, volume}} from TradingView (main US exchanges only)."""
    us = [t for t in tickers if "." not in t]
    if not us:
        return {}
    want = {tv_symbol(t): t for t in us}
    body = {"filter": [{"left": "name", "operation": "in_range", "right": list(want)}],
            "markets": ["america"], "columns": COLS, "range": [0, len(want) * 4]}
    req = urllib.request.Request(SCAN, data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json", "User-Agent": "Mozilla/5.0"})
    data = json.loads(urllib.request.urlopen(req, timeout=timeout).read())["data"]
    out = {}
    for row in data:
        r = dict(zip(COLS, row["d"]))
        t = want.get(r["name"])
        if not t or t in out or r["exchange"] not in MAIN_EXCHANGES:
            continue
        if None in (r["open"], r["high"], r["low"], r["close"]):
            continue
        out[t] = {k: float(r[k]) for k in ("open", "high", "low", "close")} | {"volume": float(r["volume"] or 0)}
    return out


def _same(a, b):
    return abs(a - b) <= max(0.0051, abs(b) * 0.0005)


def fill_latest(frames, now=None, log=print):
    """Append TradingView's latest session to each Yahoo frame that is missing it. Frames are pandas DataFrames with a
    DatetimeIndex and columns Open/High/Low/Close/Volume (an 'Adj Close' column, if present, gets the close).
    Changes frames in place. Returns (number filled, session date or None)."""
    day = session_date(now)
    if day is None:
        log("TradingView fill: a US session is in progress; not filling.")
        return 0, None
    behind = [t for t, df in frames.items() if len(df) and df.index[-1].date() < day]
    if not behind:
        return 0, None
    try:
        tv = latest_bars(behind)
    except Exception as e:
        log(f"TradingView fill: request failed ({type(e).__name__} {e}); keeping Yahoo data as it is.")
        return 0, None
    n, holiday_like = 0, 0
    for t in behind:
        b = tv.get(t)
        if not b:
            continue
        df = frames[t]
        last = df.iloc[-1]
        if all(_same(b[k], float(last[k.capitalize()])) for k in ("open", "high", "low", "close")):
            holiday_like += 1             # same prices as Yahoo's last bar: no new session (holiday), nothing to add
            continue
        row = {c: float("nan") for c in df.columns}
        row.update({"Open": b["open"], "High": b["high"], "Low": b["low"], "Close": b["close"], "Volume": b["volume"]})
        if "Adj Close" in df.columns:
            row["Adj Close"] = b["close"]
        ts = pd.Timestamp(day)
        if df.index.tz is not None:
            ts = ts.tz_localize(df.index.tz)
        frames[t] = pd.concat([df, pd.DataFrame([row], index=pd.DatetimeIndex([ts], name=df.index.name))])
        n += 1
    log(f"TradingView fill: Yahoo was behind for {len(behind)} tickers; added {day} from TradingView for {n}"
        + (f" ({holiday_like} unchanged, looks like a market holiday)" if holiday_like else "") + ".")
    return n, (day if n else None)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    syms = sys.argv[1:] or ["QQQ", "SPY", "AAPL"]
    print("Session date:", session_date())
    for t, b in latest_bars(syms).items():
        print(f"{t:6} O {b['open']:>10.2f} H {b['high']:>10.2f} L {b['low']:>10.2f} C {b['close']:>10.2f} V {b['volume']:>12,.0f}")
