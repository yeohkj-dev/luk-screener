# Luk screener

An automated swing-trade screener based on a daily/weekly adaptation of Martin Luk's EMA pullback method.

- **Latest report:** https://yeohkj-dev.github.io/luk-screener/
- **Pre-market check:** https://yeohkj-dev.github.io/luk-screener/premarket.html
- **Archive:** https://yeohkj-dev.github.io/luk-screener/archive.html

## What runs, and when (Mon-Fri)

| Run | UTC | Malaysia | Output |
|---|---|---|---|
| Close screen | 21:30 | 05:30 | Market regime, setups with buy-stop / stop / quantity, watchlist by sector |
| Pre-market check | 13:00 | 21:00 | Each setup's pre-market price vs its buy-stop (don't chase / fills at open / cancel) |

Each run updates the GitHub Pages report and sends a Telegram message with TradingView links.

## Run locally

```bash
pip install -r requirements.txt
python luk_screener.py --account 10000 --risk 1.0     # close screen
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
