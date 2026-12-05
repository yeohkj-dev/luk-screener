"""
Martin Luk-style swing screener (daily / weekly version, long only).

What it does, every run:
  1. Market filter  : is QQQ in an uptrend? (GREEN / YELLOW / RED)
  2. Trend filter   : weekly close > weekly 21 EMA, daily 21 > 50 > 150 EMA, 21 EMA rising
  3. Strength filter: relative strength vs QQQ, close within 25% of 52-week high, liquidity
  4. Setup detection: PULLBACK into rising 21 EMA / weekly 9 EMA / AVWAP,
                      UNDERCUT & RECLAIM of 21/50 EMA, INSIDE DAY near support
  5. Trade plan     : buy-stop above today's high, stop below today's/yesterday's low,
                      shares from your account size and % risk

Usage (PowerShell, from this folder):
  python luk_screener.py
  python luk_screener.py --account 20000 --risk 1.0 --max-stop 8
  python luk_screener.py --universe my_list.txt

Output: output/screen_YYYY-MM-DD.html and .csv

Not investment advice. It is a filter to shorten your list; you still review every chart.
"""
import argparse
import datetime as dt
import math
import os
import sys
import warnings

import numpy as np
import pandas as pd
import yfinance as yf

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))


# ---------------------------------------------------------------- helpers
def ema(s, n):
    return s.ewm(span=n, adjust=False).mean()


def to_weekly(df):
    return df.resample("W-FRI").agg(
        {"Open": "first", "High": "max", "Low": "min", "Close": "last", "Volume": "sum"}
    ).dropna()


def avwap(df, anchor_idx):
    """Anchored VWAP from integer position anchor_idx to the end."""
    d = df.iloc[anchor_idx:]
    tp = (d["High"] + d["Low"] + d["Close"]) / 3
    v = d["Volume"].replace(0, np.nan).fillna(1)
    return float((tp * v).cumsum().iloc[-1] / v.cumsum().iloc[-1])


def load_universe(path):
    out = []
    with open(path, encoding="utf-8") as f:
        for line in f:
            t = line.strip().upper()
            if t and not t.startswith("#"):
                out.append(t)
    return list(dict.fromkeys(out))


SECTOR_CACHE = os.path.join(HERE, "sector_cache.json")


def get_sectors(tickers):
    """Sector per ticker from Yahoo, cached in sector_cache.json (edit that file to override)."""
    import json
    cache = {}
    if os.path.exists(SECTOR_CACHE):
        with open(SECTOR_CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    missing = [t for t in tickers if t not in cache]
    if missing:
        print(f"Looking up sectors for {len(missing)} new tickers (cached afterwards) ...")
    for t in missing:
        try:
            info = yf.Ticker(t).info
            if info.get("quoteType") in ("ETF", "MUTUALFUND"):
                cache[t] = "ETF / Commodity"
            else:
                cache[t] = info.get("sector") or "Other"
        except Exception:
            cache[t] = "Other"
    if missing:
        with open(SECTOR_CACHE, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(cache.items())), f, indent=1)
    return {t: cache.get(t, "Other") for t in tickers}


def download(tickers):
    data = yf.download(
        tickers, period="2y", interval="1d", group_by="ticker",
        auto_adjust=True, threads=True, progress=False,
    )
    frames = {}
    for t in tickers:
        try:
            df = data[t] if len(tickers) > 1 else data
            df = df.dropna(subset=["Close"])
            if len(df) >= 200:
                frames[t] = df
        except Exception:
            pass
    return frames


# ---------------------------------------------------------------- market
def market_regime(qqq):
    c = qqq["Close"]
    e21, e50 = ema(c, 21), ema(c, 50)
    w = to_weekly(qqq)
    we21 = ema(w["Close"], 21)
    checks = {
        "QQQ close > daily 21 EMA": c.iloc[-1] > e21.iloc[-1],
        "Daily 21 EMA rising (5d)": e21.iloc[-1] > e21.iloc[-6],
        "Daily 21 EMA > 50 EMA": e21.iloc[-1] > e50.iloc[-1],
        "Weekly close > weekly 21 EMA": w["Close"].iloc[-1] > we21.iloc[-1],
    }
    score = sum(checks.values())
    regime = "GREEN" if score == 4 else ("YELLOW" if score >= 2 else "RED")
    return regime, checks


# ---------------------------------------------------------------- per stock
def analyse(t, df, qqq_ret63, qqq_ret126, args):
    c, h, l, v = df["Close"], df["High"], df["Low"], df["Volume"]
    e9, e21, e50, e150 = ema(c, 9), ema(c, 21), ema(c, 50), ema(c, 150)
    w = to_weekly(df)
    we9, we21 = ema(w["Close"], 9), ema(w["Close"], 21)

    close = float(c.iloc[-1])
    dvol20 = float((c * v).iloc[-20:].mean())

    # ---- hard filters
    if close < args.min_price or dvol20 < args.min_dvol * 1e6:
        return None
    trend = {
        "weekly>w21": w["Close"].iloc[-1] > we21.iloc[-1],
        "w9>w21": we9.iloc[-1] > we21.iloc[-1],
        "21>50>150": e21.iloc[-1] > e50.iloc[-1] > e150.iloc[-1],
        "21 rising": e21.iloc[-1] > e21.iloc[-6],
        "close>50": close > e50.iloc[-1],
    }
    if not all(trend.values()):
        return None

    hi252 = float(h.iloc[-252:].max())
    off_high = close / hi252 - 1
    if off_high < -0.25:
        return None

    ret63 = close / float(c.iloc[-64]) - 1
    ret126 = close / float(c.iloc[-127]) - 1
    rs = 0.6 * (ret63 - qqq_ret63) + 0.4 * (ret126 - qqq_ret126)

    # ---- support levels (for confluence)
    n = len(df)
    look = min(60, n - 1)
    swing_hi_idx = n - look + int(np.argmax(h.iloc[-look:].values))
    swing_lo_idx = n - look + int(np.argmin(l.iloc[-look:].values))
    supports = {
        "D21": float(e21.iloc[-1]),
        "D50": float(e50.iloc[-1]),
        "W9": float(we9.iloc[-1]),
        "W21": float(we21.iloc[-1]),
    }
    if swing_hi_idx < n - 3:
        supports["AVWAP(swing hi)"] = avwap(df, swing_hi_idx)
    if swing_lo_idx < n - 3:
        supports["AVWAP(swing lo)"] = avwap(df, swing_lo_idx)

    today_lo, today_hi = float(l.iloc[-1]), float(h.iloc[-1])
    prev_lo, prev_hi = float(l.iloc[-2]), float(h.iloc[-2])
    tol = args.touch / 100
    touched = [k for k, lv in supports.items()
               if today_lo <= lv * (1 + tol) and close >= lv * (1 - tol)]

    # ---- setups
    setups = []
    recent_hi = float(h.iloc[-10:].max())
    pullback_depth = close / recent_hi - 1
    lower_highs = sum(h.iloc[-i] < h.iloc[-i - 1] for i in range(1, 6))
    if pullback_depth <= -0.03 and lower_highs >= 2 and touched:
        setups.append("PULLBACK")

    for lvl_name, lvl in (("21", e21), ("50", e50)):
        undercut = any(l.iloc[-i] < lvl.iloc[-i] for i in range(1, 4))
        if undercut and close > lvl.iloc[-1] and c.iloc[-1] > c.iloc[-2]:
            setups.append(f"UNDERCUT&RECLAIM {lvl_name}")
            break

    inside = today_hi < prev_hi and today_lo > prev_lo
    near21 = abs(close / e21.iloc[-1] - 1) <= 0.03
    if inside and (near21 or touched):
        setups.append("INSIDE DAY")

    ext21 = close / e21.iloc[-1] - 1
    status = "SETUP" if setups else ("EXTENDED" if ext21 > 0.08 else "WATCH")

    # ---- trade plan
    entry = today_hi * 1.001
    stop = min(today_lo, prev_lo) * 0.998
    stop_pct = (entry - stop) / entry * 100
    risk_dollars = args.account * args.risk / 100
    shares = math.floor(risk_dollars / (entry - stop)) if entry > stop else 0
    max_shares = math.floor(args.account * args.max_pos / 100 / entry)
    capped = shares > max_shares
    shares = min(shares, max_shares)
    pos_pct = shares * entry / args.account * 100
    if status == "SETUP" and stop_pct > args.max_stop:
        status = "SETUP (stop too wide)"

    score = (
        rs * 100
        + len(touched) * 4
        + (6 if setups else 0)
        + (3 if "INSIDE DAY" in setups else 0)
        + off_high * 20
        - max(0, ext21 - 0.08) * 50
    )

    return {
        "Ticker": t,
        "Status": status,
        "Setup": ", ".join(setups),
        "Supports touched": ", ".join(touched),
        "Score": round(score, 1),
        "Close": round(close, 2),
        "RS vs QQQ %": round(rs * 100, 1),
        "3M %": round(ret63 * 100, 1),
        "Off 52w high %": round(off_high * 100, 1),
        "Ext. from D21 %": round(ext21 * 100, 1),
        "Pullback %": round(pullback_depth * 100, 1),
        "$Vol 20d (M)": round(dvol20 / 1e6, 1),
        "Buy-stop": round(entry, 2),
        "Stop": round(stop, 2),
        "Stop %": round(stop_pct, 2),
        "Shares": shares,
        "Position %": round(pos_pct, 1) if shares else 0,
        "Size capped": "yes" if capped else "",
        "D21": round(supports["D21"], 2),
        "D50": round(supports["D50"], 2),
        "W9": round(supports["W9"], 2),
    }


# ---------------------------------------------------------------- report
def write_html(path, df, regime, checks, args, asof, skipped):
    colour = {"GREEN": "#1a7f37", "YELLOW": "#b08800", "RED": "#cf222e"}[regime]
    advice = {
        "GREEN": "Market in uptrend: normal size, up to 4-6 positions.",
        "YELLOW": "Mixed market: half size, 1-3 positions, only A+ setups.",
        "RED": "Market downtrend: stay in cash (his shorts need intraday management).",
    }[regime]
    chk = "".join(f"<li>{'✅' if ok else '❌'} {k}</li>" for k, ok in checks.items())

    def table(sub, title, note):
        if sub.empty:
            return f"<h2>{title}</h2><p class='muted'>None today.</p>"
        rows = []
        for _, r in sub.iterrows():
            link = f"https://www.tradingview.com/chart/?symbol={r['Ticker']}"
            cells = "".join(
                f"<td>{('<a href=' + link + ' target=_blank>' + str(r[c]) + '</a>') if c == 'Ticker' else r[c]}</td>"
                for c in sub.columns
            )
            rows.append(f"<tr>{cells}</tr>")
        head = "".join(f"<th>{c}</th>" for c in sub.columns)
        return (f"<h2>{title} <span class='muted'>({len(sub)})</span></h2><p class='muted'>{note}</p>"
                f"<div class='wrap'><table><thead><tr>{head}</tr></thead><tbody>{''.join(rows)}</tbody></table></div>")

    def sector_summary(d):
        if d.empty:
            return ""
        g = (d.groupby("Sector")
             .agg(n=("Ticker", "size"), rs=("RS vs QQQ %", "mean"),
                  setups=("Status", lambda s: s.str.startswith("SETUP").sum()))
             .sort_values(["n", "rs"], ascending=False))
        rows = "".join(
            f"<tr><td>{s}</td><td>{int(r.n)}</td><td>{int(r.setups)}</td><td>{r.rs:.1f}</td></tr>"
            for s, r in g.iterrows())
        return ("<h2>Sector leadership</h2><p class='muted'>Where the strong stocks are clustering. "
                "He prefers names from leading groups, and the sector ETF at support too.</p>"
                "<table><thead><tr><th>Sector</th><th>Stocks in trend</th><th>Setups</th>"
                f"<th>Avg RS vs QQQ %</th></tr></thead><tbody>{rows}</tbody></table>")

    def grouped_watch(sub, cols):
        if sub.empty:
            return "<h2>Watchlist by sector</h2><p class='muted'>None today.</p>"
        order = sub.groupby("Sector")["Score"].agg(["size", "mean"]).sort_values(
            ["size", "mean"], ascending=False).index
        parts = [f"<h2>Watchlist by sector <span class='muted'>({len(sub)})</span></h2>"
                 "<p class='muted'>Strong trend, no entry yet. EXTENDED = more than 8% above daily 21 EMA, "
                 "wait for a pullback. WATCH = in trend, not at support yet.</p>"]
        for sec in order:
            g = sub[sub["Sector"] == sec][cols]
            parts.append(table(g, f"<span class='sec'>{sec}</span>", "").replace("<h2>", "<h3>").replace("</h2>", "</h3>"))
        return "".join(parts)

    setup_cols = ["Ticker", "Sector", "Status", "Setup", "Supports touched", "Score", "Close", "Buy-stop", "Stop",
                  "Stop %", "Shares", "Position %", "Size capped", "RS vs QQQ %", "Off 52w high %",
                  "Ext. from D21 %", "Pullback %", "$Vol 20d (M)"]
    watch_cols = ["Ticker", "Status", "Score", "Close", "RS vs QQQ %", "3M %", "Off 52w high %",
                  "Ext. from D21 %", "D21", "D50", "W9", "$Vol 20d (M)"]

    setups = df[df["Status"].str.startswith("SETUP")][setup_cols] if not df.empty else df
    watch = df[df["Status"].isin(["WATCH", "EXTENDED"])] if not df.empty else df

    html = f"""<!DOCTYPE html><html><head><meta charset="utf-8"><title>Luk screener {asof}</title>
<style>
body{{font-family:system-ui,Segoe UI,Arial,sans-serif;margin:24px;color:#1f2328;background:#fff}}
h1{{margin:0 0 4px}} .muted{{color:#656d76;font-size:13px}}
.regime{{display:inline-block;padding:6px 14px;border-radius:6px;color:#fff;font-weight:700;background:{colour}}}
.wrap{{overflow-x:auto}} table{{border-collapse:collapse;font-size:13px;margin-bottom:24px}}
th,td{{border-bottom:1px solid #d0d7de;padding:5px 8px;text-align:right;white-space:nowrap}}
th{{background:#f6f8fa;position:sticky;top:0}} td:first-child,td:nth-child(2),td:nth-child(3),td:nth-child(4){{text-align:left}}
h3{{margin:18px 0 6px;font-size:15px}} .sec{{border-left:4px solid #0969da;padding-left:8px}}
a{{color:#0969da;text-decoration:none;font-weight:600}} ul{{margin:6px 0 16px}}
.box{{background:#f6f8fa;border:1px solid #d0d7de;border-radius:6px;padding:10px 14px;font-size:13px;max-width:900px}}
</style></head><body>
<h1>Martin Luk-style swing screener</h1>
<div class="muted">Data as of {asof} close · account ${args.account:,.0f} · risk {args.risk}% per trade
 · max stop {args.max_stop}% · max position {args.max_pos}% · {len(df)} stocks passed trend filters ({skipped} tickers had no data)</div>
<h2>Market: <span class="regime">{regime}</span></h2><p>{advice}</p><ul>{chk}</ul>
{table(setups, "Actionable setups", "Place a buy-stop at 'Buy-stop' for tomorrow; if it doesn't trigger, cancel. Stop = below today's/yesterday's low. Check the chart: weekly first, then daily.")}
{sector_summary(df)}
{grouped_watch(watch, watch_cols)}
<div class="box"><b>Exit rules (manual):</b> sell ~1/3 into strength at +2-3R or a big gap up; sell the rest on a daily close below the 21 EMA
(use the 9 EMA if the stock is very extended). Cut risk per trade after 3-4 losses in a row; size from your starting equity, not peaks.
<br><br>This is a filter, not advice. Always review the chart before placing an order.</div>
</body></html>"""
    with open(path, "w", encoding="utf-8") as f:
        f.write(html)


# ---------------------------------------------------------------- main
def main():
    p = argparse.ArgumentParser(description="Martin Luk-style daily/weekly swing screener")
    p.add_argument("--universe", default=os.path.join(HERE, "universe.txt"))
    p.add_argument("--account", type=float, default=10000)
    p.add_argument("--risk", type=float, default=1.0, help="%% of account risked per trade")
    p.add_argument("--max-stop", type=float, default=8.0, help="max stop distance %%")
    p.add_argument("--max-pos", type=float, default=25.0, help="max position size %% of account")
    p.add_argument("--min-price", type=float, default=10.0)
    p.add_argument("--min-dvol", type=float, default=20.0, help="min 20-day avg dollar volume, $M")
    p.add_argument("--touch", type=float, default=1.5, help="%% tolerance for 'touching' a support")
    p.add_argument("--benchmark", default="QQQ")
    args = p.parse_args()

    tickers = load_universe(args.universe)
    print(f"Downloading {len(tickers)} tickers + {args.benchmark} ...")
    frames = download(tickers + [args.benchmark])
    if args.benchmark not in frames:
        sys.exit("Could not download benchmark data. Check your internet connection.")
    qqq = frames.pop(args.benchmark)
    regime, checks = market_regime(qqq)
    qc = qqq["Close"]
    q63, q126 = qc.iloc[-1] / qc.iloc[-64] - 1, qc.iloc[-1] / qc.iloc[-127] - 1

    rows, skipped = [], len([t for t in tickers if t not in frames])
    for t, df in frames.items():
        try:
            r = analyse(t, df, q63, q126, args)
            if r:
                rows.append(r)
        except Exception as e:
            print(f"  {t}: skipped ({e})")

    out = pd.DataFrame(rows)
    if not out.empty:
        sectors = get_sectors(list(out["Ticker"]))
        out.insert(1, "Sector", out["Ticker"].map(sectors))
        order = {"SETUP": 0, "SETUP (stop too wide)": 1, "WATCH": 2, "EXTENDED": 3}
        out["_o"] = out["Status"].map(order)
        out = out.sort_values(["_o", "Score"], ascending=[True, False]).drop(columns="_o")

    asof = qqq.index[-1].strftime("%Y-%m-%d")
    os.makedirs(os.path.join(HERE, "output"), exist_ok=True)
    base = os.path.join(HERE, "output", f"screen_{asof}")
    out.to_csv(base + ".csv", index=False)
    write_html(base + ".html", out, regime, checks, args, asof, skipped)
    import json
    with open(base + ".json", "w", encoding="utf-8") as f:
        json.dump({"asof": asof, "regime": regime,
                   "checks": {k: bool(v) for k, v in checks.items()},
                   "in_trend": int(len(out)), "account": args.account, "risk": args.risk}, f, indent=1)

    print(f"\nMarket ({args.benchmark}): {regime}")
    for k, ok in checks.items():
        print(f"  {'OK ' if ok else 'NO '} {k}")
    if not out.empty:
        s = out[out["Status"].str.startswith("SETUP")]
        print(f"\n{len(out)} in trend, {len(s)} setups:")
        if not s.empty:
            print(s[["Ticker", "Setup", "Buy-stop", "Stop", "Stop %", "Shares", "Score"]].to_string(index=False))
    print(f"\nReport: {base}.html")


if __name__ == "__main__":
    main()
