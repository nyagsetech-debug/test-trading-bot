"""Trading bot: reads charts from MetaTrader 5 and trades a demo account, or a real one after you give permission."""
import json, math, os, queue, re, sys, threading, time, webbrowser, zlib
from collections import Counter
from datetime import date, datetime, timedelta, timezone
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from zoneinfo import ZoneInfo

import MetaTrader5 as mt5
from backtest import Backtest, Bars, Days, Loud, perk_stop, trade_cash
from news import News
from pairs import describe, money_in, starts
import study
from strategy import MARKETS, key_levels, kind_of, word

BACK = 92  # how many days back a backtest can go: 3 months
HERE = os.path.dirname(os.path.abspath(__file__))
# As an app, settings and the trade log sit next to Trading Bot.exe.
DATA = os.path.dirname(sys.executable) if getattr(sys, "frozen", False) else HERE
SETTINGS = os.path.join(DATA, "settings.json")
PORT, MAGIC = 8765, 26123001
LONDON, NEW_YORK = ZoneInfo("Europe/London"), ZoneInfo("America/New_York")
SECONDS = {"1m": 60, "5m": 300, "15m": 900, "1h": 3600}
FRAMES = {"1m": mt5.TIMEFRAME_M1, "5m": mt5.TIMEFRAME_M5, "15m": mt5.TIMEFRAME_M15, "1h": mt5.TIMEFRAME_H1}
# Each city's own clock, so clock changes are handled.
HOURS = {"lo": (LONDON, 480, 600), "no": (NEW_YORK, 570, 690), "lc": (LONDON, 900, 1020), "nc": (NEW_YORK, 900, 960), "any": (LONDON, 0, 1440)}  # any: for testing, off until switched on
PREP = {"no": 10}  # minutes before the open when the bot starts finding setups, without entering
LIMITS = {"limit": (50, 1000), "risk": (0.25, 3), "max": (1, 10), "beAt": (1, 1e6), "trailAt": (0, 1e6), "trailGap": (1, 1e6), "newsPre": (0, 240), "newsPost": (0, 240)}
AI = False  # Trade study was only in version 9
STUDY_FILE = os.path.join(DATA, "study.json")
SWITCHES = ("be", "trail", "learn", "news", "proj")
CORE = {m["key"] for m in MARKETS}
ADDED = 20  # charts you can add. Every chart is read twice a second, so there has to be an end to it.
ENOUGH = 20  # closed trades of a kind before Learn from wins judges it
NAMES = {"ob": "Order blocks", "brk": "Breakers", "bpr": "Overlapping gaps", "flip": "Flipped gaps", "gap": "Plain gaps", "rb": "Rejection blocks"}


def write_log(text):
    line = f"{datetime.now():%Y-%m-%d %H:%M:%S}  {text}"
    print(line)
    with open(os.path.join(DATA, "trades.log"), "a", encoding="utf-8") as f:
        f.write(line + "\n")


def open_hours(hours, at, early=True):
    """Trading hours open at that moment. With early, also the minutes of getting ready before an open."""
    found = []
    for k, (zone, a, b) in HOURS.items():
        t = datetime.fromtimestamp(at, zone)
        if hours.get(k) and (k == "any" or t.weekday() < 5) and a - (PREP.get(k, 0) if early else 0) <= t.hour * 60 + t.minute < b:
            found.append(k)
    return found


def save_file(path, d):
    """Write next to it first, so a crash or a pulled out flash drive never leaves half a file."""
    os.makedirs(os.path.dirname(path), exist_ok=True)
    with open(path + ".new", "w", encoding="utf-8") as f:
        json.dump(d, f)
    os.replace(path + ".new", path)


def london_day():
    return datetime.fromtimestamp(time.time(), LONDON).date()


class Bot:
    def __init__(self):
        self.cfg = dict(on={"gold": True, "nas": True}, hours={k: k != "any" for k in HOURS}, limit=200, risk=1, max=3, tf="1m", added=[], forgot=0,
                        be=True, beAt=200, trail=False, trailAt=200, trailGap=100, learn=False, news=True, newsPre=15, newsPost=15, proj=True)
        try:
            with open(SETTINGS, encoding="utf-8") as f:
                self.apply(json.load(f))
        except (OSError, ValueError):
            pass
        self.running = False  # always starts stopped: you press Start
        self.jobs = queue.Queue()
        self.markets, self.symbols, self.ticks = {}, {}, {}
        self.offset, self.login, self.replay_time = None, None, None
        self.open, self.closed, self.days = [], [], []
        self.wait = {}  # when to try moving a stop again after the broker refused
        self.infos, self.catalog, self.sym_json, self.sym_n, self.pair_msg = list(MARKETS), {}, b"[]", 0, ""
        self.book, self.book_file, self.others, self.deep = dict(trades={}, live={}), None, [], True  # this account's saved trades
        self.hist_json, self.hist_n, self.lessons, self.today = b"[]", 0, {}, ""
        self.clashes, self.clash_day, self.told, self.started = [], None, set(), time.time()
        self.calendar = News(DATA, write_log)
        self.next_history = self.next_keys = self.next_try = self.tries = 0
        self.state = dict(ready=False, why="Starting up")
        self.seen, self.why, self.seen_day, self.counting = Counter(), Counter(), None, False
        self.asked, self.sign = None, dict(n=0, busy=False, error="")  # a login typed into the app
        self.last = ""  # the latest setup that was reached but not traded
        self.trial, self.small, self.next_small = dict(n=0, busy=False, ok=False, text=""), [], 0  # the test trade
        self.quit, self.seen_at, self.bye_at = False, 0, 0
        self.test, self.test_result, self.test_days = dict(n=0, busy=False, error=""), None, []
        self.real, self.allow = False, None  # is this a real account, and your permission to trade it. Never saved.
        self.found, self.tested = study.learn([]), dict(tf="", trades=[])  # what Trade study found, and the backtest trades it learns from
        if AI:
            self.cfg.setdefault("study", "show")
            self.load_study()
        self.loading = None  # candles being read for a backtest

    @property
    def tf(self):
        return self.cfg["tf"]

    def apply(self, d):
        """Only accept known settings with sensible values."""
        if not isinstance(d, dict):
            return
        a = d.get("added")
        if isinstance(a, list):
            self.cfg["added"] = list(dict.fromkeys(x for x in a if isinstance(x, str) and 0 < len(x) <= 64))[:ADDED]
        keys = {"on": CORE | {"x:" + n for n in self.cfg["added"]}, "hours": set(HOURS)}
        for k, allowed in keys.items():
            if isinstance(d.get(k), dict):
                self.cfg[k] = {x: bool(v) for x, v in d[k].items() if x in allowed}
        for k, (lo, hi) in LIMITS.items():
            v = d.get(k)
            if isinstance(v, (int, float)) and not isinstance(v, bool) and math.isfinite(v):
                self.cfg[k] = min(hi, max(lo, int(v) if k == "max" else v))
        for k in SWITCHES:
            if isinstance(d.get(k), bool):
                self.cfg[k] = d[k]
        f = d.get("forgot")
        if isinstance(f, (int, float)) and not isinstance(f, bool) and math.isfinite(f):
            self.cfg["forgot"] = f
        c = d.get("broker")
        if isinstance(c, list) and len(c) == 2 and isinstance(c[0], str) and isinstance(c[1], int) and abs(c[1]) <= 14 * 3600:
            self.cfg["broker"] = c
        if AI and d.get("study") in ("show", "half", "skip"):
            self.cfg["study"] = d["study"]
        if d.get("tf") in FRAMES:
            self.cfg["tf"] = d["tf"]

    def note(self, kind, m, why=""):
        """Count what the bot saw today while it was trading, so the dashboard can say why it did or didn't trade."""
        if not self.counting or not self.is_on(m.key):
            return
        today = datetime.fromtimestamp(time.time(), LONDON).date()
        if today != self.seen_day:
            self.seen_day, self.seen, self.why = today, Counter(), Counter()
        self.seen[kind] += 1
        if why:
            self.why[why] += 1

    def event(self, m, text, color):
        pass  # only the backtest keeps every line

    def clash(self, m, text):
        """Two things got in each other's way: kept for every chart, not only the one on screen."""
        if not self.counting:
            return  # recent history being read back, not happening now
        today = datetime.fromtimestamp(time.time(), LONDON).date()
        if today != self.clash_day:
            self.clash_day, self.clashes = today, []
        name = m.name if isinstance(m, Loud) else m
        self.clashes = [dict(time=datetime.fromtimestamp(time.time(), LONDON).strftime("%H:%M"), name=name, text=text)] + self.clashes[:19]
        if isinstance(m, Loud):
            m.say("Collision: " + text, "#ff5a50")
        write_log(f"collision on {name}: {text}")

    # ---- clocks ----
    def now_text(self, m):
        t = self.replay_time - (self.offset or 0) if self.replay_time else time.time()
        return datetime.fromtimestamp(t, LONDON).strftime("%H:%M")

    def sessions(self, early=True):
        return open_hours(self.cfg["hours"], time.time(), early)

    def hours_view(self):
        out = {}
        for k, (zone, a, b) in HOURS.items():
            day = datetime.now(zone).replace(hour=0, minute=0, second=0, microsecond=0)
            f = lambda n: (lambda t: t.hour * 60 + t.minute)(day.replace(hour=n // 60, minute=n % 60).astimezone(LONDON))
            out[k] = dict(a=0, b=1440) if k == "any" else dict(a=f(a), b=f(b))
        return out

    # ---- connection ----
    def sign_in(self):
        """Hand a login typed into the app to MetaTrader 5. The password is used once and never saved, logged or shown."""
        d, self.asked = self.asked, None
        if d is None:
            return
        self.running = False
        self.sign = dict(n=self.sign["n"] + 1, busy=True, error="")
        self.state = dict(self.state, sign=self.sign)
        number, password, server = (str(d.get(k) or "") for k in ("number", "password", "server"))
        number, server, error = number.strip(), server.strip(), ""
        if not (number.isascii() and number.isdigit() and len(number) < 19 and password and server and len(password) < 200 and len(server) < 200):
            error = "Fill in the account number, password and server. The account number is only digits."
        else:
            who = dict(login=int(number), password=password, server=server, timeout=60000)
            # initialize also opens MetaTrader 5 when it is closed
            ok = mt5.login(who.pop("login"), **who) if mt5.terminal_info() else mt5.initialize(**who)
            if not ok:
                code, text = mt5.last_error()
                if code == -6:
                    error = "MetaTrader 5 refused this login. Check the account number, password and server name."
                elif code == -10003:
                    error = "MetaTrader 5 was not found on this computer. Install it from your broker's website first, then try again."
                elif code == -10005:
                    error = "MetaTrader 5 took too long to answer. Check the server name and your internet, then try again."
                else:
                    error = f"MetaTrader 5 could not log in: {text} ({code}). If this is a new broker, log in once inside MetaTrader 5 first so it learns the server."
        self.sign = dict(self.sign, busy=False, error=error)

    def connect(self):
        """Returns the account, or raises with a plain reason."""
        info = mt5.account_info()
        if info is None:
            if not mt5.initialize():
                raise RuntimeError("Not connected yet. Log in to your account here.")
            info = mt5.account_info()
            if info is None:
                raise RuntimeError("MetaTrader 5 is open, but not logged in. Log in to your account here.")
        if info.trade_mode not in (mt5.ACCOUNT_TRADE_MODE_DEMO, mt5.ACCOUNT_TRADE_MODE_REAL):
            raise RuntimeError("This is a contest account, so nothing will be traded. Log in to a demo or a real account.")
        term = mt5.terminal_info()
        if term is None or not term.connected:
            raise RuntimeError("MetaTrader 5 has no connection to your broker. Check your internet and login.")
        real = info.trade_mode == mt5.ACCOUNT_TRADE_MODE_REAL
        if self.login != (info.login, info.server) or self.real != real:
            self.login, self.real, self.allow = (info.login, info.server), real, None
            self.running, self.tries = False, 0
            self.offset, self.ticks, self.open, self.closed = None, {}, [], []  # another broker can have another clock
            self.open_book(info)
            self.find_symbols()
            self.rebuild()
        return info, self.blocked(term, info)

    def refused(self, acc, opening=False):
        """Asked right before anything is sent: why it may not be, or nothing. New trades on a real account need your permission,
        given for this very account since the bot last started. Trades it already opened can always be closed or protected."""
        if acc is None or (acc.login, acc.server) != self.login:
            return "the account changed"
        if acc.trade_mode == mt5.ACCOUNT_TRADE_MODE_DEMO:
            return ""
        if acc.trade_mode != mt5.ACCOUNT_TRADE_MODE_REAL or not self.real:
            return "the account changed"
        if opening and not (self.running and self.allow and self.allow["who"] == self.login):
            return "real money needs your permission first"
        return ""

    def permit(self, d, info):
        """Allow and start bot, pressed on the real money page."""
        if not self.real or d.get("sure") is not True or d.get("login") != info.login or d.get("ask") not in ("each", "once"):
            return
        for m in self.markets.values():
            if m.setup:
                m.setup.pop("ok", None)
        self.allow, self.running = dict(who=self.login, ask=d["ask"]), True
        write_log(f"REAL MONEY allowed on account {info.login}, {'asking before every trade' if d['ask'] == 'each' else 'trading by itself'}, balance {info.balance:g}, risking {trade_cash(info.balance, self.cfg):g} a trade")

    @staticmethod
    def terms(u):
        return [u["dir"], u["entry"], u["stop"], u["target"]]

    def answer(self, d):
        """Allow or Skip on one setup. It only counts for the exact prices you saw."""
        m = self.markets.get(d["mk"]) if isinstance(d.get("mk"), str) else None
        if not (self.real and self.running and self.allow and m and m.setup and d.get("terms") == self.terms(m.setup)):
            return
        if d.get("ok") is True:
            m.setup["ok"] = self.terms(m.setup)
            m.say("You allowed this trade", "#ffd21f")
        elif d.get("ok") is False:
            m.setup["g"]["used"] = True
            m.cancel("you said no")

    @staticmethod
    def blocked(term, info):
        """Why MetaTrader 5 would refuse every order from the bot, or nothing."""
        if not term.trade_allowed:
            return "Algo Trading is off. Click Algo Trading at the top of MetaTrader 5 so it turns green."
        if getattr(term, "tradeapi_disabled", False):
            return "MetaTrader 5 blocks trades from other apps. In MetaTrader 5 open Tools, Options, Expert Advisors, and untick the box that disables algorithmic trading through the external Python API."
        if not info.trade_allowed:
            return "This login can only look, not trade. Log in with your main password, not the investor (read only) one."
        if not info.trade_expert:
            return "Your broker does not allow bots on this account. Ask your broker, or use a different account."
        return ""

    def find_symbols(self):
        """Brokers name markets differently, for example XAUUSD, XAUUSDm or GOLD."""
        every = mt5.symbols_get() or ()
        names, self.symbols, self.infos = [x.name for x in every], {}, list(MARKETS)
        for info in MARKETS:
            for want in info["names"]:
                hit = self.usable(sorted((n for n in names if starts(n, want)), key=len))
                if hit:
                    self.symbols[info["key"]] = hit
                    break
        taken = set(self.symbols.values())
        self.catalog = {x.name: describe(x) for x in every if x.name not in taken and getattr(x, "trade_mode", mt5.SYMBOL_TRADE_MODE_FULL) == mt5.SYMBOL_TRADE_MODE_FULL}
        self.sym_json = json.dumps([{k: d[k] for k in ("key", "name", "sym", "group")} for d in sorted(self.catalog.values(), key=lambda d: (d["fam"] is None, d["name"]))]).encode()
        self.sym_n += 1
        for name in self.cfg["added"]:
            self.include(name)

    @staticmethod
    def usable(names):
        return next((n for n in names if mt5.symbol_select(n, True) and mt5.symbol_info(n).trade_mode == mt5.SYMBOL_TRADE_MODE_FULL), None)

    def include(self, name):
        """Add one of the broker's symbols, and the market it moves with, which is only there to compare."""
        d = self.catalog.get(name)
        if d is None or not self.usable([name]):
            if not any(x["key"] == "x:" + name for x in self.infos):
                self.infos.append(dict(key="x:" + name, name=name, sym=name, group="Your own symbols", pal=None, names=[name], fam=None))
            return False
        info = dict(d)
        if info["pal"] and info["pal"] not in CORE:
            pals = sorted((n for n, x in self.catalog.items() if x["fam"] == info["pal"]), key=len)
            pal = self.usable(pals)
            info["pal"] = "x:" + pal if pal else None
            if pal and not any(x["key"] == info["pal"] for x in self.infos):
                self.infos.append(dict(self.catalog[pal], pal="x:" + name))
                self.symbols[info["pal"]] = pal
        elif info["pal"] and info["pal"] not in self.symbols:
            info["pal"] = None
        self.infos = [x for x in self.infos if x["key"] != info["key"]] + [info]
        self.symbols[info["key"]] = name
        return True

    def add_pair(self, name):
        d = self.catalog.get(name) if isinstance(name, str) else None
        if d is None:
            self.pair_msg = "Your broker does not offer that one."
        elif name in self.cfg["added"]:
            self.pair_msg = d["name"] + " is already in your charts."
        elif len(self.cfg["added"]) >= ADDED:
            self.pair_msg = f"You can add up to {ADDED} pairs at a time. Remove one first."
        elif not self.include(name):
            self.pair_msg = f"Your broker does not let this account trade {d['name']}."
        else:
            self.cfg["added"].append(name)
            self.cfg["on"][d["key"]] = True
            self.tries, self.next_try = 0, 0
            self.rebuild(missing=True)
            info = next(x for x in self.infos if x["key"] == d["key"])
            self.pair_msg = f"{d['name']} added under {d['group']} and switched on." + ("" if info["pal"] else " It has no partner market, so the bot skips that check for it.")
            write_log(f"added {name}")
            self.save()

    def drop_pair(self, name):
        if not isinstance(name, str) or name not in self.cfg["added"]:
            return
        key = "x:" + name
        shown = next((x["name"] for x in self.infos if x["key"] == key), name)
        if any(p.magic == MAGIC and p.symbol == name for p in mt5.positions_get() or ()):
            self.pair_msg = f"Close the open {shown} trade first, then remove it."
            return
        self.cfg["added"].remove(name)
        self.cfg["on"].pop(key, None)
        # Its chart stays loaded while another added pair is compared with it, and goes once nothing needs it.
        wanted = {"x:" + n for n in self.cfg["added"]}
        wanted |= {x["pal"] for x in self.infos if x["key"] in wanted}
        for x in [x for x in self.infos if x["key"] not in CORE and x["key"] not in wanted]:
            self.infos.remove(x)
            for d in (self.symbols, self.markets, self.ticks):
                d.pop(x["key"], None)
        m = self.markets.get(key)
        if m and m.setup:
            m.setup["g"]["used"], m.setup = True, None
        self.pair_msg = shown + " removed."
        write_log(f"removed {name}")
        self.save()

    # ---- candles ----
    def candles(self, sym, count):
        r = mt5.copy_rates_from_pos(sym, FRAMES[self.tf], 0, count)
        if r is None:
            return []
        s = SECONDS[self.tf]
        return [dict(i=int(x["time"]) // s, o=float(x["open"]), h=float(x["high"]), l=float(x["low"]), c=float(x["close"])) for x in r]

    @staticmethod
    def read(sym, frame, count):
        return Bot.dicts(mt5.copy_rates_from_pos(sym, getattr(mt5, "TIMEFRAME_" + frame), 0, count))

    @staticmethod
    def dicts(r):
        return [] if r is None else [dict(t=int(x["time"]), o=float(x["open"]), h=float(x["high"]), l=float(x["low"]), c=float(x["close"]), s=int(x["spread"])) for x in r]

    def rebuild(self, missing=False):
        """Start from recent history, so boxes and sweeps are there straight away.
        With missing, only charts that are not loaded yet: the others keep their setups."""
        history = {}
        if not missing:
            self.markets = {}
        for info in self.infos:
            sym = self.symbols.get(info["key"])
            if not sym or info["key"] in self.markets:
                continue
            bars = self.candles(sym, 420)
            if len(bars) < 60:
                continue
            m = self.markets[info["key"]] = Loud(info, self)
            m.dec = mt5.symbol_info(sym).digits
            m.A = self.size(bars)
            history[m.key] = bars
        self.load_keys()
        self.counting = False
        self.play(history, trading=False)
        self.counting = True
        if missing:  # these were read on their own, so check them against their partner as it is now
            for k in history:
                m = self.markets[k]
                no = m.setup and m.against(m.setup["dir"], held=True)
                if no:
                    m.cancel(no)

    @staticmethod
    def size(bars):
        last = bars[-101:-1]
        return max(sum(b["h"] - b["l"] for b in last) / len(last), 1e-9)

    def play(self, fresh, trading=True):
        """Feed new candles to every market, oldest first. The last one is still forming."""
        times = sorted({b["i"] for bars in fresh.values() for b in bars})
        at = {k: {b["i"]: b for b in bars} for k, bars in fresh.items()}
        for t in times:
            done = [k for k in fresh if t in at[k] and t != fresh[k][-1]["i"]]
            for k in fresh:
                if t in at[k]:
                    self.markets[k].bar(at[k][t])
            # The clock shown in the log is the moment the candle closed.
            self.replay_time = None if trading else (t + 1) * SECONDS[self.tf]
            for k in done:
                m = self.markets[k]
                m.close(next((p for p in self.open if p["mk"] == k), None) if trading else None, (not trading) or self.is_on(k))
        self.replay_time = None
        if not trading:  # reached in the past, too late now
            for k in fresh:
                self.markets[k].reached = None

    def update(self):
        fresh = {}
        for k, m in self.markets.items():
            bars = self.candles(self.symbols[k], 5)
            if bars and bars[0]["i"] > m.i and m.i >= 0:  # missed candles, for example after sleep
                return self.rebuild()
            fresh[k] = [b for b in bars if b["i"] >= m.i]
            if len(fresh[k]) > 1:
                m.A = self.size(m.c)
        self.play({k: v for k, v in fresh.items() if v})

    def load_keys(self):
        """Time based liquidity: session, day, week, month and year highs and lows. Used for targets only."""
        now = time.time() + (self.offset or 0)
        for k, m in self.markets.items():
            got = [self.read(self.symbols[k], f, n) for f, n in (("M15", 300), ("D1", 40), ("W1", 3), ("MN1", 26))]
            m.keys = key_levels(*got, now, self.offset)
        self.next_keys = time.time() + 120

    # ---- account ----
    def is_on(self, k):
        return self.running and bool(self.cfg["on"].get(k)) and bool(self.sessions())

    def open_book(self, info):
        """Every account keeps its own file with its trades, next to the app. Never a password."""
        safe = re.sub(r"[^A-Za-z0-9._-]", "_", info.server)[:60]
        self.book_file, self.deep = os.path.join(DATA, "history", f"{safe}-{info.login}.json"), True
        self.book, self.others = dict(login=info.login, server=info.server, currency=info.currency, trades={}, live={}), []
        self.wait, self.told, self.next_history = {}, set(), 0
        folder = os.path.dirname(self.book_file)
        for name in sorted(os.listdir(folder)) if os.path.isdir(folder) else ():
            if not name.endswith(".json"):
                continue
            path = os.path.join(folder, name)
            try:
                with open(path, encoding="utf-8") as f:
                    d = json.load(f)
                if not isinstance(d["trades"], dict) or not isinstance(d["live"], dict) or not all(isinstance(t, dict) and {"end", "p", "mk"} <= set(t) for t in d["trades"].values()):
                    raise ValueError("not a history file")
            except (OSError, ValueError, KeyError, TypeError) as e:
                write_log(f"history file {name} could not be read: {e}")
                if path == self.book_file:  # keep it for a look, start a new one, and read the trades from MetaTrader 5 again
                    os.replace(path, path + ".damaged")
                continue
            if path == self.book_file:
                self.book.update(trades=d["trades"], live=d["live"])
            else:
                self.others += list(d["trades"].values())
        self.show_book()

    def save_book(self):
        try:
            save_file(self.book_file, self.book)
        except OSError as e:
            write_log(f"history could not be saved: {e}")

    @staticmethod
    def day_name(day):
        d = datetime.fromtimestamp(day * 86400, timezone.utc)
        return f"{d.day} {d:%b}" + ("" if d.year == datetime.now(timezone.utc).year else f" {d.year}")

    def show_book(self):
        """The saved trades as the app shows them, and what they teach."""
        rows, score = [], {}
        for t in sorted(self.book["trades"].values(), key=lambda t: -t["end"]):
            rows.append(dict({k: t.get(k) for k in ("sym", "side", "lots", "p", "why", "entry", "exit")}, day=self.day_name(t["end"] // 86400),
                             at1=datetime.fromtimestamp(t["utc"], LONDON).strftime("%H:%M") if t.get("utc") else ""))
        for t in [*self.others, *self.book["trades"].values()]:
            if not t.get("risk") or not t.get("kind") or t["why"] == "closed by you" or (t.get("utc") or t["end"]) <= self.cfg["forgot"]:
                continue
            for k, name in ((t["kind"], NAMES.get(t["kind"])), (t["mk"], t.get("name"))):
                x = score.setdefault(k, dict(n=0, w=0, r=0.0, name=name))
                x["n"], x["w"], x["r"] = x["n"] + 1, x["w"] + (t["p"] > 0), x["r"] + t["p"] / t["risk"]
        if AI:
            self.learn()
        self.lessons, self.hist_json = score, json.dumps(rows).encode()
        self.hist_n += 1

    # ---- trade study ----
    def load_study(self):
        try:
            with open(STUDY_FILE, encoding="utf-8") as f:
                d = json.load(f)
            study.learn(d["trades"])
            self.tested = dict(tf=str(d["tf"]), trades=d["trades"])
        except FileNotFoundError:
            pass
        except (OSError, ValueError, KeyError, TypeError, AttributeError) as e:
            write_log(f"study file could not be read, so it starts again: {e!r}")

    @staticmethod
    def session(at):
        """The trading hours a trade was opened in, or nothing."""
        return next(iter(open_hours({k: k != "any" for k in HOURS}, at, early=False)), "")

    def learn(self):
        """Your own closed trades, plus the backtest trades. One that is in both counts once, as your own."""
        mine = []
        for t in [*self.others, *self.book["trades"].values()]:
            if not t.get("risk") or not t.get("kind") or t["why"] == "closed by you" or (t.get("utc") or t["end"]) <= self.cfg["forgot"]:
                continue
            mine.append(dict(t=t.get("in") or t.get("utc") or t["end"], r=t["p"] / t["risk"], kind=t["kind"], mk=t["mk"], name=t.get("name") or t["mk"], at=t.get("at"), gap=t.get("gap"), dir=t["side"].lower()))
        took = {}
        for t in mine:
            took.setdefault((t["mk"], t["dir"]), []).append(t["t"])
        tests = [t for t in self.tested["trades"] if not any(abs(t["t"] - x) < 600 for x in took.get((t["mk"], t["dir"]), ()))]
        self.found = dict(study.learn(mine + tests), mine=len(mine), tests=len(tests))

    def study_test(self, days, tf):
        """Keep a finished backtest's trades to learn from. days: (date, that day's result). Testing a day again replaces it."""
        rows, seen = [], set()
        for day, r in days:
            seen.add(day)
            start = int(datetime.fromisoformat(day).replace(tzinfo=LONDON).timestamp())
            for x in r["trades"]:
                if x["open"] or not x["r0"]:
                    continue
                at = start + x["t0"] * 60
                rows.append(dict(day=day, t=at, r=round(x["p"] / x["r0"], 3), kind=x["kind"], mk=x["mk"], name=x["name"], at=self.session(at), gap=study.spread_size(x["gap"], 1), dir="buy" if x["dir"] > 0 else "sell"))
        kept = [t for t in self.tested["trades"] if t["day"] not in seen] if self.tested["tf"] == tf else []
        oldest = (london_day() - timedelta(days=370)).isoformat()
        self.tested = dict(tf=tf, trades=[t for t in kept if t["day"] >= oldest] + rows)
        save_file(STUDY_FILE, self.tested)

    def losing(self, k, g):
        """Which of this chart and this kind of box lose money so far. Judged only after enough trades."""
        found = [self.lessons.get(x) for x in (kind_of(g), k)]
        return [x["name"] for x in found if x and x["n"] >= ENOUGH and x["r"] < 0]

    def meta(self, p):
        """What the bot remembers about an open trade: its first stop, its perks, what it was entered from."""
        t = self.book["live"].get(str(p.ticket))
        if t is None:
            if self.offset is not None and p.time - self.offset > self.started + 5:
                k = next((k for k, v in self.symbols.items() if v == p.symbol), None)
                self.clash(self.markets.get(k) or p.symbol, "a bot trade opened that this app did not open. Is the bot also running on another computer? Close one of them.")
            t = self.book["live"][str(p.ticket)] = dict(stop0=p.sl, stop=p.sl, be=self.cfg["be"], trail=self.cfg["trail"], trailed=False, kind="", risk=0)
            self.save_book()
        return t

    def value(self, p):
        """Money this trade makes per 1.0 of price, in the account's currency."""
        made = mt5.order_calc_profit(mt5.ORDER_TYPE_BUY, p.symbol, p.volume, p.price_open, p.price_open * 1.001)
        return made / (p.price_open * 0.001) if made and made > 0 else None

    def read_positions(self):
        by_symbol, out = {v: k for k, v in self.symbols.items()}, []
        for p in mt5.positions_get() or ():
            if p.magic != MAGIC or p.symbol not in by_symbol:
                continue
            k, buy = by_symbol[p.symbol], p.type == mt5.POSITION_TYPE_BUY
            t = self.meta(p)
            if p.sl != t["stop"]:  # also when you drag the stop in MetaTrader 5
                t["stop"] = p.sl
                self.save_book()
            stop = mt5.order_calc_profit(mt5.ORDER_TYPE_BUY if buy else mt5.ORDER_TYPE_SELL, p.symbol, p.volume, p.price_open, p.sl) if p.sl else None
            f = lambda n: f"{n:,.{mt5.symbol_info(p.symbol).digits}f}"
            out.append(dict(id=p.ticket, mk=k, sym=p.symbol, side="Buy" if buy else "Sell", dir=1 if buy else -1, lots=f"{p.volume:.2f}",
                            at=int(p.time) // SECONDS[self.tf], entryN=p.price_open, stopN=p.sl or p.price_open, targetN=p.tp or p.price_open,
                            entry=f(p.price_open), now=f(p.price_current), sl=f(p.sl) if p.sl else "None", tp=f(p.tp) if p.tp else "None", be=t["be"], trail=t["trail"],
                            p=round(p.profit + p.swap, 2), atStop=round(stop, 2) if stop is not None else -self.cfg["limit"]))
        self.open = out

    def read_history(self):
        now = int(time.time() + (self.offset or 0))
        # The first look at an account goes back a year, so older bot trades are saved too.
        deals = mt5.history_deals_get(now - (365 if self.deep else 21) * 86400, now + 86400)
        if deals is None and mt5.last_error()[0] == 1:
            deals = ()  # no trades yet on this account
        if deals is None:
            raise RuntimeError("MetaTrader 5 is not answering. Trying again.")
        ours = {d.position_id: d for d in deals if d.magic == MAGIC and d.entry == mt5.DEAL_ENTRY_IN}
        done, live, saved, keys = {}, self.book["live"], self.book["trades"], {v: k for k, v in self.symbols.items()}
        for d in deals:
            if d.position_id in ours:
                t = done.setdefault(d.position_id, dict(p=0.0, end=None, why="closed by you", exit=0))
                t["p"] += d.profit + d.commission + d.swap + d.fee
                if d.entry != mt5.DEAL_ENTRY_IN:
                    t["end"], t["exit"] = d.time, d.price
                    t["why"] = {mt5.DEAL_REASON_SL: "stop loss hit", mt5.DEAL_REASON_TP: "target hit"}.get(d.reason, "closed by you")
                    was = live.get(str(d.position_id)) or saved.get(str(d.position_id)) or {}
                    if d.reason == mt5.DEAL_REASON_SL and was.get("stop") and was["stop"] != was.get("stop0"):
                        t["why"] = "stopped at entry" if was["stop"] == ours[d.position_id].price else "trailing stop hit" if was.get("trailed") else "stop loss hit"
        today, per_day, changed = now // 86400, {}, self.deep
        self.deep, self.closed = False, []
        still = {p["id"] for p in self.open}
        for pid, t in sorted(done.items(), key=lambda x: -(x[1]["end"] or 0)):
            if t["end"] is None or pid in still:
                continue
            day, d, was = t["end"] // 86400, ours[pid], saved.get(str(pid), {})
            per_day[day] = per_day.get(day, 0) + t["p"]
            about, digits = live.get(str(pid)) or was, getattr(mt5.symbol_info(d.symbol), "digits", 5)
            row = dict(id=pid, sym=d.symbol, side="Buy" if d.type == mt5.DEAL_TYPE_BUY else "Sell", lots=f"{d.volume:.2f}", p=round(t["p"], 2), why=t["why"],
                       entry=f"{d.price:,.{digits}f}", exit=f"{t['exit']:,.{digits}f}", end=t["end"], utc=was.get("utc") or (t["end"] - self.offset if self.offset is not None else 0),
                       mk=was.get("mk") or keys.get(d.symbol, "x:" + d.symbol), name=was.get("name") or next((x["name"] for x in self.infos if x["key"] == keys.get(d.symbol)), d.symbol),
                       **{k: about.get(k) for k in ("kind", "risk", "stop", "stop0", "trailed", *(("at", "gap", "in") if AI else ()))})
            if row != was:
                saved[str(pid)], changed = row, True
            if day == today:
                self.closed.append({k: row[k] for k in ("id", "sym", "side", "lots", "p", "why")})
        for pid in [x for x in live if x in saved and int(x) not in still]:
            del live[pid]
            changed = True
        name = self.day_name(today)
        if changed or name != self.today:
            self.today = name
            self.show_book()
            self.save_book()
        days, d = [], today
        while len(days) < 10:
            date = datetime.fromtimestamp(d * 86400, timezone.utc)
            if date.weekday() < 5 or d == today:
                days.insert(0, dict(d=f"{date.day} {date:%b}", v=round(per_day.get(d, 0), 2)))
            d -= 1
        self.days = days
        self.next_history = time.time() + 5

    # ---- trading ----
    def watch(self, block):
        for k, m in self.markets.items():
            sym, tick = self.symbols[k], mt5.symbol_info_tick(self.symbols[k])
            if tick is None:
                continue
            old = self.ticks.get(k)
            if old is None or old[0] != tick.time_msc:
                self.ticks[k] = (tick.time_msc, time.monotonic() if old else 0, tick)
                if old:  # a price that just moved tells us the broker's clock
                    diff = round((tick.time - time.time()) / 1800) * 1800
                    if abs(diff) <= 14 * 3600:
                        if diff != self.offset:
                            self.offset, self.next_keys = diff, 0
                            self.cfg["broker"] = [self.login[1], diff]  # remembered for backtests while the market is closed
                            self.save()
            moving = time.monotonic() - self.ticks[k][1] < 60 if self.ticks[k][1] else False
            if m.setup and not self.is_on(k):
                m.setup["g"]["used"], m.setup = True, None
                m.say("Outside trading hours, setup dropped" if self.running and self.cfg["on"].get(k) else "Bot stopped, setup dropped")
            u, m.reached = m.reached or m.setup, None
            if u and u["g"].get("used") and not self.is_on(k):
                continue
            if u and moving and (u["g"].get("used") or (tick.bid - u["entry"]) * u["dir"] <= 0):
                m.setup = u
                self.enter(k, m, u, sym, tick, block)

    def skip(self, m, why):
        """A setup was reached but not traded: say why, also in the log."""
        write_log(f"no trade on {self.symbols[m.key]}: {why}")
        self.last = f"{self.now_text(m)}, {m.name}: {why}"
        m.cancel(why)

    def enter(self, k, m, u, sym, tick, block):
        d, info = u["dir"], mt5.symbol_info(sym)
        allowed = not self.real or bool(self.allow) and (self.allow["ask"] == "once" or u.get("ok") == self.terms(u))
        price = tick.ask if d > 0 else tick.bid
        u["stop"], u["target"] = round(u["stop"], info.digits), round(u["target"], info.digits)  # before sizing, so the risk is exact
        dist = (price - u["stop"]) * d
        no = m.against(d, held=True) if self.sessions(early=False) else "price got there before the open"
        self.read_positions()
        self.read_history()
        if not no and not allowed:
            no = "price got there before you allowed it"
        if not no and block:
            no = "MetaTrader 5 is blocking trades"
        if not no and (dist <= 0 or (tick.bid - u["stop"]) * d <= 0):
            no = "price went straight past the stop"
        if not no and (tick.bid - u["entry"]) * d > 0.25 * abs(u["entry"] - u["stop"]):
            no = "price moved away before the order could be sent"
        if not no and tick.ask - tick.bid > 0.3 * abs(u["entry"] - u["stop"]):
            no = "the spread is too wide"
        if not no and min(dist, (u["target"] - price) * d) <= info.trade_stops_level * info.point:
            no = "the stop is too close for this broker"
        if not no and any(p["mk"] == k for p in self.open):
            no = "already in a trade here"
        if not no and not self.cfg["news"]:
            no = self.news_block(k, sym)
        about = dict(at=self.session(time.time()), gap=study.spread_size(tick.ask - tick.bid, abs(u["entry"] - u["stop"])))
        found = study.weak(self.found, dict(about, kind=kind_of(u["g"]), mk=k, dir="buy" if d > 0 else "sell")) if AI and self.cfg["study"] != "show" else []
        if not no and found and self.cfg["study"] == "skip":
            no = "Trade study says this loses: " + ", ".join(found)
        if not no and len(self.open) >= self.cfg["max"]:
            n = len(self.open)
            self.clash(m, f"price hit the {word(d)} setup, but {n} trade{' is' if n == 1 else 's are'} already open, your maximum. Setup dropped.")
            no = "max open trades reached"
        mine = [p for p in mt5.positions_get() or () if p.symbol == sym and p.magic != MAGIC]  # trades you opened yourself
        if not no and mine and getattr(mt5.account_info(), "margin_mode", 2) != 2:  # 2: this account keeps trades apart
            self.clash(m, "you have your own trade open here, and this account can only hold one per market. Setup dropped, so your trade is left alone.")
            no = "your own trade is open here"
        if no:
            return self.skip(m, no)
        kind = mt5.ORDER_TYPE_BUY if d > 0 else mt5.ORDER_TYPE_SELL
        per_lot = mt5.order_calc_profit(kind, sym, 1.0, price, u["stop"])
        if per_lot is None or per_lot >= 0:
            return self.skip(m, "could not work out the risk")
        weak = list(dict.fromkeys((self.losing(k, u["g"]) if self.cfg["learn"] else []) + found))
        cash = trade_cash(mt5.account_info().balance, self.cfg) * (0.5 if weak else 1)
        step = info.volume_step
        lots = round(min(math.floor(cash / -per_lot / step + 1e-9) * step, info.volume_max), 8)
        if lots < info.volume_min:
            return self.skip(m, "the smallest trade size would risk too much")
        worst = sum(p["p"] for p in self.closed) + sum(min(p["atStop"], p["p"]) for p in self.open)
        # Open trades can also lose after midnight, when today's profit no longer covers them, so they must fit the limit by themselves.
        held = sum(min(0, p["atStop"]) for p in self.open)
        if min(worst, held) + per_lot * lots < -self.cfg["limit"]:
            return self.skip(m, "it could break the daily loss limit")
        # Last check before any order: still the same account, and still allowed.
        why = self.refused(mt5.account_info(), opening=True)
        if why:
            return self.skip(m, why)
        u["g"]["used"], m.setup, m.note = True, None, None  # one try only, never a repeat order
        before = {p.ticket for p in mt5.positions_get() or ()}
        res = self.send(info, symbol=sym, volume=lots, type=kind, price=price, sl=round(u["stop"], info.digits), tp=round(u["target"], info.digits),
                        magic=MAGIC, comment="trading bot")
        side = "buy" if d > 0 else "sell"
        if res is not None and res.retcode == mt5.TRADE_RETCODE_DONE:
            self.note("entered", m)
            m.say(f"Price hit the setup, entered a {side}" + (f" at half size. Losing so far: {' and '.join(weak)}" if weak else ""), "#ffd21f")
            new = [p.ticket for p in mt5.positions_get() or () if p.magic == MAGIC and p.symbol == sym and p.ticket not in before]
            stop = round(u["stop"], info.digits)
            for n in new or [res.order]:  # it can take a moment to show up as a trade, under the number of its order
                self.book["live"][str(n)] = dict(stop0=stop, stop=stop, be=bool(u.get("be", self.cfg["be"])), trail=bool(u.get("trail", self.cfg["trail"])),
                                                 trailed=False, kind=kind_of(u["g"]), risk=round(-per_lot * lots, 2), **(dict(about, **{"in": int(time.time())}) if AI else {}))
            self.save_book()
            other = next((p for p in self.open if p["mk"] == m.pal and p["dir"] != d), None)
            if other:
                self.clash(m, f"opened a {side} while a {word(other['dir'])} on {self.markets[m.pal].name} is still open. They usually move together.")
            if any((1 if p.type == mt5.POSITION_TYPE_BUY else -1) != d for p in mine):
                self.clash(m, f"opened a {side} while your own trade here goes the other way.")
            write_log(f"{side} {lots} {sym} at {res.price}, stop {u['stop']:.{info.digits}f}, target {u['target']:.{info.digits}f}")
        else:
            why = f"{res.retcode} {res.comment}" if res is not None else str(mt5.last_error())
            self.note("refused", m, f"the broker refused the order: {why}")
            self.clash(m, f"the broker refused the {side}: {why}")
            write_log(f"{side} {sym} refused: {why}")
            self.last = f"{self.now_text(m)}, {m.name}: the broker refused the order, {why}"
        self.read_positions()

    def news_block(self, k, sym):
        """Why news keeps the bot out of this chart right now, or nothing. When the times are unknown it stays out too."""
        if not self.calendar.ok():
            return "news times could not be loaded, and Trade on news is off"
        info = next((x for x in self.infos if x["key"] == k), {})
        hit = self.calendar.now(money_in(k, info.get("fam"), mt5.symbol_info(sym)), self.cfg["newsPre"], self.cfg["newsPost"])
        return f"{hit[1]} news at {datetime.fromtimestamp(hit[0], LONDON):%H:%M}, and Trade on news is off" if hit else ""

    def news_view(self):
        """Today's big news in London time, with the charts each one moves."""
        today, out = datetime.fromtimestamp(time.time(), LONDON).date(), []
        if self.calendar.ok():
            money = {k: money_in(k, next((x["fam"] for x in self.infos if x["key"] == k and "fam" in x), None), mt5.symbol_info(s)) for k, s in self.symbols.items()}
            for e in self.calendar.events:
                t = datetime.fromtimestamp(e[0], LONDON)
                if t.date() == today:
                    out.append(dict(t=t.hour * 60 + t.minute, name=e[1], on=None if e[2] in ("USD", "ALL") else [k for k, c in money.items() if e[2] in c]))
        return out

    @staticmethod
    def send(info, **order):
        """Send a market order. If the broker rejects only the way it gets filled, nothing was traded, so try the next way."""
        ways = [w for bit, w in ((1, mt5.ORDER_FILLING_FOK), (2, mt5.ORDER_FILLING_IOC)) if info.filling_mode & bit] + [mt5.ORDER_FILLING_RETURN]
        for way in ways:
            res = mt5.order_send(dict(order, action=mt5.TRADE_ACTION_DEAL, deviation=20, type_time=mt5.ORDER_TIME_GTC, type_filling=way))
            if res is None or res.retcode != 10030:  # 10030: this way of filling is not supported
                break
        return res

    def try_trade(self, info, block):
        """Open the smallest trade and close it straight away, to prove orders get through. Demo only, and not counted as a bot trade."""
        self.trial = dict(n=self.trial["n"] + 1, busy=True, ok=False, text="")
        ok, text = False, ""
        taken = {p.symbol for p in mt5.positions_get() or ()}
        free = [k for k in self.markets if self.ticks.get(k) and self.ticks[k][1] and time.monotonic() - self.ticks[k][1] < 60 and self.symbols[k] not in taken]
        free.sort(key=lambda k: not self.cfg["on"].get(k))
        if block:
            text = block
        elif info.trade_mode != mt5.ACCOUNT_TRADE_MODE_DEMO:
            text = "Test trades only work on a demo account, so they never cost real money."
        elif not free:
            text = "No free chart has a moving price right now. The market may be closed, or you already have trades open on them."
        else:
            sym = self.symbols[free[0]]
            s, tick, magic = mt5.symbol_info(sym), mt5.symbol_info_tick(sym), MAGIC + 1
            res = self.send(s, symbol=sym, volume=s.volume_min, type=mt5.ORDER_TYPE_BUY, price=tick.ask, magic=magic, comment="test trade")
            if res is None or res.retcode != mt5.TRADE_RETCODE_DONE:
                text = f"MetaTrader 5 refused the test trade on {sym}: " + (f"{res.comment} ({res.retcode})" if res is not None else str(mt5.last_error()))
            else:
                for _ in range(10):
                    mine = [p for p in mt5.positions_get() or () if p.magic == magic and p.symbol == sym]
                    if not mine:
                        time.sleep(0.3)
                        continue
                    tick = mt5.symbol_info_tick(sym)
                    self.send(s, position=mine[0].ticket, symbol=sym, volume=mine[0].volume, type=mt5.ORDER_TYPE_SELL, price=tick.bid, magic=magic, comment="test trade close")
                    ok = not [p for p in mt5.positions_get() or () if p.magic == magic and p.symbol == sym]
                    if ok:
                        break
                    time.sleep(0.3)
                text = f"It works. A test trade of {s.volume_min:g} lots on {sym} opened and closed." if ok else f"The test trade on {sym} opened but did not close. Close it yourself in MetaTrader 5."
        write_log("Test trade: " + text)
        self.trial = dict(self.trial, busy=False, ok=ok, text=text)

    def too_small(self, info):
        """Charts where even the smallest trade would likely risk more than you allow."""
        if time.time() < self.next_small:
            return
        self.next_small, self.small = time.time() + 30, []
        for k, m in self.markets.items():
            s, price = mt5.symbol_info(self.symbols[k]), m.c[-1]["c"]
            loss = mt5.order_calc_profit(mt5.ORDER_TYPE_BUY, self.symbols[k], s.volume_min, price, price - 2 * m.A) if s else None
            if loss and -loss > trade_cash(info.balance, self.cfg):
                self.small.append(k)

    def protect(self):
        """The break-even and trailing perks. A stop is only ever moved in the trade's favour."""
        for p in mt5.positions_get() or ():
            if p.magic != MAGIC or not p.sl or time.time() < self.wait.get(p.ticket, 0):
                continue
            t, d, value = self.meta(p), 1 if p.type == mt5.POSITION_TYPE_BUY else -1, self.value(p)
            stop = perk_stop(self.cfg, t["be"], t["trail"], p.price_open, p.sl, p.price_current, d, value) if value else None
            if stop is not None:
                self.move_stop(p, t, d, stop)

    def move_stop(self, p, t, d, stop, by_you=False):
        """Returns why it could not be moved, or nothing."""
        info = mt5.symbol_info(p.symbol)
        if self.refused(mt5.account_info()):
            return "The account changed."
        entry = stop == p.price_open
        near = p.price_current - d * (info.trade_stops_level + 1) * info.point  # brokers keep a gap between price and stop
        if (stop - near) * d > 0:
            if entry:
                return "Price is too close to your entry right now."
            stop = near
        stop = p.price_open if entry else round(stop, info.digits)
        if (stop - p.sl) * d <= 0:
            return "The stop is already there or better."
        res = mt5.order_send(dict(action=mt5.TRADE_ACTION_SLTP, position=p.ticket, symbol=p.symbol, sl=stop, tp=p.tp, magic=MAGIC))
        ok = res is not None and res.retcode == mt5.TRADE_RETCODE_DONE
        m = next((self.markets.get(k) for k, v in self.symbols.items() if v == p.symbol), None)
        if not ok:
            self.wait[p.ticket] = time.time() + 10  # wait before trying again
            why = res.comment if res is not None else str(mt5.last_error())
            if (p.ticket, why) not in self.told:
                self.told.add((p.ticket, why))
                self.clash(m or p.symbol, f"the broker refused to move the stop, so the old stop stays: {why}")
            return "The broker refused: " + why
        first, t["stop"], t["trailed"] = not t["trailed"], stop, t["trailed"] or not entry
        self.wait[p.ticket] = time.time() + 1
        self.save_book()
        text = ("You moved the stop to entry" if by_you else "Break-even: stop moved to entry") if entry else "Trailing stop started" if first else ""
        if text:
            if m:
                m.say(f"{text} at {stop:,.{info.digits}f}", "#3ddc6b")
            write_log(f"{p.symbol}: {text} at {stop:.{info.digits}f}")
        return ""

    def perk(self, d):
        """A perk switched on one trade, on one held setup, or on everything at once."""
        live, key = {str(p.ticket): p for p in mt5.positions_get() or () if p.magic == MAGIC}, d.get("key")
        p = live.get(str(d.get("id")))
        if d.get("all") in ("be", "trail"):
            key = d["all"]
            for n, x in live.items():
                self.meta(x)[key] = self.cfg[key]
            for m in self.markets.values():
                if m.setup:
                    m.setup.pop(key, None)
        elif p is not None and d.get("now") is True:
            side = 1 if p.type == mt5.POSITION_TYPE_BUY else -1
            m = next((self.markets.get(k) for k, v in self.symbols.items() if v == p.symbol), None)
            why = self.move_stop(p, self.meta(p), side, p.price_open, by_you=True)
            if why and m:
                m.say("Stop not moved. " + why, "#ff5a50")
        elif key in ("be", "trail") and isinstance(d.get("on"), bool):
            m = self.markets.get(d["mk"]) if isinstance(d.get("mk"), str) else None
            if p is not None:
                self.meta(p)[key] = d["on"]
            elif m and m.setup:
                m.setup[key] = d["on"]
        self.save_book()

    def close(self, ids):
        if self.refused(mt5.account_info()):
            return
        for p in mt5.positions_get() or ():
            if p.magic != MAGIC or p.ticket not in ids:
                continue
            buy, tick, info = p.type == mt5.POSITION_TYPE_BUY, mt5.symbol_info_tick(p.symbol), mt5.symbol_info(p.symbol)
            res = self.send(info, position=p.ticket, symbol=p.symbol, volume=p.volume, type=mt5.ORDER_TYPE_SELL if buy else mt5.ORDER_TYPE_BUY,
                            price=tick.bid if buy else tick.ask, magic=MAGIC, comment="trading bot close")
            ok = res is not None and res.retcode == mt5.TRADE_RETCODE_DONE
            write_log(f"close {p.symbol} {'done' if ok else 'refused: ' + (res.comment if res is not None else str(mt5.last_error()))}")
        self.next_history = 0

    # ---- backtest ----
    def backtest(self, first, last):
        """Get the candles from MetaTrader 5 a chart at a time, so live trading carries on. load_test() does the reading."""
        if self.test["busy"]:
            return
        self.test = dict(n=self.test["n"] + 1, busy=True, error="")
        today = london_day()
        try:
            first, last = date.fromisoformat(first), date.fromisoformat(last)
        except (TypeError, ValueError):
            return self.stop_test("Pick the days to test first.")
        if not today - timedelta(days=BACK) <= first <= last <= today:
            return self.stop_test("Pick days from the past 3 months.")
        clock = self.cfg.get("broker") or ["", 0]
        offset = self.offset if self.offset is not None else clock[1] if clock[0] == self.login[1] else None
        if offset is None:
            return self.stop_test("The bot needs one live price first, to learn your broker's clock. Try again when the market is open.")
        begin = int(datetime(first.year, first.month, first.day, tzinfo=LONDON).timestamp()) + offset
        self.loading = dict(first=first, last=last, today=today, offset=offset, begin=begin, tf=self.tf, todo=list(self.symbols.items()), all=len(self.symbols), data={}, have={}, grew=time.monotonic(), asked=set())
        self.test["load"] = [0, len(self.symbols)]

    def stop_test(self, error):
        self.loading = None
        self.test = dict(n=self.test["n"], busy=False, error=error)

    def bars(self, sym, frame, count):
        """Raw candles. Asking for more than MetaTrader 5's own chart limit gives nothing, so then ask for fewer."""
        while count > 1000:
            r = mt5.copy_rates_from_pos(sym, getattr(mt5, "TIMEFRAME_" + frame), 0, count)
            if r is not None and len(r):
                return r
            count = count * 9 // 10
        return []

    def load_test(self):
        """One chart each turn. MetaTrader 5 downloads old candles in the background, so a chart that is still short is asked for again until nothing more comes."""
        ld = self.loading
        if not ld:
            return
        if self.tf != ld["tf"]:
            return self.stop_test("You changed the candle size, so the backtest stopped. Start it again.")
        if ld["todo"]:
            k, sym = ld["todo"].pop(0)
            sec = SECONDS[self.tf]
            span = time.time() + ld["offset"] - ld["begin"]
            raw = self.bars(sym, "M1", int(span / 60) + 2500)
            if len(raw) and raw[0]["time"] < ld["have"].get(k, 1e12):  # older candles came in
                ld["have"][k], ld["grew"] = raw[0]["time"], time.monotonic()
            late = not len(raw) or raw[0]["time"] > ld["begin"]
            if late and (k not in ld["asked"] or time.monotonic() - ld["grew"] < 8):
                ld["asked"].add(k)
                ld["todo"].append((k, sym))
                return
            self.test["load"] = [ld["all"] - len(ld["todo"]), ld["all"]]
            info, tick, m1 = mt5.symbol_info(sym), mt5.symbol_info_tick(sym), Bars(raw) if len(raw) else []
            price = m1[-1]["c"] if len(m1) else 0
            made = mt5.order_calc_profit(mt5.ORDER_TYPE_BUY, sym, 1.0, price, price * 1.001) if price and info else None
            if made and made > 0:
                frame = dict(zip(SECONDS, ("M1", "M5", "M15", "H1")))[self.tf]
                ld["data"][k] = dict(sym=sym, dec=info.digits, value=made / (price * 0.001), point=info.point, step=info.volume_step, min=info.volume_min, max=info.volume_max,
                                     level=info.trade_stops_level, money=money_in(k, next((x.get("fam") for x in self.infos if x["key"] == k), None), info), spread=tick.ask - tick.bid if tick else 0, m1=m1,
                                     tf=m1 if frame == "M1" else Bars(self.bars(sym, frame, int(span / sec) + 1000)), m15=self.dicts(self.bars(sym, "M15", int(span / 900) + 1000)),
                                     d1=self.read(sym, "D1", 150), w1=self.read(sym, "W1", 22), mn=self.read(sym, "MN1", 27))
            return
        self.loading = None
        data, offset, first, last, today = (ld[x] for x in ("data", "offset", "first", "last", "today"))
        infos, cfg, sec, news, start = list(self.infos), json.loads(json.dumps(self.cfg)), SECONDS[self.tf], self.calendar if self.calendar.ok() else None, mt5.account_info().balance
        at = f"{datetime.fromtimestamp(time.time(), LONDON):%H:%M}"
        job = Days(lambda balance, carried=(): Backtest(data, infos, cfg, offset, LONDON, open_hours, sec, self.size, balance, self.losing, news, carried), start)
        self.test.pop("load", None)
        self.test["job"] = job

        def work():
            error, out = "", None
            try:
                got = job.run(first, last, today)
                out = json.dumps(dict(got, at=at)).encode()
                if AI:
                    days = [(first.isoformat(), got)] if first == last else [(x["date"], json.loads(zlib.decompress(z))) for x, z in zip(got["days"], job.days)]
                    self.jobs.put(("study", dict(days=days, tf=got["tf"])))
            except ValueError as e:
                error = str(e)
            except Exception as e:
                write_log(f"Backtest problem: {e!r}")
                error = f"The backtest stopped because of a problem: {e}"
            self.test_result, self.test_days = out, job.days if out and first != last else []
            self.test = dict(n=self.test["n"], busy=False, error=error)

        threading.Thread(target=work, daemon=True).start()

    def test_view(self):
        t = self.test
        return dict(n=t["n"], busy=t["busy"], error=t["error"], done=t["job"].done if "job" in t else 0, load=t.get("load"), date=london_day().isoformat())

    # ---- main loop ----
    def save(self):
        save_file(SETTINGS, self.cfg)

    def run_jobs(self, info, block):
        while not self.jobs.empty():
            kind, d = self.jobs.get()
            if kind == "close":
                self.close({x for x in d.get("ids", []) if isinstance(x, int)} if isinstance(d.get("ids"), list) else set())
                continue
            if kind == "backtest":
                self.backtest(d.get("from"), d.get("to"))
                continue
            if kind == "study":
                self.study_test(d["days"], d["tf"])
                self.learn()
                continue
            if kind == "try":
                self.try_trade(info, block)
                continue
            if kind == "real":
                self.permit(d, info)
                continue
            if kind == "allow":
                self.answer(d)
                continue
            if kind == "perk":
                self.perk(d)
                continue
            if kind in ("add", "drop"):
                (self.add_pair if kind == "add" else self.drop_pair)(d.get("name"))
                continue
            if kind == "forget":
                self.cfg["forgot"] = int(time.time())
                self.save()
                self.show_book()
                continue
            tf, self.next_small = self.tf, 0
            for k in ("broker", "added", "forgot"):
                d.pop(k, None)
            self.apply(d)
            if self.real and d.get("running") is True and not self.running:
                d.pop("running")  # a real account only starts from the real money page
            if isinstance(d.get("running"), bool):
                if self.running != d["running"]:
                    on = [self.symbols[k] for k in self.markets if self.cfg["on"].get(k)]
                    write_log(f"Bot started on {', '.join(on) or 'no charts'}, {self.tf}, balance {info.balance:g}, risking {trade_cash(info.balance, self.cfg):g} a trade" if d["running"] else "Bot stopped")
                self.running = d["running"]
                if not self.running:
                    self.allow = None  # it asks again next time
            self.save()
            if self.tf != tf:
                self.tries = 0  # look for every chart again, also ones given up on before
                self.find_symbols()
                self.rebuild()

    def turn(self):
        self.sign_in()
        info, block = self.connect()
        self.run_jobs(info, block)
        self.load_test()
        self.calendar.refresh()
        self.protect()
        self.read_positions()
        if time.time() > self.next_history:
            self.read_history()
        if time.time() > self.next_keys:
            self.load_keys()
        if len(self.markets) < len(self.symbols) and time.time() > self.next_try:
            self.tries += 1  # MetaTrader 5 may still be downloading a chart: try a few times, then go without it
            if self.tries > 5:
                self.symbols = {k: v for k, v in self.symbols.items() if k in self.markets}
            else:
                self.rebuild(missing=True)
            self.next_try = time.time() + 20
        self.update()
        self.watch(block)
        self.too_small(info)
        self.state = self.snapshot(info, block)

    def snapshot(self, info, block):
        sims = {}
        for k, m in self.markets.items():
            tick = self.ticks.get(k)
            u = m.setup
            sims[k] = dict(i=m.i, A=m.A, dec=m.dec, sym=self.symbols[k], c=m.c, gaps=m.gaps, sweep=m.sweep, sweeps=m.sweeps, note=m.note, log=m.log, keys=m.keys,
                           price=tick[2].bid if tick else m.c[-1]["c"], moving=bool(tick and tick[1] and time.monotonic() - tick[1] < 90), spread=f"{tick[2].ask - tick[2].bid:.{m.dec}f}" if tick else "",
                           setup=dict(gi=next((n for n, g in enumerate(m.gaps) if g is u["g"]), 0), **{x: u[x] for x in ("dir", "entry", "stop", "target", "liq", "sweep", "at", "be", "trail") if x in u}, ok=u.get("ok") == self.terms(u)) if u else None)
        t = datetime.now(LONDON)
        extra = [dict({k: x[k] for k in ("key", "name", "sym", "group", "pal")}, added=x["key"][2:] in self.cfg["added"]) for x in self.infos if x["key"] not in CORE]
        return dict(**(dict(ai=True, found=self.found) if AI else {}), extra=extra, pairMsg=self.pair_msg, symN=self.sym_n, histN=self.hist_n, today=self.today, lessons=self.lessons, clashes=self.clashes if self.clash_day == t.date() else [],
                    newsList=self.news_view(), newsBad="" if self.calendar.ok() else "Loading news times." if self.calendar.busy else "News times could not be loaded.",
                    ready=bool(sims), why="" if sims else "Loading charts from MetaTrader 5.", sims=sims, clock=t.hour * 60 + t.minute, weekend=t.weekday() > 4,
                    hoursAt=self.hours_view(), account=dict(login=info.login, server=info.server, currency=info.currency, balance=info.balance, equity=info.equity),
                    algo=not block, block=block, last=self.last, trial=self.trial, small=self.small, open=self.open, closed=self.closed, days=self.days, running=self.running, real=self.real, ask=self.allow["ask"] if self.allow else "", test=self.test_view(),
                    sign=self.sign, seen=dict(self.seen), passed=self.why.most_common(3), **self.cfg)

    def loop(self):
        while not self.quit:
            try:
                self.turn()
            except RuntimeError as e:
                self.running = False
                if self.loading:
                    self.stop_test("MetaTrader 5 disconnected, so the backtest stopped. Start it again.")
                self.jobs = queue.Queue()  # clicks made while disconnected are dropped
                self.state = dict(ready=False, why=str(e), sign=self.sign)
                self.login = None
                for _ in range(8):  # try again soon, or at once when someone logs in
                    if not self.asked:
                        time.sleep(0.25)
            except Exception as e:  # keep going, but never trade blind
                self.running = False
                self.login = None
                if self.loading:
                    self.stop_test(f"The backtest stopped because of a problem: {e}")
                write_log(f"Problem, bot stopped: {e!r}")
                self.state = dict(ready=False, why=f"Something went wrong, so the bot stopped: {e}", sign=self.sign)
                time.sleep(3)
            time.sleep(0.5)


def server(bot):
    class Page(BaseHTTPRequestHandler):
        def allowed(self):  # only this computer's own dashboard may talk to the bot
            return self.headers.get("Host") in (f"127.0.0.1:{PORT}", f"localhost:{PORT}")

        def send(self, code, body=b"", kind="application/json"):
            self.send_response(code)
            self.send_header("Content-Type", kind + "; charset=utf-8")
            self.send_header("Content-Length", str(len(body)))
            self.send_header("Cache-Control", "no-store")
            self.end_headers()
            self.wfile.write(body)

        def do_GET(self):
            if not self.allowed():
                return self.send(403)
            if self.path == "/app":  # tells a second start that the app is already open
                return self.send(200, b'"Trading Bot"')
            if self.path == "/icon.png":
                with open(os.path.join(HERE, "icon.png"), "rb") as f:
                    return self.send(200, f.read(), "image/png")
            if self.path == "/state":
                bot.seen_at = time.time()
                return self.send(200, json.dumps(bot.state).encode())
            if self.path == "/backtest":
                return self.send(200, bot.test_result or b"null")
            if self.path.startswith("/backtest/"):  # one of the tested days
                n, days = self.path[10:], bot.test_days
                return self.send(200, zlib.decompress(days[int(n)])) if n in map(str, range(len(days))) else self.send(404)
            if self.path == "/history":
                return self.send(200, bot.hist_json)
            if self.path == "/symbols":
                return self.send(200, bot.sym_json)
            if self.path == "/":
                with open(os.path.join(HERE, "dashboard.html"), "rb") as f:
                    return self.send(200, f.read(), "text/html")
            self.send(404)

        def do_POST(self):
            n = int(self.headers.get("Content-Length") or 0)
            if not self.allowed() or self.headers.get("X-Bot") != "1" or n > 10000:
                return self.send(403)
            try:
                d = json.loads(self.rfile.read(n))
            except ValueError:
                return self.send(400)
            if self.path == "/bye":
                bot.bye_at = time.time()
                return self.send(200, b"{}")
            if self.path == "/login" and isinstance(d, dict):
                bot.asked = d
                return self.send(200, b"{}")
            if self.path not in ("/set", "/close", "/backtest", "/try", "/perk", "/real", "/allow", "/add", "/drop", "/forget") or not isinstance(d, dict):
                return self.send(404)
            bot.jobs.put((self.path[1:], d))
            self.send(200, b"{}")

        def log_message(self, *a):
            pass

    class Server(ThreadingHTTPServer):
        allow_reuse_address = os.name != "nt"  # on Windows, reuse would let two bots run at once

    return Server(("127.0.0.1", PORT), Page)


if __name__ == "__main__":
    try:
        bot = Bot()
        web = server(bot)
    except OSError:
        sys.exit("The bot is already running in another window.")
    threading.Thread(target=web.serve_forever, daemon=True).start()
    print(f"\nPractice bot is on. Dashboard: http://127.0.0.1:{PORT}\nKeep this window open. Close it to stop the bot.\n")
    if "--no-browser" not in sys.argv:
        webbrowser.open(f"http://127.0.0.1:{PORT}")
    bot.loop()
