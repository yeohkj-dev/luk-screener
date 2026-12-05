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
            lines.append("\n<b>Setups</b> (buy-stop / stop / shares)")
            for _, r in st.iterrows():
                wide = " ⚠️stop wide" if "wide" in r["Status"] else ""
                lines.append(f"• <b>{esc(r['Ticker'])}</b> ({esc(r.get('Sector', ''))}) {esc(r['Setup'])}\n"
                             f"   {r['Buy-stop']} / {r['Stop']} ({r['Stop %']}%) / {r['Shares']} sh{wide}")
        else:
            lines.append("\nNo setups today.")
        sec = df.groupby("Sector").size().sort_values(ascending=False).head(4)
        lines.append("\n<b>Leading sectors:</b> " + ", ".join(f"{esc(k)} {v}" for k, v in sec.items()))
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
            lines.append(f"{emoji.get(r['Action'], '')} <b>{esc(r['Ticker'])}</b> {r['Action']} — pre {r['Pre-market']} "
                         f"({r['Gap %']:+}%), buy-stop {r['Buy-stop']} ({r['vs Buy-stop %']:+}%), stop {r['Stop']}")
        lines.append("\n<i>⏫ don't chase · ✅ fills at open · ❌ cancel order</i>")
    if url:
        lines.append(f"\n<a href='{url.rstrip('/')}/premarket.html'>Pre-market report</a>")
    return "\n".join(lines)


def send(text):
    token, chat = os.environ.get("TELEGRAM_BOT_TOKEN"), os.environ.get("TELEGRAM_CHAT_ID")
    if not token or not chat:
        sys.exit("TELEGRAM_BOT_TOKEN / TELEGRAM_CHAT_ID not set.")
    data = urllib.parse.urlencode({"chat_id": chat, "text": text[:4000], "parse_mode": "HTML",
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
