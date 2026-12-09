"""
Send a Telegram summary of the latest run.

  python notify_telegram.py close       # after the close screen
  python notify_telegram.py premarket   # after the pre-market check
  add --dry-run to print the messages instead of sending

Needs environment variables (GitHub Actions secrets):
  TELEGRAM_BOT_TOKEN   from @BotFather
  TELEGRAM_CHAT_ID     your chat id
  PAGES_URL            optional, e.g. https://<user>.github.io/<repo>/

Layout (Telegram HTML): close run = message 1 (market, setups, sector leaders) + message 2 (watchlist,
one collapsible block per sector, grouped by industry). Numbers sit in <pre> blocks so they line up.
"""
import datetime as dt
import glob
import json
import os
import sys
import urllib.parse
import urllib.request

import pandas as pd

HERE = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(HERE, "output")
ICON = {"GREEN": "🟢", "YELLOW": "🟡", "RED": "🔴"}
ADVICE = {"GREEN": "Uptrend — normal size, up to 4-6 positions",
          "YELLOW": "Mixed — half size, A+ setups only",
          "RED": "Downtrend — stay in cash"}
LINE = "━━━━━━━━━━━━━━━━━━"
LIMIT = 3900


def latest(pattern):
    files = sorted(glob.glob(os.path.join(OUT, pattern)))
    return files[-1] if files else None


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def nice_date(iso):
    try:
        d = dt.date.fromisoformat(iso)
        return f"{d:%a} {d.day} {d:%b %Y}"
    except ValueError:
        return iso


def tv(t):
    """Ticker as a TradingView chart link (handles .KL / .HK / .SI / .T suffixes)."""
    sym = str(t)
    for suf, ex in ((".KL", "MYX"), (".HK", "HKEX"), (".SI", "SGX"), (".T", "TSE")):
        if sym.endswith(suf):
            code = sym[: -len(suf)]
            sym = f"{ex}:{code.lstrip('0') if ex == 'HKEX' else code}"
            break
    return f"<a href='https://www.tradingview.com/chart/?symbol={urllib.parse.quote(sym)}'><b>{esc(t)}</b></a>"


def links(url, *pages):
    if not url:
        return ""
    base = url.rstrip("/")
    names = {"index.html": "📄 Full report", "premarket.html": "🌅 Pre-market", "archive.html": "🗂 Archive"}
    return "\n" + "  ·  ".join(f"<a href='{base}/{p}'>{names[p]}</a>" for p in pages)


def short_check(k):
    return (k.replace("QQQ close > daily 21 EMA", "QQQ above 21 EMA")
             .replace("Daily 21 EMA rising (5d)", "21 EMA rising")
             .replace("Daily 21 EMA > 50 EMA", "21 EMA above 50")
             .replace("Weekly close > weekly 21 EMA", "Weekly above W21"))


# ---------------------------------------------------------------- close
def close_messages(url):
    csv = latest("screen_*.csv")
    try:
        df = pd.read_csv(csv)
    except pd.errors.EmptyDataError:
        df = pd.DataFrame()
    with open(csv.replace(".csv", ".json"), encoding="utf-8") as f:
        s = json.load(f)
    reg = s["regime"]
    has = not df.empty and "Status" in df
    st = df[df["Status"].astype(str).str.startswith("SETUP")] if has else df
    w = df[df["Status"].isin(["WATCH", "EXTENDED"])] if has else df

    checks = s.get("checks", {})
    check_lines = "\n".join(f"{'✅' if ok else '❌'} {short_check(k)}" for k, ok in checks.items())

    # ---- message 1: market + setups + sectors
    m1 = [f"📊 <b>LUK SCREENER</b>  ·  {nice_date(s['asof'])} close",
          LINE,
          f"{ICON[reg]} <b>MARKET: {reg}</b>\n<i>{ADVICE[reg]}</i>",
          f"<blockquote>{check_lines}</blockquote>" if check_lines else "",
          f"📈 <b>{s['in_trend']}</b> in trend   🎯 <b>{len(st)}</b> setups   👀 <b>{len(w)}</b> watching"]
    if s.get("tv_filled"):
        m1.insert(1, f"ℹ️ <i>Yahoo was behind: the latest day's prices for {s['tv_filled']} stocks came from TradingView.</i>")
    elif os.environ.get("STALE") == "1":   # set by wait_data.py when Yahoo's daily bars were still behind after waiting
        m1.insert(1, "⚠️ <b>Yahoo data not updated yet</b> — this uses the last available close "
                     f"({nice_date(s['asof'])}), so it may repeat the previous report. Paper trading waits for the new bar.")

    risk_amt = s["account"] * s["risk"] / 100
    m1.append(f"\n🎯 <b>SETUPS</b>  <i>risk {s['risk']}% = ${risk_amt:,.0f} each</i>\n{LINE}")
    if reg == "RED" and len(st):
        m1.append("⚠️ <i>Market is RED — reference only, don't place orders.</i>")
    if not len(st):
        m1.append("<i>No setups today. Patience is a position.</i>")
    for i, (_, r) in enumerate(st.iterrows(), 1):
        wide = "wide" in str(r["Status"])
        cost = r["Shares"] * r["Buy-stop"]
        qty = f"{r['Shares']} share{'s' if r['Shares'] != 1 else ''}"
        m1.append(
            f"\n<b>{i}.</b> {tv(r['Ticker'])}  <i>{esc(r.get('Industry', ''))}</i>\n"
            f"🏷 {esc(r['Setup'])}  ·  RS {r['RS vs QQQ %']:+.0f}\n"
            f"<pre>Buy above  {r['Buy-stop']:>10,.2f}\n"
            f"Stop loss  {r['Stop']:>10,.2f}  -{r['Stop %']:.1f}%\n"
            f"Quantity   {qty:>10}\n"
            f"Cost       {'$' + format(cost, ',.0f'):>10}  {r['Position %']:.0f}%</pre>"
            + ("⚠️ <i>Stop too wide — skip or wait</i>" if wide else ""))

    if has:
        sec = df.groupby("Sector").size().sort_values(ascending=False)
        mx = sec.max()
        width = max(len(k) for k in sec.index[:8])
        bars = "\n".join(f"{k:<{width}} {'▰' * max(1, round(v / mx * 8)):<8} {v}" for k, v in sec.head(8).items())
        m1.append(f"\n🏆 <b>SECTOR LEADERS</b>\n<pre>{esc(bars)}</pre>")
    m1.append(links(url, "index.html", "archive.html"))

    # ---- message 2: watchlist, one collapsible block per sector, grouped by industry
    blocks = []
    if len(w):
        blocks.append(f"👀 <b>WATCHLIST</b>  ·  {len(w)} stocks\n{LINE}\n"
                      "<i>price · RS vs QQQ · vs 21 EMA</i>\n🔺 = extended, wait for pullback")
        for sector in df.groupby("Sector").size().sort_values(ascending=False).index:
            g = w[w["Sector"] == sector]
            if g.empty:
                continue
            inner = []
            for ind, gi in g.sort_values("Score", ascending=False).groupby("Industry", sort=False):
                inner.append(f"<i>{esc(ind)}</i>")
                for _, r in gi.iterrows():
                    tag = " 🔺" if r["Status"] == "EXTENDED" else ""
                    inner.append(f"  {tv(r['Ticker'])}  {r['Close']:,.2f}  ·  RS {r['RS vs QQQ %']:+.0f}  ·  "
                                 f"{r['Ext. from D21 %']:+.1f}%{tag}")
            blocks.append(f"\n<b>{esc(sector)}</b>  ({len(g)})\n<blockquote expandable>" + "\n".join(inner) + "</blockquote>")
        blocks.append(links(url, "index.html"))

    return pack(["\n".join(x for x in m1 if x)]) + pack(blocks)


# ---------------------------------------------------------------- premarket
def premarket_messages(url):
    csv = latest("premarket_*.csv")
    with open(csv.replace(".csv", ".json"), encoding="utf-8") as f:
        s = json.load(f)
    try:
        pm = pd.read_csv(csv)
    except pd.errors.EmptyDataError:
        pm = pd.DataFrame()
    reg = s["regime"]
    gap = "n/a" if s["qqq_gap"] is None else f"{s['qqq_gap']:+.2f}%"
    qqq_icon = "📈" if (s["qqq_gap"] or 0) >= 0 else "📉"
    out = [f"🌅 <b>PRE-MARKET CHECK</b>  ·  {s['run_utc']}",
           LINE,
           f"{ICON[reg]} Market <b>{reg}</b>   {qqq_icon} QQQ <b>{gap}</b>",
           f"<i>Setups from {nice_date(s['screen_asof'])} close</i>"]
    order = ["TRIGGER", "NEAR", "GAP ABOVE", "WAITING", "INVALID"]
    label = {"TRIGGER": "✅ <b>WILL FILL AT OPEN</b>", "NEAR": "🔵 <b>NEAR BUY-STOP</b> (within 1%)",
             "GAP ABOVE": "⏫ <b>GAPPING ABOVE</b> — don't chase", "WAITING": "⏸ <b>WAITING</b> — order stays",
             "INVALID": "❌ <b>BELOW STOP</b> — cancel order"}
    if pm.empty:
        out.append("\n<i>No setups to check.</i>")
    for act in order:
        g = pm[pm["Action"] == act] if not pm.empty else pm
        if g.empty:
            continue
        out.append(f"\n{label[act]}")
        for _, r in g.iterrows():
            out.append(f"{tv(r['Ticker'])}  <i>{esc(r.get('Industry', ''))}</i>\n"
                       f"<pre>Pre-market {r['Pre-market']:>10,.2f}  {r['Gap %']:+.1f}%\n"
                       f"Buy above  {r['Buy-stop']:>10,.2f}  {r['vs Buy-stop %']:+.1f}%\n"
                       f"Stop loss  {r['Stop']:>10,.2f}</pre>")
    if reg == "RED" and not pm.empty:
        out.append("⚠️ <i>Market is RED — reference only.</i>")
    out.append(links(url, "premarket.html", "index.html"))
    return pack(["\n".join(x for x in out if x)])


# ---------------------------------------------------------------- paper trading
def paper_messages(url):
    books = []
    for path in sorted(glob.glob(os.path.join(HERE, "paper", "*", "events.json")), reverse=True):  # strict first
        with open(path, encoding="utf-8") as f:
            books.append(json.load(f))
    if not books:
        return []
    b0 = books[0]
    out = [f"💼 <b>PAPER TRADING</b>  ·  ${b0['start_cash']:,.0f} test  ·  {nice_date(b0['start_date'])} → {nice_date(b0['end_date'])}",
           LINE]
    # side-by-side scorecard of both books
    def col(b):
        s = b["stats"]
        return [f"${s['equity']:,.2f}", f"{s['return_pct']:+.2f}%", f"${b['cash']:,.2f}",
                f"{len(b['positions'])} / {len(b['pending'])}", str(s["trades"]),
                "-" if s["win_rate"] is None else f"{s['win_rate']:.0f}%",
                "-" if s["avg_r"] is None else f"{s['avg_r']:+.2f}R", f"{s['max_dd_pct']:.1f}%"]
    labels = ["Equity", "Return", "Cash", "Open/Orders", "Closed", "Win rate", "Avg R", "Max DD"]
    short = {"strict": "Strict", "all": "Setups"}
    cols = [col(b) for b in books]
    head = f"{'':<12}" + "".join(f"{short.get(b['book'], b['book']):>11}" for b in books)
    rows = [f"{lab:<12}" + "".join(f"{c[i]:>11}" for c in cols) for i, lab in enumerate(labels)]
    out.append("<pre>" + esc("\n".join([head] + rows)) + "</pre>")
    out.append("<i>Strict = all rules incl. market filter\nSetups = every setup, ignores the market filter</i>")

    verbs = {"BUY": "🟢 Bought", "SELL": "🔴 Sold", "PARTIAL": "🟡 Took partial", "ORDER": "⏳ Buy-stop set",
             "CANCEL": "✖️ Cancelled", "EXPIRE": "⌛ Expired", "SKIP": "↷ Skipped", "NOTE": "ℹ️"}
    for b in books:
        flag = "  🏁 FINISHED" if b.get("finished") else ""
        lines = []
        for e in b["events"]:
            t = f" {tv(e['ticker'])}" if e.get("ticker") else ""
            v = verbs.get(e["type"], e["type"])
            if e["type"] == "ORDER":
                lines.append(f"{v}{t} ×{e['shares']} @ {e['price']:,.2f} · stop {e['stop']:,.2f} · "
                             f"{esc(e['reason'].split(' · ')[-1])}")
            elif e["type"] == "BUY":
                lines.append(f"{v}{t} ×{e['shares']} @ {e['price']:,.2f} · stop {e['stop']:,.2f}")
            elif e["type"] in ("SELL", "PARTIAL"):
                mark = "✅" if e["pnl"] > 0 else "❌"
                lines.append(f"{v}{t} ×{e['shares']} @ {e['price']:,.2f}\n     {mark} {e['pnl']:+,.2f} "
                             f"({e['r']:+.1f}R) · <i>{esc(e['reason'])}</i>")
            else:
                lines.append(f"{v}{t} <i>{esc(e.get('reason', ''))}</i>")
        held = []
        for p in b["positions"]:
            r_now = (p["last_close"] - p["entry"]) / p["risk_per_share"]
            pnl = (p["last_close"] - p["entry"]) * p["shares"]
            held.append(f"💼 {tv(p['ticker'])} ×{p['shares']}  {p['entry']:,.2f} → {p['last_close']:,.2f}  "
                        f"{pnl:+,.2f} ({r_now:+.1f}R)")
        block = f"\n📒 <b>{esc(b['title'])}</b>{flag}\n<b>Today</b>\n" + ("\n".join(lines) if lines else "<i>No activity</i>")
        if held:
            block += "\n<b>Holding</b>\n" + "\n".join(held)
        out.append(block)
    if url:
        base = url.rstrip("/")
        out.append(f"\n<a href='{base}/paper.html'>📊 Strict book</a>  ·  <a href='{base}/paper-all.html'>📊 Setups book</a>")
    return pack(["\n".join(out)])


# ---------------------------------------------------------------- sending
def pack(blocks):
    """Join blocks into messages under Telegram's limit without cutting a block (keeps HTML tags intact)."""
    msgs, cur = [], ""
    for b in blocks:
        if cur and len(cur) + len(b) + 1 > LIMIT:
            msgs.append(cur)
            cur = ""
        cur += ("\n" if cur else "") + b
    if cur.strip():
        msgs.append(cur)
    return msgs


def send(messages):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        sys.exit("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set.")
    for m in messages:
        data = urllib.parse.urlencode({"chat_id": chat, "text": m, "parse_mode": "HTML",
                                       "disable_web_page_preview": "true"}).encode()
        with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=30) as r:
            print("Telegram:", json.load(r).get("ok"))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "close"
    url = os.environ.get("PAGES_URL", "")
    if mode == "close":
        msgs = close_messages(url) + paper_messages(url)
    elif mode == "paper":
        msgs = paper_messages(url)
    else:
        msgs = premarket_messages(url)
    if "--dry-run" in sys.argv:
        for i, m in enumerate(msgs, 1):
            print(f"===== message {i} ({len(m)} chars) =====\n{m}\n")
    else:
        send(msgs)


if __name__ == "__main__":
    main()
