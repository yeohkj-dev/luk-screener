# Martin Luk — trading method extracted from 11 live streams (batch b1_ac)

Sources (videoId | title | stream date):
- uN-4AR4OKYU | Waiting | 2 Dec 2025
- t8DxEdoPhXE | AEVA $30 | 9 Jan 2026
- h9QSoeXx7eM | Watchlists | 11 Feb 2026
- gpNtx3ZOZ-w | 2 cents | 13 Feb 2026
- wiyv0ISHiHk | Wait for the close | 18 Feb 2026
- f2cY0ph_0FE | Memory shorts | 2 Mar 2026
- y5Cx9UfXgqs | Waiting for memory shorts | 10 Sep 2026
- rrTaA0m7WxA | Another gap | 14 Sep 2026
- qAbZe_GD42w | FOMC special (100th episode) | 16 Sep 2026
- z_IxO8qskgs | Short updates | 12 Oct 2026
- iMBI3ZcQ6sU | SOXX short | 28 Oct 2026

Citations use `videoId@h:mm:ss`. These are auto-captions; "[?]" marks uncertain ticker or word readings.

---

## 1. Setups (long and short)

### Indicators and chart stack (stated explicitly)
- **EMAs: 9, 21, 50, 150** on daily, weekly, hourly (60-min), 15-min, 5-min and 1-min charts. He picked the 9 from day-trading videos and kept it because "the price is respecting it". He tried 100, 150 and 200 for the long EMA and kept 150. He uses EMAs, not SMAs, because they are smoother on fast trending stocks (f2cY0ph_0FE@1:02:07–1:04:09).
- He uses a different EMA setting for crypto ("this is the 15 EMA… same principle"), plus 4-hour 50/150 EMAs on crypto and metals (f2cY0ph_0FE@0:42:35, @1:24:06; y5Cx9UfXgqs@0:59:18).
- **Anchored VWAP (AVWAP)** is TradingView's built-in tool. He was using HLC/3 and is considering OHLC/4, but says the difference is tiny (gpNtx3ZOZ-w@0:39:31–0:43:49). He uses whichever anchor "the price respects the most" (gpNtx3ZOZ-w@1:46:52). Anchors he names:
  - swing high, or the first day of a pullback (uN-4AR4OKYU@0:04:58)
  - all-time high (f2cY0ph_0FE@0:05:32; y5Cx9UfXgqs@0:41:47)
  - the open, i.e. an intraday AVWAP (y5Cx9UfXgqs@0:39:34; qAbZe_GD42w@0:42:18)
  - an undercut-and-rally pin-bar low (y5Cx9UfXgqs@0:44:53)
  - a swing low or earnings day (f2cY0ph_0FE@0:49:50)
  - a weekly AVWAP (gpNtx3ZOZ-w@0:30:41)
- Other indicators on screen: dollar volume, market cap, ATR (or ADR), LoD distance, and the 4 EMAs. He uses one monitor and TradingView Essential, the cheapest plan (iMBI3ZcQ6sU@0:49:04; gpNtx3ZOZ-w@1:44:00).
- He does **not** use Level 2 (f2cY0ph_0FE@1:41:16), volume analysis for VCPs (iMBI3ZcQ6sU@1:00:33), fundamentals ("I'm looking at the technicals only", gpNtx3ZOZ-w@2:09:26) or many trend lines (gpNtx3ZOZ-w@0:53:25).

### Long setups
1. **Pullback to rising EMAs / AVWAP, with the EMAs converging.** He now trades pullbacks more than breakouts:
   - "now I'm trading more pullbacks" (gpNtx3ZOZ-w@0:53:25)
   - Ideal TSLA entry: pullback to the hourly 21 EMA, EMAs converging, a higher low, near the daily 50 and daily 9 EMA (uN-4AR4OKYU@0:09:21)
   - LMND: "pullback to the anchor VWAP and also the 9 EMA" (uN-4AR4OKYU@0:13:34)
   - He prefers to buy a pullback that holds above the 9 and 21 EMA, at least on the hourly chart (t8DxEdoPhXE@1:06:26)
   - **"Handshake entries"**: leaders come back to the EMAs or tighten up 2–3 weeks after he adds them to a watchlist (h9QSoeXx7eM@1:27:17)
2. **Weekly structure first.** Typical language: "most important the weekly structure… pullback and then sharp reclaim" (RIVN, uN-4AR4OKYU@0:04:58).
   - TSLA weekly was a "classic VCP… cup with handle" (uN-4AR4OKYU@0:10:21).
   - The weekly finding support at the rising 9/21 EMA is a plus (CYBR[?] t8DxEdoPhXE@0:40:24; USO z_IxO8qskgs@1:31:16).
3. **Breakout of a small range or flag on the hourly or 5-min chart**, inside the daily setup.
   - RIVN: "kind of a range breakout in the hourly chart" (uN-4AR4OKYU@0:04:58).
   - **Inside-day and double-inside-day breakouts** (AEVA, t8DxEdoPhXE@0:05:35 and @1:03:09). He treats long lower wicks on the inside days as bonus points.
   - **Inside-week breakout** (HOOD, t8DxEdoPhXE@0:55:10).
4. **Previous-day-high breakout** (HOOD, BBAI and other candidates: uN-4AR4OKYU@1:15:45, @1:18:32; t8DxEdoPhXE@1:10:32).
5. **Undercut and reclaim / undercut and rally:**
   - NAPAS[?] (uN-4AR4OKYU@0:34:21)
   - GME's V-shaped rally after the first 15 minutes (h9QSoeXx7eM@0:36:35)
   - USO daily undercut-and-rally (z_IxO8qskgs@1:31:16)
   - Reclaim of all EMAs after opening below the prior day's low (BBAI, t8DxEdoPhXE@1:11:32)
6. **EP / gap-up (episodic pivot):**
   - Likes a gap above a multi-month base or swing high, and above weekly resistance such as the weekly 150 EMA (BLLY[?]/"Bley", gpNtx3ZOZ-w@0:11:16–0:13:23; AET[?] EP gpNtx3ZOZ-w@0:21:53, "I love buying the breakouts of a base for several months").
   - He **skips EP longs when the market is weak**: "If this happened in May or June last year, this will be a really good EP that I would take, but not today" (gpNtx3ZOZ-w@0:23:03).
   - He also skips a gap that runs into an overhead AVWAP, or one whose base has too short a right side (ALO[?], t8DxEdoPhXE@0:36:45).
7. **Parabolic long (mean reversion):** COIN after a steep drop into a key prior swing level (~120) would be "a pretty solid parabolic long entry" (gpNtx3ZOZ-w@1:16:03–1:17:05). He discussed this but did not take it.
8. **Breakouts from tight bases** (A+ example: SNDK cup with handle, clean breakout, t8DxEdoPhXE@1:08:31).
   - He calls buying extended breakouts "low win rate". If he takes one, he uses smaller size (HOOD, t8DxEdoPhXE@0:50:56).
   - When the daily chart is loose, he sizes 10–20% smaller even with a tight stop (t8DxEdoPhXE@1:09:31).
9. **Base-quality filters:**
   - Wants the stock to go 1–2 days sideways after a wide-range day (UNITY t8DxEdoPhXE@0:53:04; LAC uN-4AR4OKYU@0:28:04).
   - Wants the flag in the upper part of the base and above the AVWAP (LUMN t8DxEdoPhXE@0:14:21, @0:46:53).
   - Wants the EMAs to "catch up" before buying (t8DxEdoPhXE@1:19:12).
   - "Tightness and orderly… come together" (t8DxEdoPhXE@1:27:09).
10. **Relative strength.** Sector strength is "sufficient but not necessary". True leaders often lead their whole sector (uN-4AR4OKYU@0:11:24). He compares RS against the sector ETF, e.g. NET vs IGV (h9QSoeXx7eM@0:19:25). He prefers smaller-cap leaders because "it's easier for a 15B market cap stock to double than an 80B" (SMTC vs BE, qAbZe_GD42w@0:36:43).

### Short setups (the main focus in 2026)
1. **Pullback short (bounce into declining EMAs).** This is his core short setup.
   - Rule set he offered as an easy approximation: pullback into the 9 and 21 EMA, with 9 < 21 < 50 < 150 (iMBI3ZcQ6sU@1:22:37).
   - "Shorting where the EMAs are coming close together is… the best risk reward" (f2cY0ph_0FE@1:33:14).
   - Example: the weekly chart is rejected from the 21 EMA, the daily closed below the 9 and 21, and the EMAs are close together. "the spot that I love to trade" (LEAF[?] wiyv0ISHiHk@0:05:36).
2. **Gap up into declining EMAs or an unfilled gap**, then a fade.
   - "I really like a gap up… closer to the declining EMAs" (h9QSoeXx7eM@0:04:56).
   - SMR: shorted a "gap up into the 9 EMA" (gpNtx3ZOZ-w@0:06:51).
   - He treats **gaps as support/resistance only**. He does not believe gaps must fill (qAbZe_GD42w@1:28:41–1:43:57).
3. **Rally into an AVWAP from a swing high or ATH**, with confluence:
   - an unfilled gap, prior swing highs, the declining daily 50, and the weekly 9/21 (ARM y5Cx9UfXgqs@0:44:53–0:47:58)
   - the AVWAP from the ATH (SNDK f2cY0ph_0FE@0:33:57; AXTI y5Cx9UfXgqs@0:41:47)
4. **Failed breakout / upthrust / "Wyckoff spring" fakeout, then short.**
   - Waited for a "failed breakout to really pull the trigger" on gold (y5Cx9UfXgqs@0:38:32).
   - A clean weekly breakout followed by a gap down below the weekly 9 is "a pretty standard fakeout… upthrust" (rrTaA0m7WxA@0:13:47).
5. **First lower high after a parabolic run.** After a parabolic top, the stock pushes up again, forms a lower high, then breaks down. He cites dot-com charts (CSCO), MSTR weekly, gold, and the semis in 2026 (z_IxO8qskgs@0:48:15–0:57:16; gpNtx3ZOZ-w@1:23:45–1:31:30).
6. **Loss of the 9 EMA, then the first pullback into the declining 9.**
   - For gold and silver: "after they lose the 9 EMA first and then the first pullback into a declining 9 EMA" (f2cY0ph_0FE@1:26:36).
   - "I'm not going to take the shorts before it closes below the 9 EMA" (silver, t8DxEdoPhXE@1:00:16).
   - SNDK "has to close below the 9 EMA for at least two to three days" (wiyv0ISHiHk@0:14:23).
7. **Relative-weakness pick within a group.**
   - Short the weakest close and most liquid name: IONQ vs RGTI/QBTS (y5Cx9UfXgqs@0:54:21).
   - SNDK made a lower high while WDC and STX made higher highs (gpNtx3ZOZ-w@2:00:29).
   - "CK [STX/Seagate?] is a weaker one. We should have traded this one rather than WDC" (f2cY0ph_0FE@0:22:42).
8. **Weekly parabolic leaders.** He expects them to pull back to at least the weekly 9 EMA, or "really want it pull back to the weekly 50" (SNDK h9QSoeXx7eM@1:02:37, @1:46:30). He shows historical examples where parabolic weekly runs returned to the weekly 50.
9. **Things he avoids:**
   - Shorting stocks stronger than their sector ETF (SHOP vs IGV, h9QSoeXx7eM@0:20:46).
   - Shorting right after a strong close (gpNtx3ZOZ-w@0:28:38).
   - Shorting into a gap down (rrTaA0m7WxA@0:06:35).
   - Shorting when the intraday EMAs are still rising at the open (t8DxEdoPhXE@1:22:23).

### Opening range, LoD and HoD logic
- He takes 5-min opening-range-high breakouts and 1-min candle breakouts:
  - TSLA 2x ETF: "1-minute candle breakout… breaks out from all the EMAs… five-minute opening range high" (uN-4AR4OKYU@0:07:15)
  - HOOD at the ORB (t8DxEdoPhXE@0:55:10)
- **He has reduced first-15-minute ORB trades**: "I'm trading less of the opening range high breakouts especially for the first 15 minutes" (h9QSoeXx7eM@0:35:34).
- Short version: a 5-min or 15-min "breakdown" candle. "Opening range breakdown is the play today" (h9QSoeXx7eM@0:48:03).
- Short entries also come on an opening-range pullback into the AVWAP (SpaceX, iMBI3ZcQ6sU@1:04:27).
- Stops sit at the LoD for longs and the HoD for shorts (see section 3).
- A preferred short entry is "a spike up first after the open… takes out yesterday high or previous bar high and then reverses" (t8DxEdoPhXE@1:22:23). He calls this "easier to short the fake" when the push happens in the first hour (z_IxO8qskgs@0:40:46).

---

## 2. Entry triggers and timing
- **Premarket:** he finishes his scan in the morning, Hong Kong time. He then plans pullback entries around gap-ups or gap-downs and reads the index reaction to the hourly or declining EMAs (h9QSoeXx7eM@0:03:54–0:04:56). He occasionally enters in premarket or after hours, mainly for liquid commodities and crypto (e.g. a gold short "premarket", h9QSoeXx7eM@0:03:54; y5Cx9UfXgqs@0:28:19).
- **First 15 minutes:**
  - "try to avoid trading in the first 15 minutes" (h9QSoeXx7eM@0:42:36)
  - "The first 15 minutes is better to just sit out and observe" (wiyv0ISHiHk@0:26:40)
  - "I really don't like shorting into the weakness, especially the first 15–30 minutes" (z_IxO8qskgs@1:20:34)
  - He notes the first-15-minute chop has been "a very clear pattern since 2023", with wider spreads in that window (h9QSoeXx7eM@0:36:35).
- **Trigger timeframes:**
  - 1-min candle breakout or breakdown, or a 1-min close below the 9 EMA (iMBI3ZcQ6sU@1:02:27)
  - 5-min candle breakout or breakdown
  - 15-min breakdown (SNDK, wiyv0ISHiHk@0:13:10)
  - Retest of the AVWAP or of the declining 9 or 21 EMA on lower timeframes if he missed the first reversal. "I trade both" (qAbZe_GD42w@1:34:29–1:36:32)
  - He prefers the first lower-timeframe reversal.
- **Wide stop on the 5-min trigger:** he will enter on a green 1-min candle into the 9 EMA or AVWAP instead of waiting for the 5-min breakdown, if the 5-min stop "will be too wide for me" (SMR, gpNtx3ZOZ-w@0:07:58).
- **"Wait for the close":**
  - In choppy markets he waits for the daily close, or the weekly close, to confirm a reclaim or a loss of an EMA before getting aggressive. "We need the close to confirm the strength" (wiyv0ISHiHk@1:13:23; uN-4AR4OKYU@1:28:13).
  - SNDK short: "I waited for the week close. So it closed below the 9… decided to short if we got a bounce in the next days" (z_IxO8qskgs@1:08:09).
  - Exits can also wait for the close: "If it closes above the 9 EMA today then I'm probably selling it in the after hours" (wiyv0ISHiHk@0:45:14).
- **Orders:** market orders for entries (f2cY0ph_0FE@1:07:05). Limit orders sometimes, which have missed fills by a few cents (z_IxO8qskgs@1:03:39, @1:17:11; iMBI3ZcQ6sU@0:12:01). Hard stop orders (uN-4AR4OKYU@1:35:49).
- **Re-entries:**
  - Every re-entry counts as an independent trade (qAbZe_GD42w@1:33:26).
  - He re-enters repeatedly, e.g. SNDK short tried 4–5 times on 13 Feb (gpNtx3ZOZ-w@1:45:01, @2:46:43).
  - "even if this trade fails… I would still look for another opportunity" (uN-4AR4OKYU@0:05:58).

---

## 3. Stops and position sizing
- **Stop placement:**
  - LoD for longs (uN-4AR4OKYU@0:07:15), HoD for shorts. "Generally I'm setting at the high of day and it's around 1%" (iMBI3ZcQ6sU@0:57:26).
  - Optimal stop is about 1.5%. 2% is "a little bit wider but still acceptable" (uN-4AR4OKYU@0:08:17).
  - Pushing for stops **below 1%** in 2026 (qAbZe_GD42w@0:57:14). A 15-min breakdown entry gave under 1.5% (z_IxO8qskgs@1:18:11).
  - Sometimes he uses the 5-min trigger candle's high instead of the HoD, which got him stopped (ARM, y5Cx9UfXgqs@0:49:15). Tradeoff: "not setting a stop at the high of day and then I got taken out" (rrTaA0m7WxA@0:21:03).
  - In extended hours he uses the entry candle's or prior candle's high/low with stop-limit orders, then switches to RTH-only stops after the open (y5Cx9UfXgqs@0:32:10, @0:34:54).
- **Risk per trade:**
  - **About 0.3% of account in 2026.** "I'm risking less this year… only around 0.3%" (wiyv0ISHiHk@0:15:24; f2cY0ph_0FE@1:17:46; gpNtx3ZOZ-w@2:46:43).
  - With a very tight stop he risks 0.1–0.2%. With a 1% stop, 0.2–0.25% (iMBI3ZcQ6sU@0:57:26, @1:00:33).
  - Long-term commitment: hard stop and "maybe 0.3%… less than 0.5% for each trade", even 10 years from now (uN-4AR4OKYU@1:34:27).
  - One trade had a "3% stop… I'm going to take around a 2% stop… so be a 5% trade", which reads as a 5% position (uN-4AR4OKYU@1:10:01).
  - High-conviction exception: he added to the SNDK short and "used a high risk for this trade" (z_IxO8qskgs@1:09:10).
- **Daily drawdown limit:** a 3% "mental stop" counting only new trades that day, not unrealized losses on existing positions. "I have to lose 10 trades in a row to get 3%" (f2cY0ph_0FE@1:17:46–1:21:00).
- **Exposure and margin:**
  - Uses margin heavily. "I'm about 300% short" (f2cY0ph_0FE@1:30:55).
  - "quite heavily short… with margin, with a huge exposure" (z_IxO8qskgs@0:26:55).
  - Repeatedly "ran out of buying power" (gpNtx3ZOZ-w@2:14:24; iMBI3ZcQ6sU@0:28:22).
  - A 2% index gap against him would be "maybe a 10% drawdown in my portfolio" (f2cY0ph_0FE@1:40:16).
  - Avoids adding big size before a long weekend because of gap risk (gpNtx3ZOZ-w@0:05:51, @2:17:39).
- **Number of new positions** depends on the profit cushion in existing positions and the market stage. Early in a new uptrend means more positions; an extended market means fewer (uN-4AR4OKYU@1:30:22).
- **Sizing up or down:**
  - Sizes up after cushions build. "it helps to build some cushions… I can really size up when… the ETF is really confirming" (z_IxO8qskgs@1:00:36, @1:27:45).
  - Sizes down in drawdowns. In a roughly 20% drawdown he shorted only one of three quantum names (y5Cx9UfXgqs@0:55:25–0:56:26).
  - Starts small again after big drawdowns (h9QSoeXx7eM@0:11:32).
  - Scales down when his equity curve makes lower highs (iMBI3ZcQ6sU@1:15:49).
- **Breakeven stops:**
  - On longs, about 90% of the time he moves the stop to breakeven once the daily 9 EMA crosses above his entry price, e.g. CCJ entry ~93.55 (h9QSoeXx7eM@0:55:58).
  - He leaves the stop alone if the stock is choppy or the market is pulling back into support (h9QSoeXx7eM@0:57:02).
  - On shorts at the start of a downtrend, he deliberately does not raise stops to breakeven (z_IxO8qskgs@1:10:53–1:13:01).
  - Stops are tighter when the market stage is poor or he is in a drawdown (z_IxO8qskgs@1:14:01–1:16:03).
- **Overnight:** he holds overnight if not stopped out. He doesn't watch the close because of the Hong Kong timezone (uN-4AR4OKYU@1:38:33).

---

## 4. Exits and profit taking
- **Sells or covers into strength or weakness:**
  - Covers shorts more aggressively than he sells longs. "I take profit more aggressively for shorts" (h9QSoeXx7eM@1:35:43).
  - Covered ONDS and SMR shorts on a reversal day.
  - Partially covered into gap-downs and flushes: IWM extended from the 9 EMA (rrTaA0m7WxA@0:12:29); "cover some shorts into the weakness before the weekend" (gpNtx3ZOZ-w@1:14:57); partial covers at the open on a gap down (f2cY0ph_0FE@0:04:30).
- **Big mistake pattern:** not selling into strength at equity peaks. "the largest drawdown… after your equity peaks when you're not selling all your positions into strength" (qAbZe_GD42w@1:15:11).
- **Trailing:**
  - Holds until a close beyond the 9 EMA. Long held "for the close" and sold if it closed above the 9 EMA (short context: wiyv0ISHiHk@0:45:14).
  - "None of those trades are violating the declining 9 EMA" is why he held shorts through a strong day (iMBI3ZcQ6sU@1:12:40).
  - Choppy names: trail with the 21 EMA or "keep selling into strength" (BBAI, t8DxEdoPhXE@1:13:36).
- **Target-based holds:** plans to hold gold and silver shorts to the **weekly 50 EMA** ("really hope I can follow the plan and not exit early", gpNtx3ZOZ-w@0:09:01).
- **Market-stage-based exits:**
  - In a poor market he exits longs on the first break of the 9 EMA or the prior candle's low, without waiting for a close or the 21 EMA (SNDK long, z_IxO8qskgs@1:14:01).
  - When doing well he holds bigger for larger moves. In drawdowns he takes profits sooner (z_IxO8qskgs@1:15:03–1:16:03).
- **Event risk:** closed the SK Hynix short and stopped AXTI before earnings. Sold UVXY when the market showed no weakness (iMBI3ZcQ6sU@0:07:12, @0:10:40).
- **Self-critique:**
  - Sold longs too early (e.g. "calendar"[?], sold 30 Sep "for no specific reason") because he couldn't handle long and short at once on margin (z_IxO8qskgs@0:27:55).
  - Panic-covered QBTS near the HoD, then re-shorted 15–30 minutes later (z_IxO8qskgs@1:25:32).

---

## 5. Shorting method
- **What he shorts:**
  - Former parabolic leaders: memory (SNDK, MU, WDC, STX, SK Hynix ADR) and semis.
  - Speculative small caps: quantum (IONQ, QBTS, RGTI), nuclear (SMR, OKLO[?]), space (RKLB, ASTS, SpaceX after its IPO), drones (ONDS).
  - Crypto proxies (MSTR, COIN, CRCL "circle"), precious metals (gold, silver), NVDA, QQQ, IWM-linked small caps (AXTI).
  - He states he shorts leaders that are breaking down, not only the laggard watchlist: "I'm already shorting MU and SNDK. These two are definitely not the lagging ones" (h9QSoeXx7eM@1:22:58). He recommends that newer short sellers stick to the lagging list.
- **Conditions:**
  1. Stock under declining EMAs. Ideally 9 < 21 < 50 < 150 and the weekly under the 9/21.
  2. A bounce or gap into resistance: declining 9/21/50 (daily or hourly), AVWAP from a swing high or ATH, unfilled gap, prior swing low or high. "you have to short it at the resistance… not in the middle of nowhere" (h9QSoeXx7eM@1:31:24).
  3. Market and sector must cooperate.
  4. Evidence of distribution or a topping pattern: huge-volume reversal after earnings, weekly distribution (SNDK, h9QSoeXx7eM@1:31:24–1:32:27).
- **Instruments:**
  - Inverse and leveraged ETFs are preferred when liquid: "I would prefer inverse ETF if there's any" (MU inverse "MUD" rejected as too low-priced and illiquid, h9QSoeXx7eM@1:04:05).
  - DUST used for the gold short (y5Cx9UfXgqs@0:38:32). Note: the transcript says "inverse ETF on the gold". DUST is actually inverse gold miners.
  - "Bear triple ETF for semis" (SOXS) noted after a reverse split (f2cY0ph_0FE@1:01:01).
  - Semi ETF shorts, "SOXX short" stream title (z_IxO8qskgs@0:58:29–1:00:36, @1:19:34).
  - TSLA 2x ETF for a long (uN-4AR4OKYU@0:07:15).
  - Long UVXY as a volatility play (iMBI3ZcQ6sU@0:07:12, @0:19:21).
  - Liquidity rule: "maybe $100 million volume per day, the higher the better". He chooses ETF vs stock "based on the vibe" (iMBI3ZcQ6sU@0:55:39).
- **Timing:**
  - Prefers to short near the highs of a bounce to "nail the turning point", which builds a cushion to size up later (z_IxO8qskgs@1:00:36).
  - He also accepts shorting after a close below the 9 EMA.
  - The weekly close is used for confirmation (SNDK Oct 2026).
- **Being early is his main short-side flaw:** "I'm getting too early again like always" (y5Cx9UfXgqs@0:10:10). Being early "slowly drains your mental and financial capital" through paper cuts (z_IxO8qskgs@0:46:13). He had about 10 losses shorting SpaceX from late August 2026 (iMBI3ZcQ6sU@1:04:27).
- **Shorts move faster than longs.** If he misses the early entries he won't catch the move (z_IxO8qskgs@0:47:14).
- **Gap-up shorts in stage 4 stocks:** "I haven't studied enough… could be a play" (gpNtx3ZOZ-w@1:36:15).

---

## 6. Market regime, breadth and exposure management
- **Index EMAs:**
  - Watches QQQ, SPY, IWM, RSP (equal weight) and sector ETFs (IGV, semis, memory ETF) against the daily 9/21/50/150 and weekly 9/21/50.
  - "Before a strong close above them I will look for the short side only… QQQ EMAs trending down and weekly under 9 and 21" (f2cY0ph_0FE@1:27:37).
  - "If I'm playing long, I don't want QQQ under the 9 and 21 [weekly]" (f2cY0ph_0FE@0:39:29).
  - "As long as IWM is not going to close above the 9 EMA, fine for the shorts" (gpNtx3ZOZ-w@1:01:55).
  - Hourly 9 EMA is a key intraday level for QQQ and SPY (wiyv0ISHiHk@0:22:08).
- **Leader EMAs as a regime signal:**
  - NVDA rejecting from the weekly 9 and daily EMAs after a gap into them "is not a good sign for the whole market" (uN-4AR4OKYU@0:18:40–0:20:42).
  - MU and SNDK are "the top leaders… past 3–6 months", so their behaviour sets aggression (h9QSoeXx7eM@0:32:01).
  - Healthy rotation means other sectors rise along with tech (t8DxEdoPhXE@0:33:53).
- **Breadth and feedback:**
  - "low breadth and also the trade feedback… not favorable for being aggressive" (uN-4AR4OKYU@0:17:40).
  - Declining breadth means fewer stocks hold their EMAs, and support turns into resistance (y5Cx9UfXgqs@1:04:04).
  - Failed breakouts in leaders are a sign to skip longs (h9QSoeXx7eM@1:50:44).
  - The software-sector reaction to a gap decides whether the broad market follows through (rrTaA0m7WxA@0:07:58).
- **Flip rules:**
  - He picks one side. "I don't think I'm trading good enough to trade both long and short at the same time" (f2cY0ph_0FE@0:10:11).
  - "I decided to take my side this year… not going to do the longs here and the shorts there" (t8DxEdoPhXE@1:23:28).
  - Flipping in chop gets you "chopped up" on both sides (f2cY0ph_0FE@1:22:00).
  - If longs get no traction he flips to shorts, and vice versa (iMBI3ZcQ6sU@1:14:48).
- **Market stage:**
  - Discussed whether we're at the start, middle or extended part of an uptrend.
  - QQQ weekly "flagging for months then losing [the 9/21]… reminds me of the 2022 bear market" (gpNtx3ZOZ-w@2:26:05).
  - He calls this "one of the longest choppy markets since 2020" (gpNtx3ZOZ-w@1:51:42).
  - Post-June 2026 sideways market was "mentally challenging… especially for the shorts" (z_IxO8qskgs@0:28:56).
- **Fast markets:**
  - "the market is getting faster and faster… go aggressive in 2–3 days… then just manage them and don't take new trades" (iMBI3ZcQ6sU@1:09:32–1:10:32).
  - The great days announce themselves: "you'll get 20s, 30s setups in a single day" (qAbZe_GD42w@1:38:50).
- **Index volatility:** QQQ ADR is now about 1.6% vs about 0.9% in 2021 (gpNtx3ZOZ-w@2:18:45).

---

## 7. Screening and watchlists (mainly h9QSoeXx7eM)
- **Watchlist categories:**
  - **Leading:** price above the 50 EMA, 50 > 150. The ideal is 9 > 21 > 50. He has loosened this from his earlier TTR post, so a strong stock above the 50 still counts (HL example) (h9QSoeXx7eM@1:13:50–1:15:51).
  - **Lagging:** the exact opposite, price below the 50 and 50 < 150.
  - **Mediocre:** in between, typically price between the 50 and 150 (CVNA example).
  - **Small cap:** under $1B market cap.
  - A "potent" list of about 81 stocks.
  - A "holdings" watchlist.
- Categorization is flexible: "you should not take 30 seconds to think" about which list a stock goes in (h9QSoeXx7eM@1:17:51).
- **Adding stocks:** about 99% come from the daily screener, which shows the best performers or gainers from the previous day. Small caps need more than $50M dollar volume and he removes them below $50M. He adds stocks that are already extended, then waits weeks for a pullback entry (h9QSoeXx7eM@1:19:56–1:28:18).
- **Universe filters:**
  - Fast movers and orderly stocks. "If a stock is very difficult to trade even in hindsight, I'm not going to add it" (h9QSoeXx7eM@1:25:16).
  - Avoids illiquid names (GSAT[?], APAT[?]) and choppy names that don't follow through on gaps (MDB[?] "not friendly to traders", uN-4AR4OKYU@1:14:43).
  - Avoids biotech (gpNtx3ZOZ-w@1:41:36).
- **Screener updates (Oct 2026):** may raise the dollar-volume filter to $100M, filter biotechs out of the holdings watchlist, and exclude buyouts and mergers (iMBI3ZcQ6sU@1:16:54–1:17:58). Screens were shared on Twitter and in Kristjan Kullamägi's (Qullamaggie's) Discord (uN-4AR4OKYU@1:24:38).
- **Routine:**
  - Scans every watchlist chart one by one (small cap, lagging, mediocre, leading) to sense what is happening across sectors.
  - Refuses to delegate screening to AI: "in this particular aspect… AI's not going to help me, or maybe worsen my trading" (iMBI3ZcQ6sU@1:20:25–1:24:38).
  - He sees screeners as narrowing the universe; the trade decision stays discretionary.
- **Trade journal:** entry, price, shares, exit, % and $ P&L. "pretty simple" (y5Cx9UfXgqs@0:21:34).

---

## 8. Psychology, mistakes, drawdowns, stats
- **December 2025 drawdown of 26%** while shorting into a rising market. Win rate was about 20–23% ("three out of my four trades are losing trades"). He stopped trading for 2–3 days to reset, then restarted small (h9QSoeXx7eM@0:11:32, @1:34:34–1:35:43; f2cY0ph_0FE@1:22:00).
  - Max losing trades per day was about 6–7, on both long and short sides.
- **General win rate:** "only a 20 something% win rate" (qAbZe_GD42w@1:21:24). His style is "low win rate and high risk reward" (iMBI3ZcQ6sU@1:31:56).
- **Lowered risk to 0.3%** to cope with losing streaks, because his "entry style is aggressive" with many lower-timeframe entries (wiyv0ISHiHk@0:16:42–0:17:42). Five losses in a row is only a 1.5% drawdown (gpNtx3ZOZ-w@2:46:43).
- **Boom-and-bust root causes:**
  - Overtrading and revenge trading.
  - Sizing up in drawdowns, which usually come right after equity peaks when the market turns choppy.
  - "a 15% drawdown turns into a 30% drawdown" (qAbZe_GD42w@1:13:06–1:19:16).
  - In his experience, about 10 of 15 losing-streak trades are bad or fair trades. Most winning trades cluster in a few days. "Reduce the number of trades when the market is not great" (qAbZe_GD42w@1:23:18, @1:37:50).
- **Currently about 20% off highs** (Sep 2026, y5Cx9UfXgqs@0:56:26). Missing the first 15–30 minutes for a concert cost a 4–5% drawdown (Aug 2026, qAbZe_GD42w@1:53:12).
- **Account size:** "trading a seven figure account now" (qAbZe_GD42w@1:08:48).
- **Patience lessons (Sep 2026):** "learned to really wait for the great entry… not the bad ones or even the fair ones" (y5Cx9UfXgqs@0:12:15). He was early on memory shorts again (y5Cx9UfXgqs@0:10:10; rrTaA0m7WxA@0:17:36).
- **Emotions:** acknowledge them, but don't let them drive decisions. Euphoria leads to chasing and not selling into strength. Losing streaks lead to widening stops and upping risk (gpNtx3ZOZ-w@0:45:42–0:48:46).
  - Selling 15–20 minutes after entry from fear means you lack homework or conviction, or are risking too much (iMBI3ZcQ6sU@0:53:20).
  - Regretting an entry immediately usually means you chased. Wait for the pullback (iMBI3ZcQ6sU@0:37:28).
- **Screen time:** "keep looking at the screen… makes you overtrade" (rrTaA0m7WxA@0:32:31). "The more screens I use, the more money I will lose" (iMBI3ZcQ6sU@0:50:05). Streaming hurts his trading when he's not on his A game (z_IxO8qskgs@0:37:33).
- **Money is "feedback"**, not the goal. "focus on making the best trades, not the money" (qAbZe_GD42w@1:02:24–1:07:41).
- Advises non-traders to just buy and hold QQQ or VOO for 10 years (gpNtx3ZOZ-w@0:51:22). Says "I have no fixed rules for most entries, I'm discretionary"; risk management is the only fixed part (uN-4AR4OKYU@1:31:22–1:34:27).
- Started trading in 2020. 2021 was mostly losing trades. Breakouts worked better in 2020, 2023 and 2024 (gpNtx3ZOZ-w@0:18:02, @0:53:25).

---

## 9. Concrete trade examples

Dates: "yesterday" or "last X" are resolved relative to the stream date. Prices are only as stated in the captions.

| Ticker | Date | L/S | Setup | Entry trigger / price | Stop | Exit / result | Source |
|---|---|---|---|---|---|---|---|
| RIVN | ~25 Nov 2025 (Tue, "same day as last stream") | L | Weekly pullback + sharp reclaim; daily range; hourly EMAs converging near AVWAP from swing high | Break of 5-min pullback, hourly range breakout | — | "working nicely" as of 2 Dec; separate RIVN attempt stopped before close 9 Jan 2026 | uN-4AR4OKYU@0:03:58; t8DxEdoPhXE@0:02:39 |
| TSLA (2x ETF, likely TSLL) | 1 Dec 2025 | L | Pullback; weekly VCP / cup-with-handle; ideal entry missed on 26 Nov (pullback to hourly 21 / daily 50) | 1-min candle breakout above all EMAs, near 5-min ORH, "around 18:45" (price $18.45? or time?) | LoD, ~2% | Almost stopped; open on 2 Dec | uN-4AR4OKYU@0:07:15–0:10:21 |
| LMND | 1 Dec 2025 | L | Pullback to AVWAP + 9 EMA (optimal Tue 25 Nov missed); 15-min held 150 EMA | 5-min breakout on second dip | LoD | Stopped out 2 Dec 2025 | uN-4AR4OKYU@0:13:34–0:15:36, @1:24:38 |
| CSIQ | 1 Dec 2025 | L | Pullback to AVWAP | 5-min breakout | LoD | Stopped out same day | uN-4AR4OKYU@0:15:36 |
| ONDS | 1 Dec 2025 | L | Bounce; hourly declining but converging EMAs | 5-min candle breakout | — | Stopped out | uN-4AR4OKYU@0:16:37, @0:43:48 |
| Unknown (~$760 stock; APP?) | 2 Dec 2025 | L | Undercut AVWAP, pullback to 9 EMA ~760 | "just bought some" | ~2% (vs 3%) | "5% trade" (position %?) | uN-4AR4OKYU@1:10:01 |
| HOOD | Mon 5 Jan 2026 | L | Inside-week breakout; gapped above prior week high | ORB right after the open | Entry-day low (stop line at entry day) | Open as of 9 Jan | t8DxEdoPhXE@0:55:10 |
| QBTS | early Jan 2026 | L | Pullback | — | — | Mentioned as entered; better entry day missed | t8DxEdoPhXE@0:56:10 |
| SNDK | Fri 2 Jan 2026 (A+), also 19 Dec 2025 | L (missed / "threw away") | Tight flag / cup-with-handle clean breakout | — | — | "free money… but I threw them away" | t8DxEdoPhXE@1:08:31 |
| AEVA | 9 Jan 2026 (watch) | L | Double inside day after huge-volume gap; above 9 EMA, under AVWAP | — | — | "can go straight up to 30" (stream title "AEVA $30") | t8DxEdoPhXE@0:05:35, @0:49:23 |
| SNDK | Thu 5 Feb 2026 | S | Short of parabolic leader | — | — | Taken out ~breakeven, small gain | h9QSoeXx7eM@1:33:28 |
| ONDS | covered Fri 6 Feb 2026 | S | — | — | — | Covered on reversal day | h9QSoeXx7eM@1:35:43 |
| SMR | covered Fri 6 Feb 2026 | S | — | — | — | Covered ~16.70–16.80; kept falling afterwards | h9QSoeXx7eM@1:36:46 |
| SNDK | Tue 10 Feb 2026 | S | Rally into AVWAP from swing high | — | HoD | Feared stop at 11 Feb open; still holding 11 Feb | h9QSoeXx7eM@0:03:54, @0:40:16 |
| Gold (GLD / futures?) | 11 Feb 2026 premarket | S | Metal short after parabolic top; first pullback to declining 9 | Premarket | — | Held into 13 Feb, target weekly 50 EMA; partial covers 13 Feb | h9QSoeXx7eM@0:03:54; gpNtx3ZOZ-w@0:09:01, @1:14:57 |
| Silver | 11 Feb 2026 | S | Same | "shorting a little bit" | — | Held; rejecting 13 Feb | h9QSoeXx7eM@0:10:22 |
| MU | 11 Feb 2026 | S | Pullback short, early-stage decline; retest of 9 EMA | 5-min breakdown | — | — | h9QSoeXx7eM@0:23:43, @1:01:21 |
| SMR | Thu 12 Feb 2026 | S | Gap up into 9 EMA + AVWAP | Shorted green 1-min candle reclaiming 9 EMA (missed 1-min breakdown) | Tight | "very strong follow-through" | gpNtx3ZOZ-w@0:06:51–0:09:01 |
| SNDK | 13 Feb 2026 | S | Bounce to 1-min 9 EMA / ~620 area; lower high vs WDC/STX | 4th–5th attempt that week | HoD, ~2 cents from stop at one point | Stopped out ("Think stops me out") | gpNtx3ZOZ-w@1:07:20–2:36:48 |
| STX | 13 Feb 2026 | S (planned) | Reversal after higher high | — | — | Couldn't enter: out of buying power | gpNtx3ZOZ-w@2:14:24 |
| SNDK | Tue 17 Feb 2026 | S | Re-entry | 15-min breakdown | — | Open 18 Feb (gap down) | wiyv0ISHiHk@0:13:10 |
| NPS[?] (NBIS?) | 17 Feb 2026 | ? | — | — | — | Stopped out, tiny gain | wiyv0ISHiHk@0:11:58 |
| STX ("sticks" [?]) | 18 Feb 2026 | S | Memory weak intraday | — | — | Stopped out ~6 min later | wiyv0ISHiHk@0:32:20, @0:38:14 |
| MSTR | 2 Mar 2026 | S | — | — | Previous bar high | Stopped at the open push | f2cY0ph_0FE@0:14:05–0:16:07 |
| SNDK | 2 Mar 2026 | S (add) | Opened below prior-day low, under AVWAP from ATH, under 9 EMA; resistance 625/635 | Added on AVWAP retest | — | Open | f2cY0ph_0FE@0:05:32, @0:33:57 |
| STX, WDC | 2 Mar 2026 | S | Memory shorts | — | — | Holding all three (SNDK/WDC/STX) | f2cY0ph_0FE@0:33:57, @1:00:01 |
| NVDA | 2 Mar 2026 | S | Bearish engulfing weekly, below weekly 9/21; bounce into declining weekly EMAs (plan ~182 on a gap up) | Shorted intraday | — | Stopped out same day | f2cY0ph_0FE@0:41:07, @1:15:59, @1:24:06 |
| DUST (inverse gold miners) | Wed 9 Sep 2026 | L inverse (= short gold) | Failed breakout; gap up into unfilled gap and last Thursday high | AVWAP-from-open breakdown, ~3rd 5-min candle | HoD | Never violated HoD; weak all day | y5Cx9UfXgqs@0:38:32–0:40:34 |
| AXTI ("XTI") | 9 Sep 2026 | S | Rally into AVWAP from ATH; small cap; IWM weak | 1-min failed AVWAP reclaim, shorted on close | — | Weak rest of day; stopped day before earnings in Oct | y5Cx9UfXgqs@0:41:47–0:44:53; iMBI3ZcQ6sU@0:10:40 |
| ARM | 9 Sep 2026 | S | Rally into AVWAP (from undercut-rally pin bar) + unfilled gap + 2 swing highs + declining daily 50 + weekly 9/21 | 2nd try (1st: 5-min breakdown) | 1st try: 5-min candle high (stopped) | Worked | y5Cx9UfXgqs@0:44:53–0:50:16 |
| Semi ETF (SOXX/SOXS?) | 9 Sep 2026 | S | Fakeout at AVWAP from swing high | — | Held as long as AVWAP not reclaimed | Sideways 1–2h, then held | y5Cx9UfXgqs@0:50:16–0:51:16 |
| IONQ ("island queue") | 9 Sep 2026 | S | Weekly EMA rejection; weakest close of quantum group, most liquid | Re-short (first short stopped) | — | Holding | y5Cx9UfXgqs@0:53:18–0:56:26 |
| Gold | 9 Sep 2026 | S | Failed breakout into 4h 50 EMA, daily 9/21 | 11:00 flush | — | Worked | y5Cx9UfXgqs@0:59:18 |
| Silver | 8–9 Sep 2026 | S | Same | 10:00 | — | Stopped out barely; fell 4% next day | y5Cx9UfXgqs@0:11:12, @1:00:19 |
| QQQ | 9 Sep 2026 | S | Bounce into AVWAP + hourly 50 after flush below hourly 50 | Bounce entry (missed first reversal) | — | Open | y5Cx9UfXgqs@1:03:04–1:05:07 |
| Various shorts | covered Fri 11 Sep 2026 | S | — | — | — | Covered Friday; missed the 14 Sep gap down | rrTaA0m7WxA@0:04:33 |
| AAP[?] (AAOI?) | ~14 Sep 2026 | S | — | — | Tight stop not at HoD | Taken out, then it fell | rrTaA0m7WxA@0:21:03 |
| QQQ / semi shorts | 16 Sep 2026 | S | Bounce into declining daily 9 before FOMC | Added in morning | — | Semi short almost stopped; held | qAbZe_GD42w@0:04:22, @0:08:08 |
| ARM | 16 Sep 2026 | S (missed) | Daily gap fill + 21 EMA; lower highs | Missed 1-min breakdown (viewer shorted 249.5) | Aims <1% | — | qAbZe_GD42w@0:57:14–0:59:19 |
| SMTC | 4 Sep 2026 (hindsight) | L (example) | Breakout from 3–4 days holding at 50 EMA/AVWAP; dollar volume grew from 200M to 1B+/day | 1-min reversal after first 5-min dip, or 9:45 candle AVWAP pullback | — | Hindsight best entry | qAbZe_GD42w@0:31:11–0:46:22 |
| SNDK | 18 Sep 2026 → ~early Oct | L | — | — | — | Closed on break of 9 EMA / prior candle low, without waiting for close | z_IxO8qskgs@1:05:07, @1:14:01 |
| SNDK | Mon 5 Oct 2026 (add Wed 7 Oct) | S | Weekly close below 9 (wk ending 2 Oct); relative weakness vs semis/memory after ~5,000% run; bounce into declining daily 9 + 60-min EMAs | Bounce short; added on Wed rally | High-risk sizing | Worked ("thankfully it worked") | z_IxO8qskgs@1:05:07–1:09:10 |
| Semi ETF (likely SOXX short or SOXS) | Thu 8 Oct 2026 | S | Gap down below prior candle low and daily 9; bounce into swing low / hourly 50 / 30-min 9 | 5-min candle breakdown after the push | — | Big position; open 12 Oct | z_IxO8qskgs@1:19:34–1:21:37 |
| Unknown (likely semi ETF) | 12 Oct 2026 | S | Rally into resistance | Entry ~182 (limit at ~180 missed by cents) | <1.5% | Open | z_IxO8qskgs@1:03:39, @1:17:11 |
| QBTS | Fri 2 Oct 2026 | S | Quantum short; IWM bounce into declining 21 on 6 Oct | Short Fri; panic covered Tue 6 Oct near HoD; re-shorted 15–30 min later | — | Overall tiny loss, then follow-through | z_IxO8qskgs@1:25:32 |
| RKLB[?] ("rabbit") | Wed 7 Oct 2026 | S | Rally into declining 9/21 | — | — | Stopped out twice; RKLB short on Thu missed | z_IxO8qskgs@0:30:00, @0:39:44 |
| AAOI ("AUI") | Fri 9 Oct 2026 | S | Fake push near open; close below all EMAs; 9 < 50 < 150 crossing; 2nd lower high; bounce into hourly 21/50 | Near open | — | "really great short" | z_IxO8qskgs@1:37:57 |
| Calendar[?] (CAL?) | sold ~30 Sep 2026 | L | — | — | — | Sold too early "for no reason" to go all-in short | z_IxO8qskgs@0:27:55 |
| SpaceX (post-IPO ticker unclear) | late Aug–28 Oct 2026 | S | Repeated bounce shorts | Reentered on opening-range pullback into AVWAP (28 Oct) | HoD | About 10 losing attempts since late Aug | z_IxO8qskgs@0:38:44; iMBI3ZcQ6sU@1:04:27 |
| SK Hynix (ADR) | to 27 Oct 2026 | S | Weak Korean chart (−17% from ATH), weak bounce rejected at weekly 9/21 | — | — | Closed before 28 Oct earnings | z_IxO8qskgs@1:33:22; iMBI3ZcQ6sU@0:07:12 |
| UVXY | to 27 Oct 2026 | L | Volatility hedge | — | — | Sold 27 Oct; then UVXY rose ("not regretting") | iMBI3ZcQ6sU@0:07:12, @0:19:21 |
| Semi ETF / "mass 0X6"[?] | 28 Oct 2026 | S | Downtrend, unfilled gaps, multi-day bounce into 20 EMAs, weekly EMA resistance, market gapping up | — | HoD ~1% | New trades total risk <0.3% | iMBI3ZcQ6sU@0:26:20–0:29:25, @1:26:28 |
| CCJ (illustration) | Feb 2026 | L | 9 EMA pullback | ~93.55 | Moved to BE once daily 9 EMA crosses above entry | — | h9QSoeXx7eM@0:55:58 |

---

## 10. Notable quotes (<20 words)
- "I'm risking only around 0.3% of my account for each trade." (wiyv0ISHiHk@0:15:24)
- "Risk management never change." (uN-4AR4OKYU@1:34:27)
- "my win rate is just 20, 22, 23%." (h9QSoeXx7eM@1:35:43)
- "I take profit more aggressively for shorts." (h9QSoeXx7eM@1:35:43)
- "Try to avoid trading in the first 15 minutes." (h9QSoeXx7eM@0:42:36)
- "The first 15 minutes is better to just sit out and observe." (wiyv0ISHiHk@0:26:40)
- "You have to short it at the resistance… not shorting it in the middle of nowhere." (h9QSoeXx7eM@1:31:24)
- "shorting where the EMAs are coming close together is the best risk reward." (f2cY0ph_0FE@1:33:14)
- "I'm not going to take the shorts before it closes below the 9 EMA." (t8DxEdoPhXE@1:00:16)
- "now I'm trading more pullbacks… no reason for me to use trend lines." (gpNtx3ZOZ-w@0:53:25)
- "I'm looking at the technicals only." (gpNtx3ZOZ-w@2:09:26)
- "I don't look at the volume." (iMBI3ZcQ6sU@1:00:33)
- "Being too early is just going to slowly drain your mental and financial capital." (z_IxO8qskgs@0:46:13)
- "I can't handle going longs and shorts at the same time." (z_IxO8qskgs@0:27:55)
- "The more screens I use, the more money I will lose." (iMBI3ZcQ6sU@0:50:05)
- "Money is just a feedback given by the market." (qAbZe_GD42w@1:02:24)
- "a 15% drawdown turns into a 30% drawdown." (qAbZe_GD42w@1:19:16)
- "Just let my stop decide." (gpNtx3ZOZ-w@2:50:03)

---

## Contradictions and nuances vs common descriptions of his method
- **Short-heavy, not a pure long momentum trader.** Almost every stream from Feb–Oct 2026 is short-focused, with margin (about 300% short, f2cY0ph_0FE@1:30:55). He also shorts current leaders that are breaking down (MU, SNDK), not only laggards.
- **Risk is 0.3%, not the 0.5%+ often quoted.** He cut risk in 2026 and uses 0.1–0.25% on very tight stops. He did make one admitted high-risk exception (SNDK short, Oct 2026).
- **Fewer first-15-minute ORH breakouts.** This departs from the classic Qullamaggie ORH entry. He waits out the first 15–30 minutes, although he still took ORBs (HOOD Jan 2026, TSLA ETF Dec 2025).
- **Pullbacks over breakouts.** He says breakouts and trend lines worked better in 2020/2023/2024 and that he now trades mostly pullbacks.
- **EMA 9/21/50/150, not SMA 10/20/50.** AVWAP is central to nearly every entry.
- **No volume, Level 2 or fundamentals** in his decisions, despite discussing VCPs and EPs.
- **Discretionary with few fixed rules.** Answers are often "it depends". The only fixed rules he states are the hard stop, the risk percentage, and the 3% daily mental stop.
- **Breakeven handling is asymmetric.** On longs he moves to breakeven once the daily 9 EMA passes his entry. Early in a downtrend he deliberately does not raise stops on shorts.
