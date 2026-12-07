"""
Pre-market check for the setups found at the last close.

Reads the latest output/screen_*.csv, gets each setup's pre-market price, and says
what will happen to the buy-stop at the open:
  GAP ABOVE  - opens more than 3% above the buy-stop: don't chase, wait for an intraday pullback
  TRIGGER    - opens 0-3% above the buy-stop: the order fills near the open
  NEAR       - within 1% below the buy-stop: likely to trigger early
  WAITING    - below the buy-stop: order stays, may not trigger
  INVALID    - pre-market price is below the stop: cancel the order

Usage:  python premarket.py
Output: output/premarket_YYYY-MM-DD.html / .csv / .json
"""
import datetime as dt
import glob
import json
import os
import sys
import warnings

import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
OUT = os.path.join(HERE, "output")


def latest(pattern):
    files = sorted(glob.glob(os.path.join(OUT, pattern)))
    return files[-1] if files else None


def premarket_price(t):
    """Last traded price including pre/post market, plus previous regular close."""
    h = yf.Ticker(t).history(period="5d", interval="5m", prepost=True)
    d = yf.Ticker(t).history(period="5d", interval="1d")
    if h.empty or d.empty:
        return None, None
    return float(h["Close"].iloc[-1]), float(d["Close"].iloc[-1])


def classify(pre, buy, stop):
    if pre < stop:
        return "INVALID"
    d = pre / buy - 1
    if d > 0.03:
        return "GAP ABOVE"
    if d >= 0:
        return "TRIGGER"
    if d >= -0.01:
        return "NEAR"
    return "WAITING"


def main():
    csv = latest("screen_*.csv")
    if not csv:
        sys.exit("No screen_*.csv found. Run luk_screener.py first.")
    screen = pd.read_csv(csv)
    with open(csv.replace(".csv", ".json"), encoding="utf-8") as f:
        summary = json.load(f)
    setups = screen[screen["Status"].astype(str).str.startswith("SETUP")]

    q_pre, q_close = premarket_price("QQQ")
    qqq_gap = (q_pre / q_close - 1) * 100 if q_pre else None

    rows = []
    for _, r in setups.iterrows():
        try:
            pre, close = premarket_price(r["Ticker"])
        except Exception:
            pre = None
        if pre is None:
            continue
        rows.append({
            "Ticker": r["Ticker"], "Sector": r.get("Sector", ""), "Industry": r.get("Industry", ""), "Setup": r["Setup"],
            "Prev close": round(close, 2), "Pre-market": round(pre, 2),
            "Gap %": round((pre / close - 1) * 100, 2),
            "Buy-stop": r["Buy-stop"], "Stop": r["Stop"],
            "vs Buy-stop %": round((pre / r["Buy-stop"] - 1) * 100, 2),
            "Action": classify(pre, r["Buy-stop"], r["Stop"]),
            "Shares": r["Shares"],
        })
    pm = pd.DataFrame(rows)

    now = dt.datetime.now(dt.timezone.utc)
    stamp = now.strftime("%Y-%m-%d")
    base = os.path.join(OUT, f"premarket_{stamp}")
    pm.to_csv(base + ".csv", index=False)
    info = {"run_utc": now.strftime("%Y-%m-%d %H:%M UTC"), "screen_asof": summary["asof"],
            "regime": summary["regime"], "qqq_gap": None if qqq_gap is None else round(qqq_gap, 2),
            "n_setups": int(len(setups))}
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump(info, f, indent=1)

    from html import escape as E
    from theme import page, tv_url, signed
    meaning = {"GAP ABOVE": ("warn", "⏫ Gap above — don't chase; wait for an intraday pullback"),
               "TRIGGER": ("ok", "✅ Fills near the open"),
               "NEAR": ("info", "🔵 Within 1% — likely triggers early"),
               "WAITING": ("", "⏸ Below buy-stop — order stays"),
               "INVALID": ("no", "❌ Below stop — cancel the order")}
    gap_txt = "n/a" if qqq_gap is None else f"{qqq_gap:+.2f}%"
    reg = summary["regime"]
    parts = [f"""<h1>Pre-market check</h1>
<div class='sub'>Run {info['run_utc']} · setups from the {summary['asof']} close</div>
<div class='kpis'>
 <div class='card kpi'><div class='l'>Market regime</div><div class='v'><span class='pill {'ok' if reg == 'GREEN' else 'warn' if reg == 'YELLOW' else 'no'}' style='font-size:16px'>{reg}</span></div></div>
 <div class='card kpi'><div class='l'>QQQ pre-market</div><div class='v'>{signed(qqq_gap) if qqq_gap is not None else 'n/a'}</div></div>
 <div class='card kpi'><div class='l'>Setups checked</div><div class='v'>{len(pm)}</div></div>
</div><h2>🌅 Setups vs buy-stop</h2>"""]
    if pm.empty:
        parts.append("<div class='card empty'>No setups from the last close to check.</div>")
    else:
        cards = []
        for _, r in pm.iterrows():
            cls, txt = meaning[r["Action"]]
            cards.append(f"""<div class='card setup'>
  <div class='top'><div><a class='tk' href='{tv_url(r['Ticker'])}' target='_blank'>{E(str(r['Ticker']))}</a>
    <div class='ind'>{E(str(r['Sector']))} · {E(str(r['Industry']))}</div></div>
    <span class='pill {cls}'>{r['Action']}</span></div>
  <div class='ind'>{E(str(r['Setup']))}</div>
  <div class='plan'>
    <div><div class='l'>Pre-market</div><div class='v'>{r['Pre-market']} <span style='font-size:12px'>{signed(r['Gap %'])}</span></div></div>
    <div><div class='l'>Prev close</div><div class='v'>{r['Prev close']}</div></div>
    <div><div class='l'>Buy above</div><div class='v'>{r['Buy-stop']} <span style='font-size:12px'>{signed(r['vs Buy-stop %'])}</span></div></div>
    <div><div class='l'>Stop loss</div><div class='v'>{r['Stop']}</div></div>
  </div>
  <div style='font-weight:600'>{txt}</div>
</div>""")
        parts.append(f"<div class='grid'>{''.join(cards)}</div>")
    parts.append("<div class='card foot'>Prices include extended-hours trades from Yahoo and can be thin before 8am ET. "
                 "Not investment advice.</div>")
    html = page(f"Pre-market {stamp}", "".join(parts), root="", active="premarket.html")
    with open(base + ".html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"QQQ pre-market: {gap_txt}")
    print(pm.to_string(index=False) if not pm.empty else "No setups to check.")
    print(f"Report: {base}.html")


if __name__ == "__main__":
    main()
