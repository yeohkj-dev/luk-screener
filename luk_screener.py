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

from tv_fill import drop_partial, fill_latest

TV_FILLED = 0   # tickers whose latest bar came from TradingView (set by download())

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)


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
    """{ticker: (sector, industry)} from Yahoo, cached in sector_cache.json (edit that file to override)."""
    import json
    cache = {}
    if os.path.exists(SECTOR_CACHE):
        with open(SECTOR_CACHE, encoding="utf-8") as f:
            cache = json.load(f)
    # old cache format stored only the sector string: refetch those to get the industry
    missing = [t for t in tickers if not isinstance(cache.get(t), dict)]
    if missing:
        print(f"Looking up sector/industry for {len(missing)} tickers (cached afterwards) ...")
    for t in missing:
        try:
            info = yf.Ticker(t).info
            if info.get("quoteType") in ("ETF", "MUTUALFUND"):
                cache[t] = {"sector": "ETF / Commodity", "industry": info.get("category") or "ETF"}
            else:
                cache[t] = {"sector": info.get("sector") or "Other", "industry": info.get("industry") or "Other"}
        except Exception:
            cache[t] = {"sector": "Other", "industry": "Other"}
    if missing:
        with open(SECTOR_CACHE, "w", encoding="utf-8") as f:
            json.dump(dict(sorted(cache.items())), f, indent=1)
    return {t: (cache[t]["sector"], cache[t]["industry"]) for t in tickers}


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
    # Yahoo's daily bars can lag the latest session by hours: add that day from TradingView if it is missing
    global TV_FILLED
    drop_partial(frames)          # never screen on a half-finished session (late or manual run during US hours)
    TV_FILLED, _ = fill_latest(frames)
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
    from html import escape as E
    from theme import page, tv_url, signed, kpi, h2, nice_date

    advice = {
        "GREEN": "Uptrend. Normal size, up to 4-6 positions.",
        "YELLOW": "Mixed market. Half size, 1-3 positions, A+ setups only.",
        "RED": "Downtrend. Stay in cash; the setups below are for reference only.",
    }[regime]
    passed = sum(bool(v) for v in checks.values())
    meter = "".join(f"<i class='{'on' if i < passed else ''}'></i>" for i in range(len(checks)))
    checklist = "".join(f"<li class='{'ok' if ok else ''}'>{E(k)}</li>" for k, ok in checks.items())

    has = not df.empty
    setups = df[df["Status"].str.startswith("SETUP")] if has else df
    watch = df[df["Status"].isin(["WATCH", "EXTENDED"])] if has else df
    sec_stats = (df.groupby("Sector").agg(n=("Ticker", "size"), rs=("RS vs QQQ %", "mean"),
                                          s=("Status", lambda x: x.str.startswith("SETUP").sum()))
                 .sort_values(["n", "rs"], ascending=False)) if has else None
    top_sector = sec_stats.index[0] if has and len(sec_stats) else "–"
    risk_amt = args.account * args.risk / 100

    # ---------- masthead + KPI tiles
    body = [f"""
<div class='mast {regime}'>
  <div>
    <div class='eyebrow'>Close screen · {nice_date(asof)}</div>
    <div class='regime'><span class='dot'></span>Market {regime}</div>
    <div class='mast-advice'>{E(advice)}</div>
    <div class='mast-meta'><span>Account ${args.account:,.0f}</span><span>Risk {args.risk:g}% = ${risk_amt:,.0f} a trade</span>
      <span>Max stop {args.max_stop:g}%</span><span>Max position {args.max_pos:g}%</span></div>
  </div>
  <div class='mast-side'>
    <div class='score'><b>{passed}<span>/{len(checks)}</span></b> QQQ trend checks passed</div>
    <div class='meter'>{meter}</div>
    <ul class='checklist'>{checklist}</ul>
  </div>
</div>
<div class='kpis'>
  {kpi('Stocks in trend', len(df), 'trend')}
  {kpi('Actionable setups', len(setups), 'target', 'g')}
  {kpi('On watchlist', len(watch), 'eye', 'a')}
  {kpi('Leading sector', E(top_sector), 'crown', 'v', small=True)}
</div>"""]

    # ---------- setups as trade-ticket cards
    body.append(h2("🎯 Actionable setups", len(setups)))
    if regime == "RED" and len(setups):
        body.append("<div class='note'><span>⛔</span><span>Market filter is RED: don't place these orders. "
                    "Watch how they behave instead.</span></div>")
    if not len(setups):
        body.append("<div class='card empty'>No setups today. Patience is a position.</div>")
    else:
        # grouped by sector (sectors with the most setups first), then industry; the number on a card is its overall rank by score
        ranked = setups.assign(_rank=range(1, len(setups) + 1))
        n_by = ranked.groupby("Sector")["Ticker"].size()
        best = ranked.groupby("Sector")["_rank"].min()
        ranked = (ranked.assign(_n=ranked["Sector"].map(n_by), _b=ranked["Sector"].map(best))
                  .sort_values(["_n", "_b", "Industry", "_rank"], ascending=[False, True, True, True]))
        cards, last = [], None
        for _, r in ranked.iterrows():
            i = int(r["_rank"])
            if r["Sector"] != last:
                last = r["Sector"]
                g = ranked[ranked["Sector"] == last]
                cards.append(f"<div class='grp'><b>{E(last)}</b><span class='pill info'>{len(g)} setup{'s' if len(g) != 1 else ''}</span>"
                             f"<span class='ind'>{g['Industry'].nunique()} industr{'y' if g['Industry'].nunique() == 1 else 'ies'}</span>"
                             f"<span class='count'>avg RS {g['RS vs QQQ %'].mean():+.0f}</span></div>")
            wide = "wide" in r["Status"]
            na = int(r["Shares"]) == 0
            tags = "".join(f"<span class='pill info'>{E(s.strip())}</span>" for s in str(r["Setup"]).split(","))
            sup = "".join(f"<span class='pill'>{E(s.strip())}</span>"
                          for s in str(r["Supports touched"]).split(",") if s.strip() and s != "nan")
            cost = r["Shares"] * r["Buy-stop"]
            span = float(r["Buy-stop"]) - float(r["Stop"])
            pos = max(4.0, min(96.0, (float(r["Close"]) - float(r["Stop"])) / span * 100)) if span > 0 else 50.0
            if wide:
                tags += f"<span class='pill warn'>⚠ stop wider than {args.max_stop:g}%</span>"
            if na:
                qty = ("<div style='grid-column:1/-1'><div class='l'>Quantity</div><div class='v skip'>"
                       f"One share costs more than {args.max_pos:g}% of the account. Skip.</div></div>")
            else:
                qty = (f"<div><div class='l'>Quantity</div><div class='v'>{r['Shares']} {'share' if r['Shares'] == 1 else 'shares'}</div></div>"
                       f"<div><div class='l'>Cost · % of account</div><div class='v'>${cost:,.0f} <span class='ind'>· {r['Position %']}%</span></div></div>")
            cards.append(f"""
<div class='card setup{' wide' if wide else ''}{' na' if na else ''}'>
  <div class='top'>
    <div class='tkrow'><span class='rank' title='Rank by score'>{i}</span>
      <div><a class='tk' href='{tv_url(r['Ticker'])}' target='_blank'>{E(r['Ticker'])}</a>
      <div class='ind'>{E(r['Industry'])}</div></div></div>
    <div class='px'><div class='pxv'>{r['Close']}</div><div class='ind'>RS {signed(r['RS vs QQQ %'])}</div></div>
  </div>
  <div class='row'>{tags}</div>
  <div class='ticket'>
    <div class='range-track' title='Last close between the stop and the buy trigger'><i style='left:{pos:.0f}%'></i></div>
    <div class='range-l'><div>Stop loss<b>{r['Stop']}</b></div><div>Risk<b class='risk'>−{r['Stop %']}%</b></div>
      <div>Buy above<b>{r['Buy-stop']}</b></div></div>
    <div class='plan'>{qty}</div>
  </div>
  {('<div class="row"><span class="ind">Support at</span>' + sup + '</div>') if sup else ''}
  <div class='mini'><div><b>{r['Off 52w high %']}%</b><span>from 52w high</span></div>
    <div><b>{r['Ext. from D21 %']:+}%</b><span>vs 21 EMA</span></div>
    <div><b>{r['Pullback %']}%</b><span>pullback</span></div></div>
</div>""")
        body.append(f"<div class='grid'>{''.join(cards)}</div>")

    # ---------- sector leadership bars
    body.append(h2("🏆 Sector leadership", len(sec_stats) if has else None))
    if has:
        mx = sec_stats["n"].max()
        bars = "".join(
            f"<div class='bar'><div><b>{E(s)}</b>" + (f"<span class='chip'>{int(r.s)} setup{'s' if r.s != 1 else ''}</span>" if r.s else "")
            + f"</div><div class='track'><div class='fill' style='width:{r.n / mx * 100:.0f}%'></div></div>"
            f"<div class='n'>{int(r.n)} stock{'s' if r.n != 1 else ''} · RS {r.rs:+.0f}</div></div>" for s, r in sec_stats.iterrows())
        body.append(f"<div class='card bars'>{bars}</div>")

    # ---------- watchlist grouped by sector, industry shown per row
    body.append(h2("📋 Watchlist by sector", len(watch)) + "<div class='sub' style='margin-bottom:10px'>Strong trend, no entry yet. "
                "<span class='pill warn'>EXTENDED</span> = more than 8% above the daily 21 EMA, wait for a pullback.</div>"
                "<input class='search' id='q' placeholder='Filter ticker, sector or industry…' oninput='flt()'>"
                "<div style='height:12px'></div>")
    if not len(watch):
        body.append("<div class='card empty'>Nothing on the watchlist.</div>")
    else:
        rsmax = max(1.0, float(watch["RS vs QQQ %"].max()))
        for sector in sec_stats.index:
            g = watch[watch["Sector"] == sector].sort_values(["Industry", "Score"], ascending=[True, False])
            if g.empty:
                continue
            trs = []
            for _, r in g.iterrows():
                st = ("<span class='pill warn'>EXTENDED</span>" if r["Status"] == "EXTENDED"
                      else "<span class='pill'>WATCH</span>")
                w = max(0.0, min(100.0, r["RS vs QQQ %"] / rsmax * 100))
                trs.append(
                    f"<tr data-k='{E((r['Ticker'] + ' ' + sector + ' ' + r['Industry']).lower())}'>"
                    f"<td><a href='{tv_url(r['Ticker'])}' target='_blank'><b>{E(r['Ticker'])}</b></a></td>"
                    f"<td>{E(r['Industry'])}</td><td>{st}</td>"
                    f"<td class='num'>{r['Close']}</td>"
                    f"<td class='num'>{signed(r['RS vs QQQ %'])}<span class='rs'><i style='width:{w:.0f}%'></i></span></td>"
                    f"<td class='num'>{signed(r['3M %'])}</td><td class='num'>{signed(r['Off 52w high %'])}</td>"
                    f"<td class='num'>{signed(r['Ext. from D21 %'])}</td>"
                    f"<td class='num'>{r['D21']}</td><td class='num'>{r['D50']}</td><td class='num'>{r['W9']}</td></tr>")
            n_ind = g["Industry"].nunique()
            body.append(f"""
<div class='card sector'>
  <div class='sector-h'><b>{E(sector)}</b><span class='sub'>{len(g)} stocks · {n_ind} industr{'y' if n_ind == 1 else 'ies'}</span></div>
  <div class='wrap'><table><thead><tr><th>Ticker</th><th>Industry</th><th>Status</th><th class='num'>Price</th>
  <th class='num'>RS vs QQQ</th><th class='num'>3M</th><th class='num'>From 52w high</th><th class='num'>vs 21 EMA</th>
  <th class='num'>21 EMA</th><th class='num'>50 EMA</th><th class='num'>Wk 9 EMA</th></tr></thead>
  <tbody>{''.join(trs)}</tbody></table></div>
</div>""")

    body.append(f"""
<div class='card foot'><b>How to use:</b> place a buy-stop at "Buy above" for the next session and cancel it if it doesn't trigger.
Check the pre-market page first: don't chase gaps more than 3% above the buy-stop.
<b>Exits:</b> sell about 1/3 into strength at +2-3R, sell the rest on a daily close below the 21 EMA.
Cut risk after 3-4 losses in a row. {skipped} tickers had no data.<br><br>
Not investment advice — this is a filter, always review the chart.</div>
<script>function flt(){{var q=document.getElementById('q').value.toLowerCase();
document.querySelectorAll('tr[data-k]').forEach(function(r){{r.style.display=r.dataset.k.indexOf(q)>-1?'':'none'}});
document.querySelectorAll('.sector').forEach(function(s){{var v=[].some.call(s.querySelectorAll('tr[data-k]'),function(r){{return r.style.display!=='none'}});s.style.display=v?'':'none'}});}}</script>""")

    with open(path, "w", encoding="utf-8") as f:
        f.write(page(f"Luk screener {asof}", "".join(body), root="", active="index.html"))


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
        out.insert(1, "Sector", out["Ticker"].map(lambda t: sectors[t][0]))
        out.insert(2, "Industry", out["Ticker"].map(lambda t: sectors[t][1]))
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
                   "in_trend": int(len(out)), "account": args.account, "risk": args.risk,
                   "tv_filled": TV_FILLED}, f, indent=1)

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
