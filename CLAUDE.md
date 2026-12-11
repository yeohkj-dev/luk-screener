# CLAUDE.md: project hand-off for any Claude session

Read this first. It describes what the project is, how it works, what was decided and why, and what could come next.
Repo: https://github.com/yeohkj-dev/luk-screener (public) · Pages: https://yeohkj-dev.github.io/luk-screener/

## 1. What this project is

The owner is a part-time swing trader based in Malaysia (MYT, UTC+8). They studied **Martin Luk's** trading method from
114 of his YouTube streams; the notes are in `research/`. Their goals:

- **Lower frequency** than Luk: no intraday screen time; about 3-6 trades a month.
- **Target: 50-100% a year.** They accept that this is elite and needs a trending market.
- **Long only.** They don't short. In a downtrend they go to cash.

So this repo holds a **daily/weekly-timeframe adaptation** of Luk's method, plus an **automated screener**. It runs on GitHub
Actions, publishes reports to GitHub Pages, and sends Telegram alerts. The adapted rules are in `STRATEGY.md`.

## 2. Files

| File | Role |
|---|---|
| `luk_screener.py` | Main close screen: market regime, trend/strength filters, setup detection, trade plan. Writes `output/screen_<date>.{html,csv,json}` |
| `premarket.py` | Reads the latest screen CSV, gets pre-market prices for setups, classifies each as GAP ABOVE / TRIGGER / NEAR / WAITING / INVALID. Writes `output/premarket_<date>.*` |
| `publish.py` | Copies reports to `docs/` (GitHub Pages): `index.html` = latest close, `premarket.html`, `archive.html`, `reports/`, plus the `app/` files. `refresh()` gives every page (old reports and the paper pages too) the current CSS, nav/tab bar and app tags |
| `notify_telegram.py` | Telegram alerts (`close` / `premarket`, `--dry-run` prints). Close run = msg 1 (market + checks, numbered setup cards with aligned `<pre>` buy/stop/qty/cost, sector bars) + msg 2 (watchlist: one collapsible `<blockquote expandable>` per sector, grouped by industry). Pre-market groups setups by action. Close run adds a paper-trading message (side-by-side scorecard of both books, plus today's activity and holdings); `paper` mode sends only that. `pack()` splits by whole blocks so HTML tags never break |
| `paper_trade.py` | Paper trading on a simulated $2,000 account, run after each close screen. Two books in `paper/<book>/` (state.json, trades.csv, equity.csv, events.json = latest run only, **history.csv = every event ever, append-only**): `strict` = all rules incl. market filter; `all` = every setup, ignores the market filter (tests the screening). Next-bar buy-stop fills (cancel if open > +3%), stop / gap stop, 1/3 partial at +2R (skip if +3R within 3 days), exit on close < 21 EMA from day 2, 1% risk (0.5% after 3 losses), whole shares. Test window `start_date`/`end_date` in config (2026-12-07 → 2026-12-31); at the end everything is closed and the book is marked finished. Pages: `docs/paper.html`, `docs/paper-all.html`, each with a day-by-day "Transaction & order history" (filters, ticker search, CSV download `docs/paper-<book>-history.csv`) |
| `wait_data.py` | First step of the close run: waits up to 20 min (every 5 min) until Yahoo's daily bars include the latest US session (last bar date = meta regularMarketTime date for QQQ/SPY/AAPL/MSFT/NVDA; holiday-safe). If still behind it writes `STALE=1` and carries on |
| `tv_fill.py` | `fill_latest(frames)`: when a Yahoo frame is missing the latest session, adds that day's OHLCV from TradingView's screener endpoint (`scanner.tradingview.com/america/scan`, free, no login; jlaw uses it too). Used in `luk_screener.download()` and `paper_trade.bars_for()`. Safe-guards: US tickers only (`BRK-B` → `BRK.B`), main exchanges only, never during a US session (09:30-16:15 ET), NYSE `HOLIDAYS` list (update each December), and no bar is added if TradingView's prices equal Yahoo's last bar. Limit: fills one day only; if Yahoo is 2+ sessions behind, the day in between is missing. The screen JSON has `tv_filled` (count); Telegram then shows "ℹ️ … came from TradingView". The workflow step "Check the data is current" fails (watchdog ⚠️) only if Yahoo was stale and TradingView filled nothing. Check by hand: `python tv_fill.py QQQ U` |
| `universe.txt` | Tickers to scan, one per line. Yahoo symbols; `.KL` / `.HK` work |
| `sector_cache.json` | Ticker → `{sector, industry}` cache from Yahoo `info` (old string-only entries are refetched). Edit by hand to override |
| `theme.py` | Shared page look (CSS, nav bar, light/dark mode, TradingView URL helper) used by all report pages. Also the phone app: `APP_NAME` ("Martin Screener"), `app_head()` (manifest/icon tags), `app_script()` (service worker + Install button), and on screens ≤760px the nav becomes a bottom tab bar with line icons (styled like the owner's Investment Tracker app in `D:\AI\Investment Account tracking`) |
| `app/` | Phone app (PWA) files: `manifest.webmanifest`, `sw.js` (network-first, cache fallback = works offline; bump `VERSION` when the shell changes), `icons/` (made with Pillow: candles over a rising 21 EMA). `publish.py` copies them to `docs/` |
| `.github/workflows/screener.yml` | Schedule plus manual dispatch (`mode=close|premarket`) |
| `output/` | Raw run results, committed by the bot (premarket reads the last screen from here) |
| `docs/` | GitHub Pages site, committed by the bot |
| `STRATEGY.md` | The adapted trading rules (what the screener encodes, plus the manual exit rules) |
| `research/` | Luk method research: `notes/*.md` (per-batch notes with `videoId@h:mm:ss` citations), `streams.txt` (video list), `Martin_Luk_Trading_Method_Complete.html` (full write-up) |

## 3. Screener logic (luk_screener.py)

- **Market regime (QQQ):** close > daily 21 EMA, 21 EMA rising over 5 days, 21 > 50 EMA, weekly close > weekly 21 EMA.
  4/4 = GREEN, 2-3 = YELLOW, 0-1 = RED.
- **Hard filters:** price ≥ $10; 20-day average dollar volume ≥ $20M; weekly close > weekly 21 EMA; weekly 9 > 21;
  daily 21 > 50 > 150; 21 rising; close > 50 EMA; close within 25% of the 52-week high.
- **RS** = 0.6×(3-month return − QQQ) + 0.4×(6-month return − QQQ).
- **Supports** (touched if today's low is within 1.5% and the close is not below): D21, D50, W9, W21, AVWAP from the 60-day swing high, AVWAP from the 60-day swing low.
- **Setups:**
  - PULLBACK: ≥3% off the 10-day high, ≥2 lower highs in the last 5 bars, touched a support.
  - UNDERCUT&RECLAIM: low below the 21 (or 50) EMA in the last 3 bars, close back above it, up day.
  - INSIDE DAY: inside bar near the 21 EMA or a support.
- **Status:** SETUP / SETUP (stop too wide, > `--max-stop` 8%) / WATCH / EXTENDED (> 8% above the 21 EMA).
- **Plan:** buy-stop = today's high × 1.001; stop = min(today's low, yesterday's low) × 0.998;
  shares = account × risk% ÷ (entry − stop), capped at `--max-pos` 25% of the account.
- **Score** ranks rows: RS + 4 per support touched + setup bonus + nearness to high − over-extension penalty.

## 4. Automation

- **Schedule:** the **relay timer** (`.github/workflows/relay.yml` + `.github/relay.py`, same design as the owner's other repos)
  runs all the time in about 5 h 40 min legs. It presses `screener.yml`'s Run workflow on time: **close at 09:00 MYT Tue-Sat**
  (the owner asked for 9 am) and **pre-market at 21:00 MYT Mon-Fri**, with `mode` and `source=timer`. It hands over by dispatching itself.
  Its own cron (`17 */4 * * *`) only restarts it if the chain breaks. Why: since late Nov 2026 GitHub's cron often runs 5-13 h late.
  `screener.yml` still has a backup cron (09:20 / 21:20 MYT). It skips itself if a successful run of the same mode exists in the
  last 20 h (`run-name` ends with the mode, which is how the relay and the skip check tell the modes apart).
  A pre-market run (cron or timer) that starts outside 11:00-15:00 UTC is skipped (stale). The commit step uses `pull --rebase -X theirs`
  and `continue-on-error`, so a clash on generated files can't block the Telegram alert. To change times, edit `SCHEDULE` in `.github/relay.py`.
  Check what it would do locally: `python .github/relay.py --dry-run`. Actions should always show one "Relay timer" run in progress.
- **Error alerts (Telegram):** the **watchdog** in `yeohkj-dev/jlaw-daily-report` (`.github/watchdog.py`, runs inside that repo's relay)
  also watches this repo (`REPOS` / `DEADLINES` entries for `luk-screener`). It sends 🚨 on a failed run and ⚠️ on a failed step with
  continue-on-error (e.g. Commit results). It sends ⏰ if no successful run by 09:45 MYT (close) / 21:40 MYT (pre-market),
  ⛔ if this repo's relay stopped, and ✅ on recovery. The messages are in Chinese, like the owner's other alerts, with "view error" / "run again" buttons.
  A new workflow or time here means editing those tables in the jlaw repo.
- **Repo secrets:** `TELEGRAM_BOT_TOKEN` and `TELEGRAM_CHAT_ID`. Both are already set. **The owner enters tokens
  themselves. Claude must not type or set bot tokens or other credentials**; give the owner the `gh secret set` command instead.
- **Repo variables:** `ACCOUNT` (default 10000), `RISK` (1.0), `PAGES_URL` (Pages link, used in Telegram).
  `PAPER_END_DATE` (YYYY-MM-DD, optional) extends or shortens the paper test; extending a finished test resumes it.
- **Run by hand:** `gh workflow run screener.yml -f mode=close` (or `premarket`) from inside the repo folder, or Actions → Luk screener → Run workflow
  (leave `source` empty). Don't use Re-run on an old run.
- The bot commits `output/`, `docs/` and `sector_cache.json` after each run, so **`git pull` before editing**.
- Git identity in this repo: `yeohkj-dev <yeohkj-dev@users.noreply.github.com>`. Don't use the owner's real email.

## 5. Decisions and history

- 2026-12-05: The research phase produced `research/` from 114 Luk streams (transcripts were kept locally, not in the repo).
- 2026-12-05: Adapted the method to daily/weekly entries with 4-8% stops, 1% risk and the 21-EMA trail (reasons in `STRATEGY.md`).
- 2026-12-05: Built the screener, sector grouping, pre-market check, Telegram alerts and the Actions schedule. The first runs succeeded.
- 2026-12-05: Telegram message labels sizing clearly ("Quantity: 29 shares ≈ $1,502"), not "29 sh", because the owner found "sh" unclear.
  It lists the full watchlist by sector with TradingView links.
- 2026-12-07: Made the repo **public** so GitHub Pages works on the free plan. The owner chose this knowing setups and share counts are visible.
  Added this CLAUDE.md, README.md and STRATEGY.md so another Claude account can continue the work.
- 2026-12-07: Redesigned the pages (regime hero, KPI tiles, setup cards, sector bars, watchlist tables with a filter box) and added the
  **industry** sub-category (e.g. Technology · Software - Infrastructure) to the pages and Telegram.
- 2026-12-07: Started a **paper-trading test** (two $2,000 books, 7-31 Dec 2026) to check whether the screening and the strategy work.
  The market was RED at the start, so the strict book may stay in cash; the setups-only book tests the setups themselves.
  Rule tests on synthetic bars all passed (fills, gap cancel, expiry, same-day stop, gap stop, partial, fast-3R hold, trail exit, end-of-test close).
- 2026-12-07: Owner extended the paper test to **2027-03-31** (repo variable `PAPER_END_DATE`) for a bigger sample.
  After 31 Mar 2027: review both books (win rate, avg R, drawdown) and decide whether to change the rules.
- 2026-12-08: GitHub started the 05:30 MYT close run ~10 h late, and a delayed pre-market run failed on a git rebase conflict in
  generated files. Fix: the close run moved to 09:00 MYT (owner's request), a stale pre-market guard was added, rebase now uses `-X theirs`, and Telegram still sends if the push fails.
- 2026-12-08: The owner asked for the same setup as jlaw-daily-report: added the relay timer (on-time runs), and added this repo to the jlaw
  watchdog (Telegram error alerts). Also fixed a bug in the watchdog: when the last step that ran failed, it showed the Post-cleanup log, not the error.
- 2026-12-09: The 09:00 MYT run was on time, but Yahoo (rate-limited, HTTP 429) still served daily bars only up to 12-07, so the report repeated yesterday's.
  Added `wait_data.py` (copied from jlaw's approach) and a stale-data line in Telegram. The backup cron's skip check now also counts a running or queued run.
- 2026-12-09: Owner asked for TradingView as the fallback: added `tv_fill.py` (latest session from TradingView when Yahoo is behind).
  Test: with Yahoo's last bar removed, the TradingView-filled screen was identical to the Yahoo screen (29 rows, same setups, same buy/stop to the cent).
  Yahoo stays the history source: TradingView has no official history API.
- 2026-12-10: Owner asked for the site as a phone app, like their Investment Tracker (a Firebase PWA). Made the Pages site an installable
  PWA named **Martin Screener**: home-screen icon, full screen, bottom tab bar, offline copy of the last-loaded pages, Install button.
  No APK yet; it could be wrapped later with the owner's `D:\AI\AndroidBuild` tools (as with Bear Pocket Penny).
- 2026-12-10: Owner said the page looked ugly and asked to beautify it. Redesigned all four tabs in `theme.py` plus the page markup:
  dark gradient masthead (`.mast`, market state as a glowing light, 0-4 trend-check meter), icon KPI tiles (`theme.kpi()`),
  setup cards as trade tickets (`.ticket`: a red→green bar with a dot showing the last close between stop and buy trigger),
  section headers with counts (`theme.h2()`), gradient sector bars, segmented tabs and an area equity curve on the paper pages.
  Setups the account can't afford now say "One share costs more than 25% of the account. Skip." instead of "0 shares / $0".
  Old report pages keep their old markup; `publish.refresh()` gives them the new CSS, so legacy classes must stay in `theme.CSS`.
- 2026-12-10: Pre-market page: cards are now grouped by action (TRIGGER, NEAR, GAP ABOVE, WAITING, INVALID; same order as Telegram)
  under a header row (`.grp`), and sorted by sector then industry inside each group. The owner asked why it wasn't grouped.
- 2026-12-10: Close screen: setup cards are grouped by sector too (owner said yes). Sectors with the most setups come first, then by industry;
  the number on each card is still its overall rank by score.
- 2026-12-11: GitHub's backup cron ran the 12-10 close at 15:26 UTC (14 h late, 1 h into the US session). The 10 h skip window had expired, so it ran,
  and Yahoo's half-day bar was used as the "12-10 close": TOST was stopped out on it and new orders placed. Fix: `tv_fill.drop_partial()`
  drops any bar of an unfinished session (in both the screener and the paper engine), the skip window is 20 h, and the paper books and
  `output/screen_2026-12-10.*` were rolled back to before that run so the 09:00 MYT run on 12-11 redid 12-10 with real closing prices.
- 2026-12-11: Owner asked for dates on the paper page and an order history to review later: `paper/<book>/history.csv` (append-only,
  backfilled from git history of events.json, minus the rolled-back run) and a collapsible day-by-day history section with
  Transactions / Orders / Skips & notes filters. Pending orders show the close they were placed after and the session they're valid for.
- 2026-12-07: Redesigned the Telegram messages (setup cards with aligned numbers, sector bars, collapsible watchlist per sector).

## 6. Ideas not built yet (ask the owner before starting)

- Backtest the daily-version rules on the universe to measure the real win rate, average R and drawdown.
- Expand the universe automatically (e.g. Nasdaq/NYSE stocks with $200M+ dollar volume; Luk's tier-1 liquidity bar).
- Track open positions: a manual `positions.csv` and alerts on a close below the 21 EMA or a stop hit.
- Sector ETF check: confirm the stock's sector ETF is also at support (Luk's "index sync").
- Update `actions/checkout` and `actions/setup-python` when Node 24 versions are required (Actions shows a deprecation warning).

## 7. Conventions

- Keep dependencies minimal: `yfinance`, `pandas`, `numpy`. Telegram uses the standard-library `urllib`.
- Test locally first: `python luk_screener.py`, `python premarket.py`, `python publish.py`,
  `python notify_telegram.py close --dry-run`. On Windows Git Bash, set `PYTHONIOENCODING=utf-8` for emoji output.
- This is not investment advice. Reports are filters, and the owner reviews every chart.
