# Strategy: Martin Luk's method, adapted for a part-time swing trader

Source research: `research/notes/*.md` (citations are `videoId@h:mm:ss` from his streams) and
`research/Martin_Luk_Trading_Method_Complete.html`.

## Luk's original style (from the streams)

- Trend following with **tight stops and a low win rate** (about 20% in 2026). Risk is **0.3-0.5% per trade**, over hundreds of trades a year.
- EMAs **9 / 21 / 50 / 150** on the weekly, daily, 60-min, 15-min, 5-min and 1-min charts. He doesn't use SMAs.
- Core setups:
  - Pullbacks into **rising** EMAs or an AVWAP, entered on an intraday candle-high break.
  - Undercut & reclaim.
  - Breakouts from bases where the EMAs converge.
  - Shorts: bounces into **declining** EMAs.
- He wants several supports at the same level, and the index (QQQ/SPY) at its own support at the same time.
- Exits: sell partials into strength, trail with the 9 EMA, cover shorts into weakness.
- Drawdowns: −26% (Dec 2025) and −35% (2024). He cuts size in losing streaks, sizes from his starting equity, and withdraws about 5% at equity peaks.

## Why it was adapted

His edge needs intraday timing and many trades. With about 50 trades a year and a 20% win rate, a long losing streak can
take a whole year's result. So we keep his **chart reading**, but enter and manage trades on the **daily and weekly charts**.

## The adapted rules

1. **Market filter:** trade only when QQQ is above its rising daily 21 EMA and above its weekly 21 EMA.
   - GREEN: normal size, 4-6 positions.
   - YELLOW: half size, A+ setups only.
   - RED: cash.
2. **Trend:** weekly close above the weekly 21 EMA; daily EMAs stacked 21 > 50 > 150 with the 21 rising.
3. **Strength:** stronger than QQQ over 3 and 6 months; within 25% of the 52-week high; liquid.
4. **Setup:** a 2-5 day pullback into the rising daily 21 EMA, weekly 9 EMA or AVWAP, an undercut & reclaim of the 21 or 50 EMA,
   or an inside day near support. More supports at the same level is better.
5. **Entry:** a **buy-stop just above the setup day's high**, placed the night before. Check the pre-market report:
   - ⏫ Gap more than 3% above the buy-stop: don't chase.
   - ❌ Price already below the stop: cancel the order.
6. **Stop:** below the setup day's or the previous day's low, usually 4-8%. Skip if it's more than 8%.
7. **Size:** risk **1% of the account** per trade, with no position over 25% of the account. Shares = (account × 1%) ÷ (entry − stop).
8. **Exits (manual):**
   - Sell about 1/3 into strength at +2-3R or on a big gap up.
   - Sell the rest on a **daily close below the 21 EMA** (use the 9 EMA when very extended).
   - If a trade goes +3R fast, hold it. That's a sign of a multi-week move.
9. **Risk control:**
   - Cut risk to 0.5% after 3-4 losses in a row.
   - Size from your starting equity, not your peak.
   - Don't raise size during a losing streak.
   - Consider withdrawing about 5% at new equity highs to avoid overtrading.

## What to expect (assumptions to check with a backtest)

These numbers are assumptions, not results:
- Win rate about 35-40%, average win about 4R, so about **+0.75R per trade**.
- About 50 trades × 0.75R × 1% risk ≈ 37% a year (about 45% compounded).
- Getting 50-70% needs 1.25-1.5% risk. 100% needs a strong trending year.
- Expect 15-25% drawdowns, and flat years in choppy or bear markets.

Not investment advice.
