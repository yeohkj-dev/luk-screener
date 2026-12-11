"""
Paper trading: trades the screener's setups with the STRATEGY.md rules on a simulated account.

Runs after each close screen (GitHub Actions, or `python paper_trade.py` locally). Each run:
  1. Gets daily bars for open positions and pending orders.
  2. Pending buy-stops (from the previous screen) fill on the next bar only:
       open > buy-stop +3%  -> cancelled (don't chase)
       high >= buy-stop     -> filled at max(open, buy-stop) + slippage
       otherwise            -> expired (cancelled)
  3. Open positions, each new bar in order:
       open <= stop -> exit at open (gap) ; low <= stop -> exit at stop
       high >= entry + 2R and no partial yet -> sell 1/3 at that price
         (skipped if +3R is reached within 3 bars: hold for a bigger move)
       from day 2: close < daily 21 EMA -> exit remaining at close
  4. New buy-stop orders from today's SETUP rows:
       RED = none · YELLOW = half risk, max 3 positions · GREEN = full risk, max 5 positions
       risk = 1% of min(start equity, current equity); 0.5% after 3 losses in a row
       skip "stop too wide", tickers already held, and orders cash can't cover
State lives in paper/ (committed to git): state.json, trades.csv, equity.csv, events.json.
Not real money. Fills on daily bars are approximations (intraday order of high/low is unknown,
so a bar that touches both the buy-stop and the stop counts as a loss).
"""
import datetime as dt
import glob
import json
import math
import os
import sys
import warnings

import pandas as pd
import yfinance as yf

from tv_fill import drop_partial, fill_latest

warnings.filterwarnings("ignore")
HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
PAPER = os.path.join(HERE, "paper", "strict")   # set per book in main()
STATE = os.path.join(PAPER, "state.json")

# Two books run side by side on the same screen:
#   strict = every rule, including the market filter (RED = cash)
#   all    = ignores the market filter, trades every setup at full risk (tests the screening itself)
BOOKS = {
    "strict": {"title": "Strict rules", "use_market_filter": True, "page": "paper.html"},
    "all": {"title": "Setups only (no market filter)", "use_market_filter": False, "page": "paper-all.html"},
}

DEFAULT_CONFIG = {
    "start_cash": 2000.0,
    "risk_pct": 1.0,            # % of equity risked per trade
    "reduced_risk_pct": 0.5,    # after 3 losses in a row
    "max_positions": 5,
    "max_positions_yellow": 3,
    "max_pos_pct": 25.0,        # max % of equity in one position
    "chase_limit_pct": 3.0,     # cancel if it opens this far above the buy-stop
    "partial_r": 2.0,
    "partial_fraction": 1 / 3,
    "hold_r": 3.0,              # reached within hold_days -> skip partial
    "hold_days": 3,
    "slippage_pct": 0.1,
    "commission": 0.0,          # $ per order
    "fractional": False,        # whole shares only, like most cash accounts
    "start_date": "2026-12-07", # first session traded
    "end_date": "2026-12-31",   # last session: everything still open is closed at this close
}


# ---------------------------------------------------------------- state
def load_state(book):
    defaults = {**DEFAULT_CONFIG, "use_market_filter": BOOKS[book]["use_market_filter"]}
    if os.path.exists(STATE):
        with open(STATE, encoding="utf-8") as f:
            st = json.load(f)
        st["config"] = {**defaults, **st.get("config", {})}
    else:
        st = {"config": defaults, "book": book, "started": defaults["start_date"], "finished": False,
              "cash": DEFAULT_CONFIG["start_cash"], "positions": [], "pending": [], "closed": [], "equity": [],
              "last_screen": None, "loss_streak": 0, "next_id": 1}
    # Test length is adjustable: repo variable PAPER_END_DATE (YYYY-MM-DD) overrides the stored end date.
    # Extending a finished test resumes it with the cash it ended with.
    end = os.environ.get("PAPER_END_DATE", "").strip()
    if end:
        dt.date.fromisoformat(end)  # fail loudly on a bad date
        if st.get("finished") and end > st["config"]["end_date"]:
            st["finished"] = False
        st["config"]["end_date"] = end
    return st


def save_state(st):
    os.makedirs(PAPER, exist_ok=True)
    with open(STATE, "w", encoding="utf-8") as f:
        json.dump(st, f, indent=1)
    pd.DataFrame(st["closed"]).to_csv(os.path.join(PAPER, "trades.csv"), index=False)
    pd.DataFrame(st["equity"]).to_csv(os.path.join(PAPER, "equity.csv"), index=False)


HISTORY_COLS = ["session", "type", "ticker", "shares", "price", "stop", "pnl", "r", "reason", "logged_utc"]


def history_path(book_dir=None):
    return os.path.join(book_dir or PAPER, "history.csv")


def load_history(book_dir=None):
    """Every event the book has ever logged (orders, fills, exits, expiries, skips, notes), oldest first."""
    f = history_path(book_dir)
    if not os.path.exists(f):
        return pd.DataFrame(columns=HISTORY_COLS)
    return pd.read_csv(f, dtype={"ticker": str, "reason": str}, keep_default_na=False)


def append_history(events, logged_utc=None, book_dir=None):
    """Append this run's events to history.csv (permanent order history). A re-run of the same session doesn't duplicate rows."""
    if not events:
        return
    logged_utc = logged_utc or dt.datetime.now(dt.timezone.utc).strftime("%Y-%m-%d %H:%M")
    new = pd.DataFrame([{"session": e.get("date", ""), "type": e["type"], "ticker": e.get("ticker", ""),
                         "shares": e.get("shares", ""), "price": e.get("price", ""), "stop": e.get("stop", ""),
                         "pnl": e.get("pnl", ""), "r": e.get("r", ""), "reason": e.get("reason", ""),
                         "logged_utc": logged_utc} for e in events], columns=HISTORY_COLS)
    old = load_history(book_dir)
    allh = pd.concat([old.astype(str), new.astype(str)], ignore_index=True)
    allh = allh.drop_duplicates(subset=["session", "type", "ticker", "reason"], keep="first")
    allh = allh.sort_values(["session", "logged_utc"], kind="stable")
    os.makedirs(os.path.dirname(history_path(book_dir)), exist_ok=True)
    allh.to_csv(history_path(book_dir), index=False)


def next_session(d):
    """Next US trading day after date string d (weekends and NYSE holidays skipped)."""
    from tv_fill import HOLIDAYS
    x = dt.date.fromisoformat(d) + dt.timedelta(days=1)
    while x.weekday() >= 5 or x in HOLIDAYS:
        x += dt.timedelta(days=1)
    return x.isoformat()


def qty(x, cfg):
    return round(x, 4) if cfg["fractional"] else math.floor(x)


# ---------------------------------------------------------------- data
def bars_for(tickers):
    out = {}
    if not tickers:
        return out
    data = yf.download(sorted(tickers), period="6mo", interval="1d", group_by="ticker",
                       auto_adjust=False, threads=True, progress=False)
    raw = {}
    for t in tickers:
        try:
            raw[t] = (data[t] if len(tickers) > 1 else data).dropna(subset=["Close"]).copy()
        except Exception:
            continue
    drop_partial(raw)     # never act on a half-finished session (late or manual run during US hours)
    fill_latest(raw)      # add the latest session from TradingView where Yahoo is behind (tv_fill.py)
    for t, df in raw.items():
        df["EMA21"] = df["Close"].ewm(span=21, adjust=False).mean()
        df.index = [d.strftime("%Y-%m-%d") for d in df.index]
        out[t] = df
    return out


# ---------------------------------------------------------------- trading logic
def close_trade(st, pos, shares, price, date, reason, events):
    cfg = st["config"]
    price = round(price * (1 - cfg["slippage_pct"] / 100), 4)
    proceeds = shares * price - cfg["commission"]
    st["cash"] += proceeds
    pnl = (price - pos["entry"]) * shares - cfg["commission"]
    r_mult = (price - pos["entry"]) / pos["risk_per_share"]
    pos["shares"] = round(pos["shares"] - shares, 4)
    pos["realized"] = round(pos.get("realized", 0) + pnl - (cfg["commission"] if not pos.get("fee_booked") else 0), 2)
    pos["fee_booked"] = True
    full_exit = pos["shares"] <= 1e-9
    events.append({"type": "SELL" if full_exit else "PARTIAL", "ticker": pos["ticker"], "date": date,
                   "shares": shares, "price": round(price, 2), "reason": reason,
                   "pnl": round(pnl, 2), "r": round(r_mult, 2)})
    if full_exit:
        total_r = pos["realized"] / (pos["risk_per_share"] * pos["initial_shares"])
        st["closed"].append({
            "id": pos["id"], "ticker": pos["ticker"], "sector": pos.get("sector", ""), "industry": pos.get("industry", ""),
            "setup": pos.get("setup", ""), "entry_date": pos["entry_date"], "entry": pos["entry"],
            "exit_date": date, "exit": round(price, 2), "shares": pos["initial_shares"], "stop": pos["stop"],
            "pnl": pos["realized"], "r": round(total_r, 2), "reason": reason,
            "days": len(pos.get("bars_seen", []))})
        st["loss_streak"] = st["loss_streak"] + 1 if pos["realized"] < 0 else 0
    return full_exit


def manage_positions(st, bars, events):
    cfg = st["config"]
    keep = []
    for pos in st["positions"]:
        df = bars.get(pos["ticker"])
        if df is None:
            keep.append(pos)
            continue
        done = False
        for date, b in df[df.index > pos["last_bar"]].iterrows():
            pos["last_bar"] = date
            pos.setdefault("bars_seen", []).append(date)
            n = len(pos["bars_seen"])
            o, h, l, c, e21 = float(b["Open"]), float(b["High"]), float(b["Low"]), float(b["Close"]), float(b["EMA21"])
            pos["last_close"] = c
            # 1. stop
            if o <= pos["stop"]:
                done = close_trade(st, pos, pos["shares"], o, date, "Stop (gap down)", events)
                break
            if l <= pos["stop"]:
                done = close_trade(st, pos, pos["shares"], pos["stop"], date, "Stop hit", events)
                break
            # 2. partial at +2R (skip if +3R came fast)
            target2 = pos["entry"] + cfg["partial_r"] * pos["risk_per_share"]
            target3 = pos["entry"] + cfg["hold_r"] * pos["risk_per_share"]
            if not pos.get("partial_done") and h >= target2:
                if n <= cfg["hold_days"] and h >= target3:
                    pos["partial_done"] = True
                    events.append({"type": "NOTE", "ticker": pos["ticker"], "date": date,
                                   "reason": f"+{cfg['hold_r']:.0f}R in {n} days: holding full size for a bigger move"})
                else:
                    part = qty(pos["initial_shares"] * cfg["partial_fraction"] + 1e-6, cfg)
                    if part > 0 and part < pos["shares"]:
                        close_trade(st, pos, part, max(o, target2), date, f"Partial at +{cfg['partial_r']:.0f}R", events)
                    pos["partial_done"] = True
            # 3. trail: close below 21 EMA (from day 2)
            if n >= 2 and c < e21:
                done = close_trade(st, pos, pos["shares"], c, date, "Close below 21 EMA", events)
                break
        if not done:
            keep.append(pos)
    st["positions"] = keep


def fill_pending(st, bars, events):
    cfg = st["config"]
    still = []
    for od in st["pending"]:
        df = bars.get(od["ticker"])
        nxt = df[df.index > od["created"]] if df is not None else None
        if nxt is None or nxt.empty:
            still.append(od)        # next bar not available yet
            continue
        date, b = nxt.index[0], nxt.iloc[0]
        o, h, l, c, e21 = float(b["Open"]), float(b["High"]), float(b["Low"]), float(b["Close"]), float(b["EMA21"])
        if o > od["buy_stop"] * (1 + cfg["chase_limit_pct"] / 100):
            events.append({"type": "CANCEL", "ticker": od["ticker"], "date": date,
                           "reason": f"Opened {o / od['buy_stop'] * 100 - 100:+.1f}% above buy-stop, not chasing"})
            continue
        if o < od["stop"]:
            events.append({"type": "CANCEL", "ticker": od["ticker"], "date": date, "reason": "Opened below stop"})
            continue
        if h < od["buy_stop"]:
            events.append({"type": "EXPIRE", "ticker": od["ticker"], "date": date,
                           "reason": f"High {h:.2f} never reached buy-stop {od['buy_stop']:.2f}"})
            continue
        price = round(max(o, od["buy_stop"]) * (1 + cfg["slippage_pct"] / 100), 4)
        shares = od["shares"]
        cost = shares * price + cfg["commission"]
        if cost > st["cash"]:
            shares = qty((st["cash"] - cfg["commission"]) / price, cfg)
            cost = shares * price + cfg["commission"]
        if shares <= 0:
            events.append({"type": "CANCEL", "ticker": od["ticker"], "date": date, "reason": "Not enough cash"})
            continue
        st["cash"] -= cost
        pos = {"id": od["id"], "ticker": od["ticker"], "sector": od.get("sector", ""), "industry": od.get("industry", ""),
               "setup": od.get("setup", ""), "entry_date": date, "entry": price, "stop": od["stop"],
               "risk_per_share": round(price - od["stop"], 4), "shares": shares, "initial_shares": shares,
               "last_bar": date, "bars_seen": [date], "last_close": c, "realized": -cfg["commission"],
               "fee_booked": False}
        events.append({"type": "BUY", "ticker": od["ticker"], "date": date, "shares": shares,
                       "price": round(price, 2), "stop": od["stop"], "reason": od.get("setup", "")})
        # same bar: a bar that also hit the stop is counted as a loss (conservative)
        if l <= od["stop"]:
            close_trade(st, pos, pos["shares"], od["stop"], date, "Stop hit on entry day", events)
        else:
            st["positions"].append(pos)
    st["pending"] = still


def equity_value(st, bars):
    val = st["cash"]
    for p in st["positions"]:
        df = bars.get(p["ticker"])
        px = float(df["Close"].iloc[-1]) if df is not None else p.get("last_close", p["entry"])
        p["last_close"] = px
        val += p["shares"] * px
    return round(val, 2)


def place_orders(st, screen, summary, equity, events):
    cfg = st["config"]
    regime = summary["regime"] if cfg["use_market_filter"] else "GREEN"
    if summary["asof"] >= cfg["end_date"]:
        return
    if regime == "RED":
        events.append({"type": "NOTE", "date": summary["asof"], "ticker": "",
                       "reason": "Market RED: no new orders (cash)"})
        return
    max_pos = cfg["max_positions"] if regime == "GREEN" else cfg["max_positions_yellow"]
    risk_pct = cfg["reduced_risk_pct"] if st["loss_streak"] >= 3 else cfg["risk_pct"]
    if regime == "YELLOW":
        risk_pct /= 2
    base = min(cfg["start_cash"], equity)
    risk_amt = base * risk_pct / 100
    held = {p["ticker"] for p in st["positions"]}
    slots = max_pos - len(st["positions"])
    cash_left = st["cash"]
    setups = screen[screen["Status"].astype(str) == "SETUP"].sort_values("Score", ascending=False)
    for _, r in setups.iterrows():
        if slots <= 0:
            break
        t = r["Ticker"]
        if t in held:
            continue
        buy, stop = float(r["Buy-stop"]), float(r["Stop"])
        if buy <= stop:
            continue
        shares = qty(risk_amt / (buy - stop), cfg)
        shares = min(shares, qty(equity * cfg["max_pos_pct"] / 100 / buy, cfg), qty(cash_left / buy, cfg))
        if shares <= 0:
            events.append({"type": "SKIP", "ticker": t, "date": summary["asof"],
                           "reason": f"Too expensive for the account (${buy:,.2f} a share)"})
            continue
        st["pending"].append({"id": st["next_id"], "ticker": t, "created": summary["asof"], "buy_stop": round(buy, 2),
                              "stop": round(stop, 2), "shares": shares, "setup": r.get("Setup", ""),
                              "sector": r.get("Sector", ""), "industry": r.get("Industry", ""),
                              "risk": round(shares * (buy - stop), 2)})
        st["next_id"] += 1
        cash_left -= shares * buy
        slots -= 1
        events.append({"type": "ORDER", "ticker": t, "date": summary["asof"], "shares": shares,
                       "price": round(buy, 2), "stop": round(stop, 2),
                       "reason": f"{r.get('Setup', '')} · risk ${shares * (buy - stop):,.2f}"})


def finish_test(st, bars, asof, events):
    """On/after end_date: close everything at the last close and cancel pending orders."""
    for od in st["pending"]:
        events.append({"type": "CANCEL", "ticker": od["ticker"], "date": asof, "reason": "Test period ended"})
    st["pending"] = []
    for pos in list(st["positions"]):
        df = bars.get(pos["ticker"])
        px = float(df["Close"].iloc[-1]) if df is not None else pos["last_close"]
        close_trade(st, pos, pos["shares"], px, asof, "Test period ended (closed at close)", events)
    st["positions"] = []
    st["finished"] = True
    events.append({"type": "NOTE", "ticker": "", "date": asof, "reason": "Paper test finished: final results locked"})


def stats(st):
    eq = pd.DataFrame(st["equity"])
    closed = pd.DataFrame(st["closed"])
    start = st["config"]["start_cash"]
    cur = eq["equity"].iloc[-1] if not eq.empty else start
    peak = eq["equity"].cummax() if not eq.empty else pd.Series([start])
    dd = float(((eq["equity"] / peak - 1).min() * 100)) if not eq.empty else 0.0
    n = len(closed)
    wins = closed[closed["pnl"] > 0] if n else closed
    return {"equity": round(cur, 2), "return_pct": round((cur / start - 1) * 100, 2), "max_dd_pct": round(dd, 2),
            "trades": n, "win_rate": round(len(wins) / n * 100, 1) if n else None,
            "avg_r": round(closed["r"].mean(), 2) if n else None,
            "best_r": round(closed["r"].max(), 2) if n else None, "worst_r": round(closed["r"].min(), 2) if n else None,
            "realized": round(closed["pnl"].sum(), 2) if n else 0.0}


# ---------------------------------------------------------------- report
PARTIAL_PILL = "<span class='pill ok'>partial taken</span>"


HIST_KIND = {  # type -> (icon, label, filter group)
    "BUY": ("🟢", "Bought", "tx"), "PARTIAL": ("🟡", "Sold part", "tx"), "SELL": ("🔴", "Sold", "tx"),
    "ORDER": ("⏳", "Buy-stop placed", "order"), "EXPIRE": ("⌛", "Expired", "order"), "CANCEL": ("✖", "Cancelled", "order"),
    "SKIP": ("↷", "Skipped", "skip"), "NOTE": ("ℹ", "Note", "skip"),
}


def history_html(book, E, tv_url, signed, nice_date, h2):
    """Transaction & order history: every event the book ever logged, one collapsible day per session, newest first.
    Filter chips (Transactions / Orders / Skips & notes / All) and a ticker search; CSV download (docs/paper-<book>-history.csv)."""
    h = load_history()
    csv_name = f"paper-{book}-history.csv"
    h.to_csv(os.path.join(HERE, "docs", csv_name), index=False)
    out = [h2("🗂 Transaction & order history", len(h))]
    if h.empty:
        out.append("<div class='card empty'>Nothing logged yet.</div>")
        return "".join(out)
    tx = h[h["type"].isin(["BUY", "SELL", "PARTIAL"])]
    num = lambda v: float(v) if str(v) not in ("", "nan") else None
    bought = sum(num(r.shares) * num(r.price) for r in tx[tx.type == "BUY"].itertuples() if num(r.shares) and num(r.price))
    sold = sum(num(r.shares) * num(r.price) for r in tx[tx.type != "BUY"].itertuples() if num(r.shares) and num(r.price))
    pnl = sum(num(v) or 0 for v in tx["pnl"])
    out.append(f"""<div class='hist-bar card'>
  <div class='chips'>
    <button class='chip on' data-f='tx'>💱 Transactions <span>{len(tx)}</span></button>
    <button class='chip' data-f='order'>⏳ Orders <span>{int(h['type'].isin(['ORDER', 'EXPIRE', 'CANCEL']).sum())}</span></button>
    <button class='chip' data-f='skip'>↷ Skips &amp; notes <span>{int(h['type'].isin(['SKIP', 'NOTE']).sum())}</span></button>
    <button class='chip' data-f='all'>All <span>{len(h)}</span></button>
  </div>
  <input class='search' id='hq' placeholder='Search ticker…' oninput='hf()'>
  <a class='pill info' href='{csv_name}' download>⬇ Download CSV</a>
</div>
<div class='sub' style='margin:8px 2px 12px'>Bought ${bought:,.0f} · sold ${sold:,.0f} · realised P&amp;L {signed(pnl, '')} ·
 sessions are US trading days; "Buy-stop placed" rows are dated the close they were placed after.</div>""")
    days = []
    for i, (day, g) in enumerate(sorted(h.groupby("session"), key=lambda x: x[0], reverse=True)):
        rows, counts = [], {}
        for r in g.itertuples():
            ic, label, grp = HIST_KIND.get(r.type, ("•", r.type, "skip"))
            counts[r.type] = counts.get(r.type, 0) + 1
            sh, px = num(r.shares), num(r.price)
            amt = f"${sh * px:,.2f}" if sh and px else ""
            detail = []
            if sh and px:
                detail.append(f"{sh:g} @ {px:,.2f}")
            if num(r.stop) and r.type == "ORDER":
                detail.append(f"stop {num(r.stop):,.2f}")
            res = (f"{signed(num(r.pnl), '')} <span class='ind'>({num(r.r):+.2f}R)</span>" if num(r.pnl) is not None else "")
            tk = (f"<a href='{tv_url(r.ticker)}' target='_blank'><b>{E(r.ticker)}</b></a>" if r.ticker else "")
            rows.append(f"<tr data-g='{grp}' data-t='{E(str(r.ticker).lower())}'><td>{ic} {label}</td><td>{tk}</td>"
                        f"<td class='num'>{' · '.join(detail)}</td><td class='num'>{amt}</td><td class='num'>{res}</td>"
                        f"<td class='why'>{E(str(r.reason))}</td></tr>")
        chips = " ".join(f"<span class='pill {'ok' if k == 'BUY' else 'no' if k == 'SELL' else 'warn' if k == 'PARTIAL' else ''}'>"
                         f"{HIST_KIND.get(k, ('', k))[0]} {n} {HIST_KIND.get(k, ('', k))[1].lower()}</span>"
                         for k, n in sorted(counts.items(), key=lambda kv: list(HIST_KIND).index(kv[0]) if kv[0] in HIST_KIND else 99))
        days.append(f"""<details class='card day'{' open' if i < 3 else ''}><summary><b>{nice_date(day)}</b><span class='row'>{chips}</span></summary>
<div class='wrap'><table><thead><tr><th>Event</th><th>Ticker</th><th class='num'>Shares @ price</th><th class='num'>Amount</th>
<th class='num'>P&amp;L</th><th>Details</th></tr></thead><tbody>{''.join(rows)}</tbody></table></div></details>""")
    out.append("<div id='hist'>" + "".join(days) + "</div>")
    out.append("""<script>
var HF='tx';
function hf(){var q=(document.getElementById('hq').value||'').toLowerCase();
 document.querySelectorAll('#hist tr[data-g]').forEach(function(r){
  var ok=(HF==='all'||r.dataset.g===HF)&&r.dataset.t.indexOf(q)>-1; r.style.display=ok?'':'none';});
 document.querySelectorAll('#hist details.day').forEach(function(d){
  var v=[].some.call(d.querySelectorAll('tr[data-g]'),function(r){return r.style.display!=='none'}); d.style.display=v?'':'none';});
 var e=document.getElementById('hempty'); if(e) e.style.display=[].some.call(document.querySelectorAll('#hist details.day'),function(d){return d.style.display!=='none'})?'none':'';}
document.querySelectorAll('.chip[data-f]').forEach(function(b){b.addEventListener('click',function(){
 document.querySelectorAll('.chip[data-f]').forEach(function(x){x.classList.remove('on')}); b.classList.add('on'); HF=b.dataset.f; hf();});});
hf();
</script><div id='hempty' class='card empty' style='display:none'>Nothing of this kind yet. Try another filter.</div>""")
    return "".join(out)


def write_page(st, s, events, book):
    sys.path.insert(0, HERE)
    from html import escape as E
    from theme import page, tv_url, signed, kpi, h2, nice_date
    eq = st["equity"]
    cfg = st["config"]

    # equity curve (inline SVG)
    svg = "<div class='empty'>The curve starts after the first trading day.</div>"
    if len(eq) >= 2:
        vals = [e["equity"] for e in eq]
        lo, hi = min(vals + [cfg["start_cash"]]), max(vals + [cfg["start_cash"]])
        span = (hi - lo) or 1
        W, H, P = 900, 220, 10
        pts = " ".join(f"{P + i * (W - 2 * P) / (len(vals) - 1):.1f},{H - P - (v - lo) / span * (H - 2 * P):.1f}"
                       for i, v in enumerate(vals))
        base_y = H - P - (cfg["start_cash"] - lo) / span * (H - 2 * P)
        col = "var(--green)" if vals[-1] >= cfg["start_cash"] else "var(--red)"
        x0, x1 = P, W - P
        svg = (f"<svg viewBox='0 0 {W} {H}' preserveAspectRatio='none' style='width:100%;height:220px;display:block'>"
               f"<defs><linearGradient id='eqg' x1='0' y1='0' x2='0' y2='1'><stop offset='0' stop-color='{col}' stop-opacity='.28'/>"
               f"<stop offset='1' stop-color='{col}' stop-opacity='0'/></linearGradient></defs>"
               f"<polygon points='{x0},{H - P} {pts} {x1},{H - P}' fill='url(#eqg)'/>"
               f"<line x1='{P}' x2='{W - P}' y1='{base_y:.1f}' y2='{base_y:.1f}' stroke='var(--muted)' stroke-opacity='.5' stroke-dasharray='4 5' vector-effect='non-scaling-stroke'/>"
               f"<polyline points='{pts}' fill='none' stroke='{col}' stroke-width='2.5' stroke-linejoin='round' stroke-linecap='round' vector-effect='non-scaling-stroke'/></svg>"
               f"<div class='sub' style='display:flex;justify-content:space-between;margin-top:6px'><span>{nice_date(eq[0]['date'])}</span>"
               f"<span>dashed = ${cfg['start_cash']:,.0f} start</span><span>{nice_date(eq[-1]['date'])}</span></div>")

    def fmt(v, suffix=""):
        return "–" if v is None else f"{v}{suffix}"

    tabs = "".join(
        f"<a href='{v['page']}' class='{'on' if b == book else ''}'>{'🛡 ' if b == 'strict' else '🎯 '}{v['title']}</a>"
        for b, v in BOOKS.items())
    status = ("<small>🏁 Finished</small>" if st.get("finished") else "<small class='up'>● Running</small>")
    rules = ("All strategy rules, including the market filter (RED = cash)." if cfg["use_market_filter"]
             else "Every screener setup, ignoring the market filter. This tests the screening itself.")
    # test progress (weekdays elapsed)
    d0, d1 = dt.date.fromisoformat(cfg["start_date"]), dt.date.fromisoformat(cfg["end_date"])
    last = dt.date.fromisoformat(st["equity"][-1]["date"]) if st["equity"] else d0
    wd = lambda a, b: sum(1 for i in range((b - a).days + 1) if (a + dt.timedelta(i)).weekday() < 5)
    total_days, done_days = wd(d0, d1), max(0, min(wd(d0, last), wd(d0, d1))) if last >= d0 else 0
    pct = done_days / total_days * 100 if total_days else 0
    ret = s["return_pct"] or 0
    last_data = st["equity"][-1]["date"] if st["equity"] else cfg["start_date"]
    updated = (dt.datetime.now(dt.timezone.utc) + dt.timedelta(hours=8)).strftime("%a %d %b %H:%M MYT")
    tone = "GREEN" if ret > 0 else "RED" if ret < 0 else ""
    body = [f"""<div class='seg'>{tabs}</div>
<div class='mast {tone}'>
  <div>
    <div class='eyebrow'>Paper trading · {E(BOOKS[book]['title'])}</div>
    <div class='big'>${s['equity']:,.2f}<small class='{'up' if ret > 0 else 'down' if ret < 0 else ''}'>{ret:+.2f}%</small>{status}</div>
    <div class='mast-advice'>{rules}</div>
    <div class='mast-meta'><span>📅 Prices to {nice_date(last_data)}</span><span>Updated {updated}</span>
      <span>${cfg['start_cash']:,.0f} simulated</span><span>Risk {cfg['risk_pct']:g}% a trade</span>
      <span>Max {cfg['max_positions']} positions</span><span>{'Fractional' if cfg['fractional'] else 'Whole'} shares</span><span>Not real money</span></div>
  </div>
  <div class='mast-side'>
    <div class='score'><b>{done_days}<span>/{total_days}</span></b> trading days</div>
    <div class='track' style='margin:10px 0 8px;height:8px'><div class='fill' style='width:{pct:.0f}%'></div></div>
    <div class='sub'>{nice_date(cfg['start_date'])} → {nice_date(cfg['end_date'])}</div>
  </div>
</div>
<div class='kpis kpis3'>
 {kpi('Cash', f"${st['cash']:,.2f}", 'wallet')}
 {kpi('Open / orders', f"{len(st['positions'])} / {len(st['pending'])}", 'list', 'v')}
 {kpi('Closed trades', s['trades'], 'check', 'g')}
 {kpi('Win rate', fmt(s['win_rate'], '%'), 'percent', 'g')}
 {kpi('Avg R / trade', fmt(s['avg_r'], 'R'), 'scale', 'a')}
 {kpi('Max drawdown', signed(s['max_dd_pct']), 'down', 'r')}
</div>
{h2('📈 Equity curve')}<div class='card' style='padding:16px 18px'>{svg}</div>"""]

    # open positions
    body.append(h2("💼 Open positions", len(st["positions"])))
    if st["positions"]:
        rows = []
        for p in st["positions"]:
            unreal = (p["last_close"] - p["entry"]) * p["shares"]
            r_now = (p["last_close"] - p["entry"]) / p["risk_per_share"]
            rows.append(f"<tr><td><a href='{tv_url(p['ticker'])}' target='_blank'><b>{E(p['ticker'])}</b></a></td>"
                        f"<td>{E(p.get('industry', ''))}</td><td>{nice_date(p['entry_date'])}</td><td class='num'>{len(p.get('bars_seen', []))}</td><td class='num'>{p['shares']}</td>"
                        f"<td class='num'>{p['entry']:.2f}</td><td class='num'>{p['stop']:.2f}</td>"
                        f"<td class='num'>{p['last_close']:.2f}</td><td class='num'>{signed(unreal, '')}</td>"
                        f"<td class='num'>{signed(r_now, 'R')}</td>"
                        f"<td>{PARTIAL_PILL if p.get('partial_done') else ''}</td></tr>")
        body.append("<div class='card wrap'><table><thead><tr><th>Ticker</th><th>Industry</th><th>Bought on</th><th class='num'>Days held</th>"
                    "<th class='num'>Shares</th><th class='num'>Entry</th><th class='num'>Stop</th><th class='num'>Last</th>"
                    "<th class='num'>Unrealized $</th><th class='num'>R now</th><th></th></tr></thead><tbody>"
                    + "".join(rows) + "</tbody></table></div>")
    else:
        body.append("<div class='card empty'>No open positions.</div>")

    # pending
    body.append(h2("⏳ Orders for next session", len(st["pending"])))
    if st["pending"]:
        rows = "".join(
            f"<tr><td><a href='{tv_url(o['ticker'])}' target='_blank'><b>{E(o['ticker'])}</b></a></td><td>{E(o.get('setup', ''))}</td>"
            f"<td>{nice_date(o['created'])}</td><td><b>{nice_date(next_session(o['created']))}</b></td>"
            f"<td class='num'>{o['buy_stop']:.2f}</td><td class='num'>{o['stop']:.2f}</td><td class='num'>{o['shares']}</td>"
            f"<td class='num'>${o['shares'] * o['buy_stop']:,.0f}</td><td class='num'>${o['risk']:,.2f}</td></tr>"
            for o in st["pending"])
        body.append("<div class='card wrap'><table><thead><tr><th>Ticker</th><th>Setup</th><th>Placed after close of</th><th>Valid for session</th><th class='num'>Buy-stop</th>"
                    "<th class='num'>Stop</th><th class='num'>Shares</th><th class='num'>Cost</th><th class='num'>Risk</th>"
                    f"</tr></thead><tbody>{rows}</tbody></table></div>")
    else:
        body.append("<div class='card empty'>No pending orders.</div>")

    # today's events
    run_day = max((e.get("date", "") for e in events), default="")
    body.append(h2("📝 Latest run" + (f" · {nice_date(run_day)}" if run_day else "")))
    if events:
        icon = {"BUY": "🟢", "SELL": "🔴", "PARTIAL": "🟡", "ORDER": "⏳", "CANCEL": "✖", "EXPIRE": "⌛", "SKIP": "↷", "NOTE": "ℹ"}
        items = "".join(f"<tr><td>{icon.get(e['type'], '')} {e['type']}</td><td><b>{E(e.get('ticker', ''))}</b></td>"
                        f"<td>{nice_date(e.get('date', ''))}</td><td>{E(e.get('reason', ''))}"
                        + (f" · {e['shares']} @ {e['price']}" if 'price' in e and 'shares' in e else "")
                        + (f" · P&L {signed(e['pnl'], '')} ({e['r']:+}R)" if 'pnl' in e else "") + "</td></tr>"
                        for e in events)
        body.append(f"<div class='card wrap'><table><tbody>{items}</tbody></table></div>")
    else:
        body.append("<div class='card empty'>Nothing happened (no new market data).</div>")

    # closed trades
    body.append(h2("📚 Closed trades", len(st["closed"])))
    if st["closed"]:
        rows = "".join(
            f"<tr><td><a href='{tv_url(t['ticker'])}' target='_blank'><b>{E(t['ticker'])}</b></a></td><td>{E(t.get('setup', ''))}</td>"
            f"<td>{nice_date(t['entry_date'])}</td><td>{nice_date(t['exit_date'])}</td><td class='num'>{t['shares']}</td>"
            f"<td class='num'>{t['entry']:.2f}</td><td class='num'>{t['exit']:.2f}</td>"
            f"<td class='num'>{signed(t['pnl'], '')}</td><td class='num'>{signed(t['r'], 'R')}</td><td>{E(t['reason'])}</td></tr>"
            for t in reversed(st["closed"]))
        body.append("<div class='card wrap'><table><thead><tr><th>Ticker</th><th>Setup</th><th>Entry</th><th>Exit</th>"
                    "<th class='num'>Shares</th><th class='num'>Entry $</th><th class='num'>Exit $</th><th class='num'>P&L $</th>"
                    f"<th class='num'>R</th><th>Exit reason</th></tr></thead><tbody>{rows}</tbody></table></div>")
    else:
        body.append("<div class='card empty'>No closed trades yet.</div>")

    body.append(history_html(book, E, tv_url, signed, nice_date, h2))

    body.append("<div class='card foot'><b>Fill rules:</b> buy-stop fills at max(open, buy-stop) on the next session only; "
                f"cancelled if it opens more than {cfg['chase_limit_pct']:.0f}% above. Stops fill at the stop (or the open on a gap). "
                f"{cfg['slippage_pct']}% slippage each side. A day that touches both buy-stop and stop counts as a loss. "
                "Daily bars only, so results are approximate. Not investment advice.</div>")

    os.makedirs(os.path.join(HERE, "docs"), exist_ok=True)
    with open(os.path.join(HERE, "docs", BOOKS[book]["page"]), "w", encoding="utf-8") as f:
        f.write(page(f"Paper trading — {BOOKS[book]['title']}", "".join(body), "", "paper.html"))


# ---------------------------------------------------------------- main
def run_book(book, screen, summary):
    global PAPER, STATE
    PAPER = os.path.join(HERE, "paper", book)
    STATE = os.path.join(PAPER, "state.json")
    st = load_state(book)
    cfg = st["config"]
    events = []
    if not st.get("finished"):
        tickers = {p["ticker"] for p in st["positions"]} | {o["ticker"] for o in st["pending"]}
        bars = {t: df[df.index <= cfg["end_date"]] for t, df in bars_for(tickers).items()}
        fill_pending(st, bars, events)
        manage_positions(st, bars, events)
        if summary["asof"] >= cfg["end_date"]:
            finish_test(st, bars, min(summary["asof"], cfg["end_date"]), events)
        equity = equity_value(st, bars)
        if st["last_screen"] != summary["asof"]:
            place_orders(st, screen, summary, equity, events)
            st["last_screen"] = summary["asof"]
            point = {"date": min(summary["asof"], cfg["end_date"]), "equity": equity,
                     "cash": round(st["cash"], 2), "positions": len(st["positions"])}
            if st["equity"] and st["equity"][-1]["date"] == point["date"]:
                st["equity"][-1] = point
            else:
                st["equity"].append(point)
    s = stats(st)
    save_state(st)
    append_history(events)
    with open(os.path.join(PAPER, "events.json"), "w", encoding="utf-8") as f:
        json.dump({"book": book, "title": BOOKS[book]["title"], "asof": summary["asof"], "regime": summary["regime"],
                   "events": events, "stats": s, "cash": round(st["cash"], 2), "positions": st["positions"],
                   "pending": st["pending"], "start_cash": cfg["start_cash"], "finished": st.get("finished", False),
                   "start_date": cfg["start_date"], "end_date": cfg["end_date"]}, f, indent=1)
    write_page(st, s, events, book)
    print(f"[{book}] equity ${s['equity']:,.2f} ({s['return_pct']:+.2f}%), cash ${st['cash']:,.2f}, "
          f"{len(st['positions'])} open, {len(st['pending'])} pending, {s['trades']} closed")
    for e in events:
        print(f"  {e['type']:<8} {e.get('ticker', ''):<6} {e.get('reason', '')}")


def main():
    files = sorted(glob.glob(os.path.join(OUT, "screen_*.csv")))
    if not files:
        sys.exit("No screen found. Run luk_screener.py first.")
    csv = files[-1]
    try:
        screen = pd.read_csv(csv)
    except pd.errors.EmptyDataError:
        screen = pd.DataFrame(columns=["Ticker", "Status"])
    with open(csv.replace(".csv", ".json"), encoding="utf-8") as f:
        summary = json.load(f)
    books = sys.argv[1:] or list(BOOKS)
    for b in books:
        run_book(b, screen, summary)


if __name__ == "__main__":
    main()
