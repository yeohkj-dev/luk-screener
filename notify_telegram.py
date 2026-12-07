"""
Send a Telegram summary of the latest run.

  python notify_telegram.py close       # after the close screen
  python notify_telegram.py premarket   # after the pre-market check
  add --dry-run to print the message instead of sending

Needs environment variables (GitHub Actions secrets):
  TELEGRAM_BOT_TOKEN   from @BotFather
  TELEGRAM_CHAT_ID     your chat id
  PAGES_URL            optional, e.g. https://<user>.github.io/<repo>/
"""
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


def latest(pattern):
    files = sorted(glob.glob(os.path.join(OUT, pattern)))
    return files[-1] if files else None


def esc(s):
    return str(s).replace("&", "&amp;").replace("<", "&lt;").replace(">", "&gt;")


def tv(t):
    """Ticker as a TradingView chart link (handles .KL / .HK / .SI / .T suffixes)."""
    sym = str(t)
    for suf, ex in ((".KL", "MYX"), (".HK", "HKEX"), (".SI", "SGX"), (".T", "TSE")):
        if sym.endswith(suf):
            code = sym[: -len(suf)]
            sym = f"{ex}:{code.lstrip('0') if ex == 'HKEX' else code}"
            break
    return f"<a href='https://www.tradingview.com/chart/?symbol={urllib.parse.quote(sym)}'><b>{esc(t)}</b></a>"


def close_message(url):
    csv = latest("screen_*.csv")
    df = pd.read_csv(csv)
    with open(csv.replace(".csv", ".json"), encoding="utf-8") as f:
        s = json.load(f)
    advice = {"GREEN": "Normal size, up to 4-6 positions.",
              "YELLOW": "Half size, A+ setups only.",
              "RED": "Stay in cash."}[s["regime"]]
    lines = [f"<b>📊 Luk screener — close {s['asof']}</b>",
             f"Market: {ICON[s['regime']]} <b>{s['regime']}</b> — {advice}",
             f"{s['in_trend']} stocks in trend"]
    if not df.empty and "Status" in df:
        st = df[df["Status"].astype(str).str.startswith("SETUP")]
        if not st.empty:
            risk_amt = s["account"] * s["risk"] / 100
            lines.append(f"\n<b>Setups</b> <i>(sized to risk {s['risk']}% = ${risk_amt:,.0f} "
                         f"of ${s['account']:,.0f} account)</i>")
            for _, r in st.iterrows():
                wide = "\n   ⚠️ stop wider than 8% — skip or wait for a tighter entry" if "wide" in r["Status"] else ""
                cost = r["Shares"] * r["Buy-stop"]
                lines.append(f"\n• {tv(r['Ticker'])} ({esc(r.get('Sector', ''))} · {esc(r.get('Industry', ''))}) — {esc(r['Setup'])}\n"
                             f"   Buy above: {r['Buy-stop']}\n"
                             f"   Stop loss: {r['Stop']} (−{r['Stop %']}%)\n"
                             f"   Quantity: {r['Shares']} {'share' if r['Shares'] == 1 else 'shares'} ≈ ${cost:,.0f} ({r['Position %']}% of account){wide}")
        else:
            lines.append("\nNo setups today.")
        sec = df.groupby("Sector").size().sort_values(ascending=False)
        lines.append("\n<b>Leading sectors:</b> " + ", ".join(f"{esc(k)} {v}" for k, v in sec.items()))
        w = df[df["Status"].isin(["WATCH", "EXTENDED"])]
        if not w.empty:
            lines.append(f"\n<b>📋 Watchlist ({len(w)})</b>\n<i>industry · price · RS vs QQQ % · % above daily 21 EMA</i>")
            for sector in sec.index:
                g = w[w["Sector"] == sector].sort_values(["Industry", "Score"], ascending=[True, False])
                if g.empty:
                    continue
                lines.append(f"\n<u>{esc(sector)}</u>")
                for _, r in g.iterrows():
                    tag = " 🔺extended" if r["Status"] == "EXTENDED" else ""
                    lines.append(f"{tv(r['Ticker'])} <i>{esc(r.get('Industry', ''))}</i> · {r['Close']} · RS {r['RS vs QQQ %']:+} · "
                                 f"{r['Ext. from D21 %']:+}%{tag}")
    if s["regime"] == "RED":
        lines.append("\n<i>Market filter is RED — setups are for reference only.</i>")
    if url:
        lines.append(f"\n<a href='{url}'>Full report</a>")
    return "\n".join(lines)


def premarket_message(url):
    csv = latest("premarket_*.csv")
    with open(csv.replace(".csv", ".json"), encoding="utf-8") as f:
        s = json.load(f)
    gap = "n/a" if s["qqq_gap"] is None else f"{s['qqq_gap']:+.2f}%"
    lines = [f"<b>🌅 Pre-market check</b> ({s['run_utc']})",
             f"Setups from {s['screen_asof']} close · market {ICON[s['regime']]} {s['regime']} · QQQ pre-mkt {gap}"]
    try:
        pm = pd.read_csv(csv)
    except pd.errors.EmptyDataError:
        pm = pd.DataFrame()
    if pm.empty:
        lines.append("\nNo setups to check.")
    else:
        emoji = {"GAP ABOVE": "⏫", "TRIGGER": "✅", "NEAR": "🔵", "WAITING": "⏸", "INVALID": "❌"}
        lines.append("")
        for _, r in pm.iterrows():
            lines.append(f"{emoji.get(r['Action'], '')} {tv(r['Ticker'])} {r['Action']} — pre {r['Pre-market']} "
                         f"({r['Gap %']:+}%), buy-stop {r['Buy-stop']} ({r['vs Buy-stop %']:+}%), stop {r['Stop']}")
        lines.append("\n<i>⏫ don't chase · ✅ fills at open · ❌ cancel order</i>")
    if url:
        lines.append(f"\n<a href='{url.rstrip('/')}/premarket.html'>Pre-market report</a>")
    return "\n".join(lines)


def chunks(text, limit=3800):
    """Split on line breaks so each Telegram message stays under the 4096-char limit."""
    out, cur = [], ""
    for line in text.split("\n"):
        if cur and len(cur) + len(line) + 1 > limit:
            out.append(cur)
            cur = ""
        cur += line + "\n"
    if cur.strip():
        out.append(cur)
    return out


def send(text):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        sys.exit("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set.")
    for part in chunks(text):
        data = urllib.parse.urlencode({"chat_id": chat, "text": part, "parse_mode": "HTML",
                                       "disable_web_page_preview": "true"}).encode()
        with urllib.request.urlopen(f"https://api.telegram.org/bot{token}/sendMessage", data=data, timeout=30) as r:
            print("Telegram:", json.load(r).get("ok"))


def main():
    mode = sys.argv[1] if len(sys.argv) > 1 else "close"
    url = os.environ.get("PAGES_URL", "")
    text = close_message(url) if mode == "close" else premarket_message(url)
    if "--dry-run" in sys.argv:
        print(text)
    else:
        send(text)


if __name__ == "__main__":
    main()
