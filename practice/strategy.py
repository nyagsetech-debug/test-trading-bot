"""The strategy. Same rules as the dashboard design, run on closed candles."""
from datetime import datetime, timezone
from zoneinfo import ZoneInfo

LONDON = ZoneInfo("Europe/London")

MARKETS = [
    dict(key="gold", name="Gold", pal="sil", names=["XAUUSD", "GOLD"]),
    dict(key="sil", name="Silver", pal="gold", names=["XAGUSD", "SILVER"]),
    dict(key="nas", name="Nasdaq", pal="spx", names=["USTEC", "NAS100", "US100", "USTECH100", "USTECH", "NDX100"]),
    dict(key="spx", name="S&P 500", pal="nas", names=["US500", "SPX500", "SP500"]),
    dict(key="dow", name="Dow Jones", pal="nas", names=["US30", "DJ30", "WS30", "DJI30"]),
    dict(key="eur", name="Euro", pal="gbp", names=["EURUSD"]),
    dict(key="gbp", name="Pound", pal="eur", names=["GBPUSD"]),
]
BIG = {"1m": (15, "15m"), "5m": (12, "1h"), "15m": (16, "4h"), "1h": (24, "daily")}
GREEN, RED, YELLOW, GREY, WHITE = "#3ddc6b", "#ff5a50", "#ffd21f", "#b5b5b5", "#fff"


def key_levels(m15, d1, w1, mn, now, offset):
    """Time based liquidity: session, day, week, month and year highs and lows. Used for targets only.
    now and candle times are in the broker's clock. Only prices from before now are used."""
    keys = []

    def add(name, before, after):
        if before:
            hi, lo = max(x["h"] for x in before), min(x["l"] for x in before)
            keys.append(dict(name=name + " high", d=1, p=hi, taken=any(x["h"] > hi for x in after)))
            keys.append(dict(name=name + " low", d=-1, p=lo, taken=any(x["l"] < lo for x in after)))

    if offset is not None:  # needs the broker's clock
        recent = [(datetime.fromtimestamp(x["t"] - offset, LONDON), x) for x in m15]
        clock = datetime.fromtimestamp(now - offset, LONDON)
        for name, a, b in (("Asia", 0, 7), ("London", 8, 14)):
            days = sorted({t.date() for t, _ in recent if a <= t.hour < b and (t.date() < clock.date() or clock.hour >= b)})
            if days:
                add(name, [x for t, x in recent if t.date() == days[-1] and a <= t.hour < b],
                    [x for t, x in recent if t.date() > days[-1] or (t.date() == days[-1] and t.hour >= b)])
    # The day still running is read from its 15 minute candles, so a backtest can't see the rest of it.
    d1, w1, mn = ([x for x in r if x["t"] < now] for r in (d1, w1, mn))
    if not d1:
        return keys
    today = [x for x in m15 if x["t"] >= d1[-1]["t"]]
    since = lambda t: [x for x in d1[:-1] if x["t"] >= t] + today
    for r, name in ((d1, "Previous day"), (w1, "Previous week"), (mn, "Previous month")):
        if len(r) > 1:
            add(name, [r[-2]], since(r[-1]["t"]))
    if mn:
        year = lambda x: datetime.fromtimestamp(x["t"], timezone.utc).year
        this = year(mn[-1])
        last = [x for x in mn if year(x) == this - 1]
        if len(last) == 12:
            add("Previous year", last, [x for x in mn[:-1] if year(x) == this] + since(mn[-1]["t"]))
    return keys


def word(d):
    return "buy" if d > 0 else "sell"


def zone(g):
    if g.get("kind") != "ob":
        return "rejection block" if g.get("kind") else "gap"
    return "breaker" if g.get("flip") else "order block"


def rank(g):
    """Best first: order block, overlapping gaps, flipped gap, plain gap, rejection block."""
    return {"ob": 0, "rb": 4}.get(g.get("kind"), 1 if g.get("bpr") else 2 if g.get("flip") else 3)


def kind_of(g):
    """What the score keeps apart: which kind of box a trade was entered from."""
    if g.get("kind"):
        return "rb" if g["kind"] == "rb" else "brk" if g.get("flip") else "ob"
    return "bpr" if g.get("bpr") else "flip" if g.get("flip") else "gap"


class Market:
    def __init__(self, info, engine):
        self.key, self.name, self.pal = info["key"], info["name"], info["pal"]
        self.e = engine
        self.c, self.gaps, self.sweeps, self.log, self.keys = [], [], [], [], []
        self.i, self.A, self.dec = -1, 1.0, 2
        self.setup = self.reached = self.sweep = self.note = self.ob = self.skip = self.met = None

    # ---- small helpers ----
    def f(self, n):
        return f"{n:,.{self.dec}f}"

    def say(self, text, color=WHITE):
        self.log = [dict(time=self.e.now_text(self), text=text, color=color)] + self.log[:11]

    def cancel(self, why):
        self.say(f"Cancelled the {word(self.setup['dir'])} setup: {why}", RED)
        self.setup["g"]["used"] = True
        self.note = dict(text=why, until=self.i + 4)
        self.setup = None

    def bias(self):
        w = self.sweep
        return w["dir"] if w and self.i - w["i"] < 45 else 0

    def big(self):
        f, groups = BIG[self.e.tf][0], []
        for d in self.c:
            n = d["i"] // f
            if groups and groups[-1]["n"] == n:
                t = groups[-1]
                t.update(h=max(t["h"], d["h"]), l=min(t["l"], d["l"]), c=d["c"])
            else:
                groups.append(dict(n=n, h=d["h"], l=d["l"], c=d["c"]))
        return groups[:-1]

    def big_dir(self):
        done = self.big()
        move = done[-1]["c"] - done[-4]["c"] if len(done) >= 4 else 0
        inv, at = 0, -1  # newest gap that was closed through sets the direction
        for k in range(1, len(done) - 1):
            a, b = done[k - 1], done[k + 1]
            d = 1 if b["l"] > a["h"] else -1 if b["h"] < a["l"] else 0
            if not d:
                continue
            for j in range(k + 2, len(done)):
                if done[j]["c"] < a["h"] if d > 0 else done[j]["c"] > a["l"]:
                    if j >= at:
                        at, inv = j, -d
                    break
        return inv or (0 if abs(move) < self.A * 3.5 else 1 if move > 0 else -1)

    def po3(self, d, level):
        """Power of 3: a tight range (accumulation), then the push that swept it (manipulation)."""
        c, e, limit = self.c, len(self.c) - 1, self.A * 5
        for leg in range(1, 11):
            hi, lo, n, k = float("-inf"), float("inf"), 0, e - leg
            while k >= 0 and n < 40:
                h, l = max(hi, c[k]["h"]), min(lo, c[k]["l"])
                if h - l > limit:
                    break
                hi, lo, n, k = h, l, n + 1, k - 1
            if n >= 10 and (level < lo if d > 0 else level > hi):
                return dict(a=c[e - leg - n + 1]["i"], b=c[e - leg]["i"], hi=hi, lo=lo)
        return None

    def turn(self, d):
        """Opening price of the push into the sweep. Closing back past it confirms the turn (CSD)."""
        c, e = self.c, len(self.c) - 1
        opposite = lambda x: (x["c"] - x["o"]) * d < 0
        while e > len(c) - 4 and not opposite(c[e]):
            e -= 1
        if not opposite(c[e]):
            return c[-1]["o"]
        while e > 0 and opposite(c[e - 1]):
            e -= 1
        return c[e]["o"]

    def stacked(self, d, p):
        """Low resistance liquidity: three or more stacked lows (or highs) that one sweep runs through."""
        v, q = [x["l"] if d > 0 else -x["h"] for x in self.c], p if d > 0 else -p
        n, last = 0, float("inf")
        for k in range(len(v) - 3, max(0, len(v) - 42), -1):
            if v[k] < v[k - 1] and v[k] <= v[k + 1]:
                if v[k] >= last or v[k] <= q:
                    break
                last, n = v[k], n + 1
        return n >= 3

    def equal(self, d, p):
        """Turtle soup: two or more nearly equal lows (or highs) swept. Returns the far side of the range, the target."""
        c = self.c[-61:-1]
        v, q = [x["l"] if d > 0 else -x["h"] for x in c], p if d > 0 else -p
        low, n, last = min(v), 0, -9
        for k in range(1, len(v) - 1):
            if v[k] <= v[k - 1] and v[k] <= v[k + 1] and v[k] >= q and v[k] - low <= self.A * 0.4 and k - last > 3:
                n, last = n + 1, k
        return None if n < 2 else max(x["h"] for x in c) if d > 0 else min(x["l"] for x in c)

    def level(self, d, p):
        """Which higher timeframe level did the sweep reach? "early" means engineered liquidity."""
        near, g, early = self.A, self.big(), ""
        for k in range(len(g) - 2, 0, -1):
            x, y, z = g[k - 1], g[k], g[k + 1]
            if (z["l"] > x["h"] and x["h"] - near <= p <= z["l"]) if d > 0 else (z["h"] < x["l"] and z["h"] <= p <= x["l"] + near):
                if p <= (z["l"] + x["h"]) / 2 if d > 0 else p >= (z["h"] + x["l"]) / 2:
                    return "gap"
                early = "early"
            if d > 0 and y["l"] < x["l"] and y["l"] < z["l"] and abs(p - y["l"]) <= near * 2:
                return "old low"
            if d < 0 and y["h"] > x["h"] and y["h"] > z["h"] and abs(p - y["h"]) <= near * 2:
                return "old high"
        return early

    def against(self, d, held=False):
        """What points the other way. Once a setup is held, the paired market must confirm its turn (CSD) to count."""
        x = self.e.markets.get(self.pal)
        if x and abs(x.i - self.i) <= 1 and x.bias() == -d and (x.sweep["csd"] or not held):
            return f"{x.name} points the other way"
        if self.big_dir() == -d:
            return f"the {BIG[self.e.tf][1]} points the other way"
        return ""

    # ---- one candle ----
    def bar(self, b):
        """Take in a candle: boxes it touched, setups it reached."""
        self.i = b["i"]
        if self.c and self.c[-1]["i"] == b["i"]:
            self.c[-1] = b
        else:
            self.c.append(b)
            del self.c[:-420]
        u = self.setup
        if u and (b["l"] <= u["entry"] if u["dir"] > 0 else b["h"] >= u["entry"]):
            u["g"]["used"] = True
            self.reached, self.setup = u, None  # the bot decides whether to enter
        for g in self.gaps:
            if g["mark"] == self.i:
                continue
            up = g["dir"] > 0
            if b["l"] <= g["hi"] if up else b["h"] >= g["lo"]:
                g["touched"] = True
            if g.get("half") is None and (b["l"] <= (g["lo"] + g["hi"]) / 2 if up else b["h"] >= (g["lo"] + g["hi"]) / 2):
                g["half"] = self.i
            if b["l"] <= g["lo"] if up else b["h"] >= g["hi"]:
                g["filled"] = True
        self.gaps = [g for g in self.gaps if (g.get("shut") is None or self.i - g["shut"] < 2) and (self.i - g["mark"] < 42 or self.setup and g is self.setup["g"])]
        u = self.setup
        if u and (b["h"] >= u["target"] if u["dir"] > 0 else b["l"] <= u["target"]):
            self.cancel("price reached the target without coming back")

    def close(self, in_trade, on):
        """The candle has closed: look for sweeps, gaps, order blocks and setups. in_trade is the open trade here, if any."""
        c, z = self.c, self.c[-1]
        for g in self.gaps:
            if g.get("shut") is not None or g["i"] == self.i or g.get("flip"):
                continue
            if z["c"] < g["lo"] if g["dir"] > 0 else z["c"] > g["hi"]:
                if g.get("kind") == "rb":
                    g["filled"] = True
                    continue
                g.update(half=None, rb=False)
                g["dir"] = -g["dir"]
                g.update(edge=g["lo"] if g["dir"] > 0 else g["hi"], flip=True, filled=False, used=False, touched=False, mark=self.i)
                self.say(f"Closed through an order block, now a {word(g['dir'])} breaker" if g.get("kind") == "ob"
                         else f"Closed through a gap, box flips to a {word(g['dir'])} gap", GREEN if g["dir"] > 0 else RED)
        for g in self.gaps:
            if g.get("filled") and g.get("shut") is None:
                g["shut"] = self.i
                self.say(f"{zone(dict(g, flip=False)).capitalize()} used up, box off" if g.get("kind") else "Gap filled, box off", GREY)
        if len(c) > 14:
            old = c[-13:-1]
            lo, hi = min(d["l"] for d in old), max(d["h"] for d in old)
            d = 1 if z["l"] < lo < z["c"] else -1 if z["h"] > hi > z["c"] else 0
            if d:
                p = z["l"] if d > 0 else z["h"]
                self.sweep = dict(i=self.i, dir=d, level=p, hit=self.level(d, p), po3=self.po3(d, p),
                                  turn=self.turn(d), lrl=self.stacked(d, p), eq=self.equal(d, p), csd=False,
                                  took=next((k["name"] for k in self.keys if k["d"] == -d and 0 <= (k["p"] - p) * d <= self.A * 4), ""))
                self.sweeps = (self.sweeps + [self.sweep])[-12:]
                self.say("Low swept, now looking for buys" if d > 0 else "High swept, now looking for sells")
        w = self.sweep
        if w and not w["csd"] and (z["c"] - w["turn"]) * w["dir"] > 0:
            w["csd"] = True
        if w and w["csd"] and self.setup and self.setup["dir"] != w["dir"]:  # one poke at a high or low is not a turn yet
            self.cancel("price turned up" if w["dir"] > 0 else "price turned down")
        if len(c) >= 3:
            a, least = c[-3], self.A * 0.3
            g = None
            if z["l"] - a["h"] > least:
                g = dict(dir=1, lo=a["h"], hi=z["l"], edge=a["l"])
            elif a["l"] - z["h"] > least:
                g = dict(dir=-1, lo=z["h"], hi=a["l"], edge=a["h"])
            if g:
                for x in self.gaps:  # two opposite gaps overlapping: a balanced price range, the strongest kind
                    lo, hi = max(x["lo"], g["lo"]), min(x["hi"], g["hi"])
                    if not x.get("kind") and x.get("shut") is None and (x["dir"] == g["dir"] if x.get("flip") else x["dir"] != g["dir"]) and hi - lo > self.A * 0.15:
                        g.update(lo=lo, hi=hi, bpr=True)
                        break
                g["i"] = g["mark"] = self.i
                self.gaps.append(g)
                self.say(f"Found a {word(g['dir'])} {'overlap (BPR)' if g.get('bpr') else 'gap'}, {self.f(g['lo'])} to {self.f(g['hi'])}", GREEN if g["dir"] > 0 else RED)
        self.order_block()
        self.rejection()
        if self.setup:
            no = self.against(self.setup["dir"], held=True)
            if no:
                self.cancel(no)
        if not on:
            return
        t = self.bias()
        if not t:
            return
        newest = sorted(self.gaps, key=lambda g: -g["mark"])
        ready = [g for g in sorted(newest, key=rank)
                 if g["dir"] == t and not g.get("used") and not g.get("touched") and g.get("shut") is None
                 and g["mark"] >= self.sweep["i"] - 1 and (z["c"] > g["hi"] if t > 0 else z["c"] < g["lo"])]
        if ready and newest[0]["dir"] == t:
            g, u = ready[0], self.setup
            if u and (u["dir"] != t or rank(g) >= rank(u["g"]) and u["sweep"] is self.sweep):
                return  # keep holding: only a better box or a new sweep replaces a setup
            no, hit = self.against(t), self.sweep["hit"]
            if not no and not hit:
                no = "the sweep did not reach a higher timeframe level"
            elif not no and hit == "early":
                no = f"engineered liquidity, the {BIG[self.e.tf][1]} gap was not reached halfway"
            elif not no and not g.get("kind") and not self.sweep["csd"]:
                no = "price has not closed back past the push yet (CSD)"
            if in_trade:  # one trade per chart: only tell about it, once per trade and direction
                if not no and self.met != (in_trade["id"], t):
                    self.met = (in_trade["id"], t)
                    self.e.clash(self, f"new {word(t)} setup while already in a {word(in_trade['dir'])} trade. Kept the trade, left the setup.")
            elif not no:
                self.hold(g)
            elif self.skip != g["mark"]:
                self.skip = g["mark"]
                self.say(f"Skipped a {word(t)} {zone(g)}: {no}", GREY)

    def order_block(self):
        """Last run of opposite candles before the turn, confirmed by a body close past its opening price."""
        d, w, c = self.bias(), self.sweep, self.c
        if not d or self.i - w["i"] > 14:
            return
        z = c[-1]
        opposite = lambda x: (x["c"] - x["o"]) * d < 0
        if opposite(z):
            return
        e = len(c) - 1
        while e >= 0 and not opposite(c[e]) and self.i - c[e]["i"] < 10:
            e -= 1
        if e < 1 or not opposite(c[e]):
            return
        b = e
        while b > 0 and opposite(c[b - 1]) and e - b < 5:
            b -= 1
        run = c[b:e + 1]
        first, end = run[0], run[-1]
        if end["i"] < w["i"] - 2 or self.ob == first["i"] or (z["c"] - first["o"]) * d <= 0:
            return
        if not any(not g.get("kind") and g["dir"] == d and not g.get("flip") and g["i"] >= end["i"] for g in self.gaps):
            return
        far = min(x["l"] for x in run) if d > 0 else max(x["h"] for x in run)
        self.ob = first["i"]
        self.gaps.append(dict(kind="ob", dir=d, lo=min(far, first["o"]), hi=max(far, first["o"]), edge=far, i=first["i"] + 1, mark=self.i))
        self.say(f"Order block confirmed at {self.f(first['o'])}", YELLOW)

    def rejection(self):
        """Price rejects a gap past halfway, then the next candle our way leaves a wick: that wick is the block."""
        d, z = self.bias(), self.c[-1]
        wick = z["o"] - z["l"] if d > 0 else z["h"] - z["o"]
        if not d or (z["c"] - z["o"]) * d <= 0 or wick < self.A * 0.3:
            return
        for g in self.gaps:
            if (not g.get("kind") and g["dir"] == d and g.get("half") is not None and not g.get("rb") and g.get("shut") is None
                    and 0 < self.i - g["half"] <= 6 and (z["c"] > g["lo"] if d > 0 else z["c"] < g["hi"])):
                far, g["rb"] = z["l"] if d > 0 else z["h"], True
                self.gaps.append(dict(kind="rb", dir=d, lo=min(far, z["o"]), hi=max(far, z["o"]), edge=far, i=self.i, mark=self.i))
                self.say(f"Rejection block formed at {self.f(z['o'])}", YELLOW)
                return

    def pool(self, d, entry, risk):
        """Nearest untouched swing high or low that is 2 to 8 times the risk away."""
        c, best, found, far = self.c, None, [], self.sweep["eq"]
        if far is not None and risk * 2 <= (far - entry) * d <= risk * 8:
            return far
        side = (lambda x: x["h"]) if d > 0 else (lambda x: -x["l"])
        for i in range(len(c) - 1, 2, -1):
            v = side(c[i])
            if best is not None and v <= best:
                continue
            best = v
            if i < len(c) - 3 and all(side(c[i - k]) < v for k in (1, 2, 3)):
                level = c[i]["h"] if d > 0 else c[i]["l"]
                found.append(level)
        for k in self.keys:
            if k["d"] == d and not k.get("taken") and not any(x["h"] > k["p"] if d > 0 else x["l"] < k["p"] for x in c):
                found.append(k["p"])
        found = [v for v in found if risk * 2 <= (v - entry) * d <= risk * 8]
        return (min(found) if d > 0 else max(found)) if found else None

    def hold(self, g):
        d, w = g["dir"], self.sweep["level"]
        entry = (g["hi"] + g["lo"]) / 2 if g.get("kind") != "ob" else g["hi"] if d > 0 else g["lo"]
        safe = w if g.get("kind") != "rb" and (entry - w) * d > 0 and abs(entry - w) < self.A * 7 else g["edge"]
        stop = safe - d * self.A * 0.2
        risk = abs(entry - stop)
        liq = self.pool(d, entry, risk)
        self.setup = dict(g=g, sweep=self.sweep, at=self.i, dir=d, entry=entry, stop=stop, target=entry + d * 4 * risk if liq is None else liq, liq=liq is not None)
        self.note = None
        self.say(f"Holding a {word(d)} setup at the {zone(g)}, {self.f(entry)}", YELLOW)
