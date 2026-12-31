"""Backtest: replays past days through the same rules as the live bot. It never sends an order."""
import bisect, json, math, time
from collections import Counter
from datetime import datetime, timedelta

from strategy import Market, key_levels, kind_of

DAY = 86400


class Backtest:
    """data[key] = dict(sym, dec, value, point, step, min, max, level, spread, tf, m1, m15, d1, w1, mn).
    value is what 1.0 lot makes when price moves by 1. Candles are dicts with t in the broker's clock."""

    def __init__(self, data, infos, cfg, offset, zone, open_hours, seconds, size, balance, losing=lambda k, g: [], news=None, carried=()):
        self.data, self.infos, self.cfg, self.offset, self.zone = data, infos, cfg, offset, zone
        self.losing, self.calendar, self.news = losing, news, None  # what the bot has learned, and this week's news if it is loaded
        self.carried, self.left, self.whole = carried, [], False  # trades still open from the day before, and charts without enough candles
        self.events, self.setups, self.holding = [], [], {}  # for watching the day again
        self.open_hours, self.sec, self.size, self.start = open_hours, seconds, size, balance
        self.balance, self.tf, self.now = balance, cfg["tf"], 0
        self.markets, self.open, self.trades = {}, [], []
        self.seen, self.why = Counter(), Counter()
        self.done, self.counting = 0, False

    def report(self, done):
        pass  # a week adds its days up here

    # what the rules need from the bot
    def now_text(self, m):
        return ""

    def clash(self, m, text):
        pass

    def event(self, m, text, color):
        if self.counting and self.cfg["on"].get(m.key) and self.begin <= self.now < self.end:
            self.events.append(dict(t=self.minute(self.now), mk=m.key, text=text, color=color or "#fff", sweep="swept, now" in text))

    def track(self, k):
        """Remember when each setup was held, and until when."""
        u, h = self.markets[k].setup, self.holding.get(k)
        if h and h[0] is not u:
            h[1]["t1"] = self.minute(self.now)
            self.holding[k] = h = None
        if u and not h and self.cfg["on"].get(k):
            row = dict(mk=k, dir=u["dir"], entry=u["entry"], stop=u["stop"], target=u["target"], t0=self.minute(self.now), t1=10 ** 6)
            self.holding[k] = (u, row)
            self.setups.append(row)

    def date(self, t):
        return datetime.fromtimestamp(t - self.offset, self.zone).date()

    def midnight(self, d):
        """London midnight in the broker's clock."""
        return int(datetime(d.year, d.month, d.day, tzinfo=self.zone).timestamp()) + self.offset

    def good_days(self, today):
        days = Counter(self.date(b["t"]) for d in self.data.values() for b in d["m1"][::15])
        return sorted(d for d, n in days.items() if d.weekday() < 5 and n > 4 and d <= today)

    def minute(self, t):
        """Minutes since London midnight on the day being tested."""
        return int((t - self.begin) // 60)

    def on(self, k, early=True):
        return self.begin <= self.now < self.end and bool(self.cfg["on"].get(k)) and bool(self.open_hours(self.cfg["hours"], self.now - self.offset, early))

    def note(self, kind, m, why=""):
        if self.counting and self.cfg["on"].get(m.key):
            self.seen[kind] += 1
            if why:
                self.why[why] += 1

    def run_day(self, day, today):
        sunday = today - timedelta(days=(today.weekday() + 1) % 7)
        self.news = self.calendar if day >= sunday else None  # the news file only holds this week
        self.begin, self.end = self.midnight(day), self.midnight(day + timedelta(days=1))
        minutes = self.prepare()
        self.replay(minutes)
        return self.result(day, today)

    def prepare(self):
        """Give every market the candles from before the day, exactly as the live bot does when it starts."""
        first, history, minutes = (self.begin // self.sec) * self.sec, {}, {}
        for info in self.infos:
            d = self.data.get(info["key"])
            before = d["tf"][max(0, (n := bisect.bisect_left(d["tf"], first, key=lambda b: b["t"])) - 420):n] if d else []
            if len(before) < 60 or self.whole and d["m1"][0]["t"] > self.begin:
                if self.cfg["on"].get(info["key"]):
                    self.left.append(info["name"])
                continue
            m = self.markets[info["key"]] = Loud(info, self)
            m.dec = d["dec"]
            history[m.key] = [self.candle(b["t"], b) for b in before]
            m.A = self.size(history[m.key] + [None])
            for b in d["m1"][bisect.bisect_left(d["m1"], first, key=lambda b: b["t"]):]:
                minutes.setdefault(b["t"], {})[m.key] = b
        if not any(self.cfg["on"].get(k) for k in self.markets):
            raise ValueError("MetaTrader 5 is still loading older candles for your charts. Wait a minute and try again.")
        self.keys(first)
        at = {k: {b["i"]: b for b in bars} for k, bars in history.items()}
        for t in sorted({i for a in at.values() for i in a}):
            here = [k for k in at if t in at[k]]
            for k in here:
                self.markets[k].bar(at[k][t])
            for k in here:
                self.markets[k].close(False, True)
        for m in self.markets.values():
            m.reached = None
        return minutes

    def candle(self, t, b):
        return dict(i=t // self.sec, o=b["o"], h=b["h"], l=b["l"], c=b["c"])

    def keys(self, now):
        """Time based levels as they were known at that moment, never later prices."""
        for k, m in self.markets.items():
            d = self.data[k]
            upto = {n: d[n][:bisect.bisect_left(d[n], now, key=lambda b: b["t"])] for n in ("m15", "d1", "w1", "mn")}
            m.keys = key_levels(upto["m15"][-300:], upto["d1"], upto["w1"], upto["mn"], now, self.offset)

    def replay(self, minutes):
        self.counting, forming, times = True, {}, sorted(minutes)
        total = max(1, sum(t < self.end for t in times))
        for n, t in enumerate(times):
            i = t // self.sec
            if n and times[n - 1] // self.sec != i:
                self.finish(forming, times[n - 1] // self.sec)
                forming = {}
            if t >= self.end and not self.open:
                break
            if n and t // 900 != times[n - 1] // 900:
                self.keys(t // 900 * 900)
            self.now, self.done = t, min(99, n * 100 // total)
            if n % 60 == 0:
                self.report(self.done)
            for k, b in minutes[t].items():
                f = forming.get(k)
                f = forming[k] = dict(f, h=max(f["h"], b["h"]), l=min(f["l"], b["l"]), c=b["c"]) if f else self.candle(t, b)
                m = self.markets[k]
                if m.setup and not self.on(k):
                    m.setup["g"]["used"], m.setup = True, None
                m.bar(f)
            for k, b in minutes[t].items():
                self.manage(k, b)
                u, self.markets[k].reached = self.markets[k].reached, None
                if u and self.on(k):
                    self.enter(k, u, b)
                self.track(k)
            if n % 20 == 0:
                time.sleep(0.001)  # the live bot always goes first
        self.last = {k: next(minutes[t][k] for t in reversed(times) if k in minutes[t] and t <= self.now) for k in {x["mk"] for x in self.open}}

    def finish(self, forming, i):
        for k in forming:
            m = self.markets[k]
            m.A = self.size(m.c)
        for k in forming:
            m = self.markets[k]
            m.close(next((x for x in self.open if x["mk"] == k), None), self.on(k))
            self.track(k)

    # ---- trades ----
    def spread(self, k, b):
        d = self.data[k]
        return b["s"] * d["point"] if b["s"] > 0 else d["spread"]

    def enter(self, k, u, b):
        m, d, dirn, spread = self.markets[k], self.data[k], u["dir"], self.spread(k, b)
        stop, target = round(u["stop"], d["dec"]), round(u["target"], d["dec"])
        # bid price when the setup is reached: the setup itself, or the open if the minute starts beyond it
        bid = min(u["entry"], b["o"]) if dirn > 0 else max(u["entry"], b["o"])
        price = bid + spread if dirn > 0 else bid
        dist, planned = (price - stop) * dirn, abs(u["entry"] - stop)
        no = m.against(dirn, held=True) if self.on(k, early=False) else "price got there before the open"
        if not no and (dist <= 0 or (bid - stop) * dirn <= 0):
            no = "price went straight past the stop"
        if not no and spread > 0.3 * planned:
            no = "the spread is too wide"
        if not no and min(dist, (target - price) * dirn) <= d["level"] * d["point"]:
            no = "the stop is too close for this broker"
        late = [x for x in self.carried if self.now < x["until"]]
        if not no and len(self.open) + len(late) >= self.cfg["max"]:
            no = "max open trades reached"
        if not no and any(x["mk"] == k for x in self.open + late):
            no = "already in a trade here"
        if not no and not self.cfg["news"] and self.news:
            hit = self.news.now(d["money"], self.cfg["newsPre"], self.cfg["newsPost"], self.now - self.offset)
            if hit:
                no = f"{hit[1]} news, and Trade on news is off"
        lots = loss = 0
        if not no:
            per_lot = dist * d["value"]
            cash = trade_cash(self.balance, self.cfg) * (0.5 if self.cfg["learn"] and self.losing(k, u["g"]) else 1)
            lots = round(min(math.floor(cash / per_lot / d["step"] + 1e-9) * d["step"], d["max"]), 8)
            loss = per_lot * lots
            if lots < d["min"]:
                no = "the smallest trade size would risk too much"
            elif sum(x["p"] for x in self.trades) + sum(self.worst(x) for x in self.open) + self.from_before(late) - loss < -self.cfg["limit"]:
                no = "it could break the daily loss limit"
        if no:
            m.setup = u
            return m.cancel(no)
        self.note("entered", m)
        x = dict(id=f"{k}{self.now}", kind=kind_of(u["g"]), stops=[[self.minute(self.now), stop]], mk=k, name=m.name, dir=dirn, lots=lots, t0=self.minute(self.now), entry=price, stop=stop, stopNow=stop, target=target, value=d["value"] * lots, now=price, p=0.0)
        self.open.append(x)
        # The rest of this minute: only the bad side counts, because the order inside a minute is unknown.
        if dirn > 0 and b["l"] <= stop or dirn < 0 and b["h"] + spread >= stop:
            self.finish_trade(x, stop, "stop loss hit")

    def from_before(self, late):
        """What trades from the day before cost today: their result once closed today, their first stop while open."""
        return sum((x["stop"] - x["entry"]) * x["dir"] * x["value"] if x in late else x["p"] for x in self.carried if x["until"] >= self.begin)

    @staticmethod
    def worst(x):
        return min((x["stopNow"] - x["entry"]) * x["dir"] * x["value"], (x["now"] - x["entry"]) * x["dir"] * x["value"])

    def manage(self, k, b):
        """Stops and targets, one minute at a time. If one minute hits both, the stop counts."""
        for x in [x for x in self.open if x["mk"] == k]:
            d, extra = x["dir"], 0 if x["dir"] > 0 else self.spread(k, b)  # sells close at the ask price
            o, c = b["o"] + extra, b["c"] + extra
            good, bad = (b["h"], b["l"]) if d > 0 else (b["l"] + extra, b["h"] + extra)
            why = "stop loss hit" if x["stopNow"] == x["stop"] else "stopped at entry" if x["stopNow"] == x["entry"] else "trailing stop hit"
            if (o - x["stopNow"]) * d <= 0:
                self.finish_trade(x, o, why)  # price jumped over the stop
            elif (bad - x["stopNow"]) * d <= 0:
                self.finish_trade(x, x["stopNow"], why)
            elif (good - x["target"]) * d >= 0:
                self.finish_trade(x, x["target"], "target hit")
            else:
                x["now"] = c
                stop = perk_stop(self.cfg, self.cfg["be"], self.cfg["trail"], x["entry"], x["stopNow"], good, d, x["value"])
                if stop is not None:
                    x["stopNow"] = stop
                    x["stops"].append([self.minute(self.now), stop])
                    if (c - stop) * d <= 0:
                        self.finish_trade(x, stop, "stopped at entry" if stop == x["entry"] else "trailing stop hit")

    def finish_trade(self, x, price, why):
        self.open.remove(x)
        x.update(exit=price, t1=self.minute(self.now), p=round((price - x["entry"]) * x["dir"] * x["value"], 2), why=why, open=False)
        self.balance += x["p"]
        self.trades.append(x)

    def result(self, day, today):
        for x in self.open:
            last = self.last[x["mk"]]
            price = last["c"] + (0 if x["dir"] > 0 else self.spread(x["mk"], last))
            self.trades.append(dict(x, exit=price, t1=self.minute(self.now), p=round((price - x["entry"]) * x["dir"] * x["value"], 2), why="still open", open=True))
        until = max([self.minute(self.now)] + [x["t1"] for x in self.trades])
        charts = {}
        for k in self.markets:
            if self.cfg["on"].get(k):
                d = self.data[k]
                charts[k] = dict(val=d["value"], dec=d["dec"], sym=d["sym"], c=[[self.minute(b["t"]), b["o"], b["h"], b["l"], b["c"]] for b in d["m1"] if self.begin <= b["t"] and self.minute(b["t"]) <= max(1439, until)])
        keep = ("stops", "mk", "name", "dir", "lots", "t0", "t1", "entry", "stop", "target", "exit", "p", "why", "open")
        return dict(events=self.events[-20000:], setups=self.setups, news=self.news is not None or self.cfg["news"], mins=self.sec // 60, day=day_name(day), today=day == today, until=min(1439, self.minute(self.now)), tf=self.tf, risk=self.cfg["risk"], start=self.start, candles=sum(self.begin <= b["t"] < self.end for k in charts for b in self.data[k]["m1"]),
                    trades=[{n: x[n] for n in keep} for x in sorted(self.trades, key=lambda x: x["t0"])], charts=charts,
                    seen={n: self.seen[n] for n in ("sweeps", "held", "entered")}, why=self.why.most_common(4))


def day_name(d):
    return f"{d:%A} {d.day} {d:%B}"


class Days:
    """The trading days from first to last, one after the other. Each day starts with the balance the day before left behind."""

    def __init__(self, make, start):
        self.make, self.start, self.done, self.days = make, start, 0, []

    def run(self, first, last, today):
        probe = self.make(self.start, ())
        oldest = min((probe.date(d["m1"][0]["t"]) for k, d in probe.data.items() if d["m1"] and probe.cfg["on"].get(k)), default=None)
        if oldest is None:
            raise ValueError("MetaTrader 5 has not loaded candles for your charts yet. Wait a minute and try again.")
        good, balance, carried, rows, flat = [d for d in probe.good_days(today) if first <= d <= last], self.start, [], [], []
        if not good:
            raise ValueError(f"MetaTrader 5 only has 1 minute candles back to {day_name(oldest)}. Pick a later day, or try again in a minute to see if more have loaded." if oldest > first else
                             "There are no candles for today yet. Pick an earlier day." if first == today else "There are no candles for those days. The market was probably closed. Pick other days.")
        for n, day in enumerate(good):
            job = self.job = self.make(balance, carried)
            job.whole, self.done = True, 100 * n // len(good)
            job.report = lambda done, n=n: setattr(self, "done", min(99, (100 * n + done) // len(good)))
            try:
                r = job.run_day(day, today)
            except ValueError:  # MetaTrader 5 has no candles that far back yet
                continue
            r["left"] = job.left
            shut = [x for x in r["trades"] if not x["open"]]
            rows.append(dict(day=r["day"], date=day.isoformat(), today=r["today"], until=r["until"], p=round(sum(x["p"] for x in r["trades"]), 2), n=len(r["trades"]), shut=len(shut),
                             won=sum(x["p"] > 0 for x in shut), held=r["seen"]["held"], sweeps=r["seen"]["sweeps"], news=r["news"], left=job.left))
            flat += [dict(mk=x["mk"], name=x["name"], p=x["p"], t=job.begin // 60 + x["t1"]) for x in r["trades"]]
            self.days.append(json.dumps(r).encode())
            carried = [dict(x, until=math.inf if x["open"] else job.begin + x["t1"] * 60) for x in job.trades] + list(carried)
            carried = [x for x in carried if x["until"] >= job.end]
            balance = job.balance
        if not rows:
            raise ValueError(f"MetaTrader 5 only has 1 minute candles back to {day_name(oldest)}, which is too short for those days. Pick a later day, or try again in a minute to see if more have loaded.")
        if first == last:
            return r
        on = [d for k, d in probe.data.items() if probe.cfg["on"].get(k)]
        begin, end = (probe.midnight(d) for d in (good[0], good[-1] + timedelta(days=1)))
        return dict(week=True, days=rows, trades=sorted(flat, key=lambda x: x["t"]), tf=self.job.tf, risk=self.job.cfg["risk"], candles=sum(begin <= b["t"] < end for d in on for b in d["m1"]),
                    short=rows[0]["day"] if oldest >= first and rows[0]["date"] > first.isoformat() else "")


def trade_cash(balance, cfg):
    """Money to risk on one trade. If the percentage alone is over the whole daily loss limit, use half that limit instead."""
    cash = balance * cfg["risk"] / 100
    return cfg["limit"] / 2 if cash > cfg["limit"] else cash


def perk_stop(cfg, be, trail, entry, stop, price, d, value):
    """Where the break-even and trailing perks want the stop, or None to leave it. value is money per 1.0 of price for this trade.
    The stop only ever moves in the trade's favour."""
    profit, best = (price - entry) * d * value, None
    if be and profit >= cfg["beAt"] and (entry - stop) * d > 0:
        best = entry
    if trail and profit >= cfg["trailAt"]:
        gap = cfg["trailGap"] / value
        x = price - d * gap
        if (x - stop) * d > gap * 0.05 and (best is None or (x - best) * d > 0):  # small steps, so the broker is not flooded
            best = x
    return best


class Loud(Market):
    """The same rules, plus a count of what was found and why setups were passed over."""

    def say(self, text, color="#fff"):
        super().say(text, color)
        self.e.event(self, text, color)
        if "swept, now looking" in text:
            self.e.note("sweeps", self)
        elif text.startswith("Holding a"):
            self.e.note("held", self)
        elif text.startswith("Skipped a"):
            self.e.note("skipped", self, text.split(": ", 1)[1])

    def cancel(self, why):
        self.e.note("cancelled", self, why)
        super().cancel(why)
