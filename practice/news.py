"""Big news times for this week, read from Forex Factory's public weekly file. MetaTrader 5 does not share its own calendar with other apps."""
import json, os, threading, time, urllib.request
from datetime import datetime

URL = "https://nfs.faireconomy.media/ff_calendar_thisweek.json"
FRESH, AGAIN, RETRY = 12 * 3600, 3 * 3600, 600  # trusted for, read again after, wait after a failure (the site limits how often it is read)


def parse(raw):
    """Only high impact events, as (UTC seconds, name, currency). Anything unexpected raises, so it is never mistaken for a quiet week."""
    rows = json.loads(raw)
    if not isinstance(rows, list) or not rows:
        raise ValueError("the news file was empty")
    out = []
    for r in rows:
        when = datetime.fromisoformat(r["date"].replace("Z", "+00:00"))
        if when.tzinfo is None:
            raise ValueError("a news time had no time zone")
        if str(r["impact"]).lower() == "high":
            out.append((int(when.timestamp()), str(r["title"])[:80], str(r["country"]).upper()[:3]))
    return sorted(out)


class News:
    def __init__(self, folder, log):
        self.file, self.log = os.path.join(folder, "news.json"), log
        self.events, self.read_at, self.next, self.busy, self.told = [], 0, 0, False, False
        try:
            with open(self.file, encoding="utf-8") as f:
                d = json.load(f)
            self.events, self.read_at = [(int(a), str(b), str(c)) for a, b, c in d["events"]], float(d["at"])
        except (OSError, ValueError, KeyError, TypeError):
            pass

    def ok(self):
        return 0 <= time.time() - self.read_at < FRESH

    def refresh(self):
        """Read the file on the side, so trading never waits for the internet."""
        if self.busy or time.time() < self.next or 0 <= time.time() - self.read_at < AGAIN:
            return
        self.busy, self.next = True, time.time() + RETRY
        threading.Thread(target=self.fetch, daemon=True).start()

    def fetch(self):
        try:
            with urllib.request.urlopen(urllib.request.Request(URL, headers={"User-Agent": "Mozilla/5.0"}), timeout=20) as r:
                self.events = parse(r.read(5_000_000).decode("utf-8"))
            self.read_at, self.told = time.time(), False
            with open(self.file, "w", encoding="utf-8") as f:
                json.dump(dict(at=self.read_at, events=self.events), f)
        except Exception as e:  # no internet, or the site changed: say so once
            if not self.told:
                self.told = True
                self.log(f"News times could not be loaded: {e}")
        finally:
            self.busy = False

    @staticmethod
    def moves(event, money):
        """News in dollars, and news for every country, moves every market here."""
        return event[2] in ("USD", "ALL") or event[2] in money

    def now(self, money, before, after, at=None):
        at = time.time() if at is None else at
        return next((e for e in self.events if self.moves(e, money) and e[0] - before * 60 <= at < e[0] + after * 60), None)
