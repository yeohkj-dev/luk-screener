# Luk screener

An automated swing-trade screener based on a daily/weekly adaptation of Martin Luk's EMA pullback method.

- **Latest report:** https://yeohkj-dev.github.io/luk-screener/
- **Pre-market check:** https://yeohkj-dev.github.io/luk-screener/premarket.html
- **Archive:** https://yeohkj-dev.github.io/luk-screener/archive.html

## What runs, and when

| Run | UTC | Malaysia | Output |
|---|---|---|---|
| Close screen + paper trading (Tue-Sat MYT, previous US session) | 01:00 | 09:00 | Market regime, setups with buy-stop / stop / quantity, watchlist by sector |
| Pre-market check (Mon-Fri) | 13:00 | 21:00 | Each setup's pre-market price vs its buy-stop (don't chase / fills at open / cancel) |

Each run updates the GitHub Pages report and sends a Telegram message with TradingView links.
Runs are started on time by the **Relay timer** workflow (GitHub's own cron is often hours late, so it is only a backup that skips itself if the run already happened). A pre-market run that starts after 15:00 UTC is skipped, because the market is already open.
Failures, missed runs and a stopped relay are reported to Telegram by the watchdog in the `jlaw-daily-report` repo.

## Phone app (Martin Screener)

On Android, open https://yeohkj-dev.github.io/luk-screener/ in Chrome and tap **📲 Install app** (or ⋮ → Install app / Add to Home screen).
On iPhone, open it in Safari → Share → Add to Home Screen. It opens full screen with a bottom tab bar, updates itself after every run, and shows the last-loaded pages offline.

## Run locally

```bash
pip install -r requirements.txt
python luk_screener.py --account 2000 --risk 1.0     # close screen
python premarket.py                                   # pre-market check
python publish.py                                     # refresh docs/
python notify_telegram.py close --dry-run             # preview the Telegram text
```

Run it from GitHub: **Actions → Luk screener → Run workflow**, or `gh workflow run screener.yml -f mode=close`.

## Settings

- **Tickers:** edit `universe.txt`.
- **Account size and risk:** repo variables `ACCOUNT` and `RISK` (Settings → Secrets and variables → Actions → Variables).
- **Telegram:** secrets `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`.

## More

- `STRATEGY.md`: the trading rules.
- `CLAUDE.md`: full project hand-off: logic, decisions, ideas.
- `research/`: Martin Luk method notes from 114 streams.

Not investment advice. The screener narrows the list; review every chart yourself.
