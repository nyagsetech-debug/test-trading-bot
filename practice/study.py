"""Trade study: finds which groups of trades win or lose, by setup, market, time of day, spread and direction.
It learns on the older 70% of trades, then checks each finding on the newest 30%. It only ever makes trades smaller or skips them."""
import math

NAMES = {
    "kind": {"ob": "Order blocks", "brk": "Breakers", "bpr": "Overlapping gaps", "flip": "Flipped gaps", "gap": "Plain gaps", "rb": "Rejection blocks"},
    "mk": {},  # filled from the trades, because you can add any pair
    "at": {"lo": "London open", "no": "New York open", "lc": "London close", "nc": "New York close", "": "Other times"},
    "gap": {"low": "Low spread", "mid": "Normal spread", "high": "High spread"},
    "dir": {"buy": "Buys", "sell": "Sells"}}
NEED, CHECK = 30, 10  # older trades before a group is judged, and newer trades to check it on


def spread_size(spread, risk):
    """How big the spread is next to the distance to the stop loss."""
    part = spread / risk if risk > 0 else 1
    return "low" if part < 0.08 else "mid" if part < 0.16 else "high"


def tally(trades):
    n = len(trades)
    avg = sum(t["r"] for t in trades) / n if n else 0
    err = math.sqrt(sum((t["r"] - avg) ** 2 for t in trades) / (n - 1) / n) if n > 1 else 9
    return dict(n=n, avg=avg, won=sum(t["r"] > 0 for t in trades), err=err)


def learn(trades):
    """trades: dicts with t (when), r (result per 1 risked), kind, mk, name, at, gap, dir. A trade without a value for a group is left out of that group only."""
    trades = sorted(trades, key=lambda t: t["t"])
    cut = len(trades) * 7 // 10
    old, late, rows = trades[:cut], trades[cut:], []
    base = tally(old)
    for by, names in NAMES.items():
        for key, name in (names or {t["mk"]: t["name"] for t in trades}).items():
            every, a, b = (tally([t for t in part if t.get(by) == key]) for part in (trades, old, late))
            if not every["n"]:
                continue
            # a winner must also beat the average trade
            sure = a["n"] >= NEED and abs(a["avg"]) > 1.6 * a["err"] and (a["avg"] < 0 or a["avg"] - base["avg"] > a["err"])
            side = (1 if a["avg"] > 0 else -1) if sure else 0
            rows.append(dict(by=by, key=key, name=name, all=every, old=a, late=b, side=side, held=bool(side) and b["n"] >= CHECK and b["avg"] * side > 0))
    weak = [r for r in rows if r["side"] < 0]
    kept = [t for t in late if not any(t.get(r["by"]) == r["key"] for r in weak)]
    return dict(rows=rows, all=tally(trades), old=len(old), late=tally(late), kept=tally(kept))


def weak(found, now):
    """The losing groups this setup is in, that also lost on the newest trades."""
    return [r["name"] for r in found["rows"] if r["side"] < 0 and r["held"] and now.get(r["by"]) == r["key"]]
