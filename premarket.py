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
            "Ticker": r["Ticker"], "Sector": r.get("Sector", ""), "Setup": r["Setup"],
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

    colours = {"GAP ABOVE": "#b08800", "TRIGGER": "#1a7f37", "NEAR": "#0969da",
               "WAITING": "#656d76", "INVALID": "#cf222e"}
    if pm.empty:
        body = "<p>No setups from the last close to check.</p>"
    else:
        head = "".join(f"<th>{c}</th>" for c in pm.columns)
        trs = []
        for _, r in pm.iterrows():
            tds = "".join(
                f"<td style='color:{colours[r[c]]};font-weight:700'>{r[c]}</td>" if c == "Action"
                else f"<td>{r[c]}</td>" for c in pm.columns)
            trs.append(f"<tr>{tds}</tr>")
        body = f"<table><thead><tr>{head}</tr></thead><tbody>{''.join(trs)}</tbody></table>"
    gap_txt = "n/a" if qqq_gap is None else f"{qqq_gap:+.2f}%"
    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Pre-market {stamp}</title>
<style>body{{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:24px;color:#1f2328}}
table{{border-collapse:collapse;font-size:13px}} th,td{{border-bottom:1px solid #d0d7de;padding:5px 8px;text-align:right}}
th{{background:#f6f8fa}} td:nth-child(-n+3){{text-align:left}} .muted{{color:#656d76;font-size:13px}}</style></head><body>
<h1>Pre-market check</h1><div class="muted">Run {info['run_utc']} · setups from {summary['asof']} close ·
market regime {summary['regime']} · QQQ pre-market {gap_txt}</div>
<h2>Setups</h2>{body}
<p class="muted">GAP ABOVE: don't chase, wait for an intraday pullback or 5-min high break. TRIGGER: fills near open.
NEAR: likely triggers early. WAITING: order stays. INVALID: below stop, cancel.</p></body></html>"""
    with open(base + ".html", "w", encoding="utf-8") as f:
        f.write(html)
    print(f"QQQ pre-market: {gap_txt}")
    print(pm.to_string(index=False) if not pm.empty else "No setups to check.")
    print(f"Report: {base}.html")


if __name__ == "__main__":
    main()
