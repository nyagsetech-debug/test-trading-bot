# Trading Bot

The bot reads charts from MetaTrader 5 and trades a **demo account**, or a **real account** if you give it permission. Trading can lose money, and a good demo or backtest result does not promise the same with real money.

## Start it (Windows PC)

This repository holds the code, not the ready-made Windows app. The steps below are for the app zip.

1. Right-click `Trading Bot.zip`, choose **Extract All** and pick `CloudWork` on your flash drive. Don't start it from inside the zip.
2. Install MetaTrader 5 from your broker if you don't have it yet.
3. Double-click **Trading Bot.exe**.
   If Windows says it protected your PC, that is because the app is new and unsigned. Choose More info, then Run anyway.
4. Log in with your account number, password and server. The app opens MetaTrader 5 for you.
5. In MetaTrader 5, click **Algo Trading** at the top so it turns green.
6. Pick your charts, then press **Start bot**.

Your password goes straight to MetaTrader 5 on your computer. The app never saves it. It remembers the account number and server.
MetaTrader 5 itself may stay logged in, so the app can connect without asking next time.
Use **Change account** at the top to switch. That stops the bot.

Keep the window open or minimised while the bot runs. Closing it stops the bot.
Trades already open keep their stop loss and target in MetaTrader 5, but the break-even and trailing stops only work while the app is open.

The bot's files, settings and trade log all stay in this folder. MetaTrader 5 itself keeps its own files where you installed it.

## Moving from an older version

1. Close the old app and stop using it. Two copies on one account would both trade.
2. Extract this version into its own new folder in `CloudWork`.
3. To keep your settings, copy `settings.json` from the old folder into the new one, next to `Trading Bot.exe`.

Older bot trades from the past year are read back from MetaTrader 5 by themselves.
For later versions, copy the `history` folder too.

## The rules it follows (from your notes)

1. **Sweep.** A recent high or low gets taken and price closes back inside (turtle soup).
2. **Higher timeframe level.** The sweep must reach halfway into a bigger timeframe gap, or an old high or low there.
   If price turned before halfway, that is engineered liquidity and there is no trade.
3. **Entry**, best first: order block, overlapping gaps (BPR), flipped gap (iFVG), fair value gap, rejection block.
   Gaps need price to turn first (CSD). Order blocks enter at the edge, the rest halfway in.
4. **Compare.** The paired market and the bigger timeframe must not point the other way.
   A bigger timeframe gap that was closed through sets that direction first.
   **Holding:** a setup is held until price reaches the entry. One quick poke at the opposite high or low does not cancel it.
   It is cancelled when price closes back the other way and confirms a turn (CSD), when the paired market confirms one,
   when the bigger timeframe turns, when price reaches the target without you, or when trading hours end.
   A better box or a new sweep replaces it.
5. **Stop** just past the swept high or low. The Bot perks below can move it in your favour, never against you.
6. **Target** is the next liquidity, 2 to 8 times the risk: old highs and lows, Asia, London, previous day, week, month and year.
   After equal highs or lows are swept, it aims for the other side of the range. If nothing is near, 4 times the risk.

Shown on screen but not required: Power of 3, stacked highs or lows (LRL).
Not built: SDV, OTE, Tuesday and daily candle profiles.

## Bot perks

Each one can be switched on or off at any time, before or during a trade.

- **Break-even stop** (starts on): at the profit you type in, the stop moves to your entry price.
- **Trailing stop** (starts off): from the profit you type in, the stop follows price at the distance you set. It never moves back.
- **Learn from wins** (starts off): after 20 trades of one kind, or on one chart, losing ones trade at half size. It never risks more than your setting.
- **Trade on news** (starts on): switch it off to stay out around big news. News times come from Forex Factory's weekly file, because MetaTrader 5 does not share its calendar with other apps. If they can't be loaded while this is off, the bot opens no new trades and says so.

On the same page you can switch the two stops for one trade or one waiting setup, or move a stop to entry straight away.
A stop can fill at a worse price than it says when the market jumps.

## Charts

Under **Charts**, press **Add any pair** and type any symbol your broker lets the account trade, up to 20 extra.
Every chart uses the same rules. If it has a market it usually moves with, the two are compared. If not, that check is skipped.

Each pair is one line: its name, the price now, what the bot is doing with it, and its On/Off switch. Tap a name to watch it on the dashboard.
The dashboard chart always ends at the newest candle. Zoom out to see further back.

## Trade study (version 9 only)

**Trade study** looks at the bot's closed trades and your backtests, and shows which setups win or lose by setup type, market, time of day, spread, and buy or sell. Run a 3 month backtest first, so it has enough trades to learn from.

It judges a group only after 30 trades, and calls it losing only if the newest trades agree with the older ones. You choose what the bot does with that:

- **Only show me** changes nothing. This is how it starts.
- **Trade weak ones smaller** risks half on setups in a losing group.
- **Skip weak ones** does not take them.

It never raises your risk or your daily loss limit. Backtests always run without it. What it learned is kept in `study.json`. Past results do not promise future ones.

## Collisions

The **Collisions** tab next to the bot log lists today's clashes: a new setup while already in a trade, the maximum number of trades reached, a trade against its paired market, the broker refusing an order, or your own trade on the same symbol. They are also written in `trades.log`.

## Trading hours (each city's own clock, Monday to Friday)

London open 08:00 to 10:00, London close 15:00 to 17:00, New York open 09:30 to 11:30, New York close 15:00 to 16:00.
For the New York open, it finds and holds setups from 09:20 but never enters before 09:30. If price reaches a setup before 09:30, that setup is dropped.

**Any time** is for testing. Switch it on under Trading hours and the bot trades whenever the market is open. Switch it off to go back to the hours above.

## Safety

Starts stopped every time. Risk per trade, daily loss limit and max open trades are set on the dashboard.
It skips a trade when the spread is too wide, the price has moved away or the account changes.

The panel under the price says whether it is trading right now, and if not, why.

## If it isn't trading

Read the panel under the price: it shows what is stopping it and the last missed trade.
Press **Send a test trade** to check that orders get through. It opens the smallest demo trade and closes it straight away, which costs the spread.
Every start, trade and missed trade is written in `trades.log`.

If your risk per trade is more than the whole daily loss limit, each trade risks half of that limit instead.

## Files

- `Trading Bot.exe` the app. It needs the `_internal` folder next to it.
- `settings.json`, `trades.log` your settings and every order, made when you use it
- `history/` one file per account with its closed bot trades. Log in to an account and its history comes back.
- `study.json` the backtest trades that Trade study learned from
- `news.json` this week's news times
- `source/` the code, only needed for changes
- `practice/` the older version, if you had it. You can delete it once the app works.

In this repository:

- `practice/` the bot's code: `app.py` starts it, `bot.py` trades, `strategy.py` holds the rules, `backtest.py` replays a day, `study.py` finds which setups win or lose
- `dashboard-source/` the dashboard design with made-up prices
- `dev/` builds the design (`edit.py`), turns it into the bot's dashboard (`live.py`), and holds the tests. `MetaTrader5.py` there is a stand-in for testing, with made-up prices

If the app can't start, the reason is saved in `problem.txt`.

## Real money

1. Log in to your real account, then press **Real money**.
2. Read the page, choose whether the bot asks you **before every trade** or **only when it starts**, tick the box and press **Allow and start bot**.

On a real account the bot opens nothing without this. Permission is never saved: it ends when you stop the bot, close the app, change account or lose the connection to MetaTrader 5, and then it asks again. If you chose to be asked before every trade, press **Allow** or **Skip** on each setup. If price gets there before you answer, the setup is dropped.

Trades that are already open keep their stop loss and target at your broker, even with the app closed. While the app is open, your break-even and trailing perks still look after them after you press Stop.

The daily loss limit is checked before each new trade. Price jumps, slow fills, or trades kept past midnight can still make a day lose more than the limit. Test trades only work on a demo account.

## Backtest

Open the **Backtest** tab and pick the days: **Today**, **Day before**, **1 week** up to **3 months**, or tap a first and a last day on the calendar. Then press **Start backtest**. The bot reads the real 1 minute candles from MetaTrader 5 and plays them through the same rules, using your charts, trading hours and loss limits. It never sends an order.

With more than one day you see the total, each week, each day and each chart. Tap a week to open or close it and a day to watch it, and press **Back to all days** to return. The balance carries over from day to day and every day has its own daily loss limit. MetaTrader 5 may need a moment to download older candles, and some brokers keep less than 3 months: the page then says from which day it could test. For 3 months, keep **Tools > Options > Charts > Max bars in chart** in MetaTrader 5 at 100000 or more. News times are only known for the current week.

Watch a day play like a live chart, with every buy and sell, or press **Skip to result**. Pause it, change the speed or drag the slider at any time.

The spread is included. Commission and slow order fills are not. If one minute hits both the stop and the target, the stop counts.
