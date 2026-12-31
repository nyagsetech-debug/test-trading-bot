"""Any pair or symbol the broker offers: readable names, groups, and which market moves with which."""
import re

# id, name, group, partner to compare with (a chart from strategy.MARKETS or another id here), how brokers spell it
FAMILIES = [
    ("plat", "Platinum", "Metals", "gold", ["XPTUSD", "PLATINUM"]),
    ("pall", "Palladium", "Metals", "gold", ["XPDUSD", "PALLADIUM"]),
    ("copper", "Copper", "Metals", None, ["XCUUSD", "COPPER"]),
    ("aud", "AUD/USD", "Currencies", "eur", ["AUDUSD"]),
    ("nzd", "NZD/USD", "Currencies", "eur", ["NZDUSD"]),
    ("jpy", "USD/JPY", "Currencies", "chf", ["USDJPY"]),
    ("chf", "USD/CHF", "Currencies", "jpy", ["USDCHF"]),
    ("cad", "USD/CAD", "Currencies", "chf", ["USDCAD"]),
    ("eurjpy", "EUR/JPY", "Currencies", "eur", ["EURJPY"]),
    ("gbpjpy", "GBP/JPY", "Currencies", "gbp", ["GBPJPY"]),
    ("ger", "Germany 40", "Indices", "spx", ["DE40", "GER40", "DAX40", "DE30", "GER30"]),
    ("uk", "UK 100", "Indices", "spx", ["UK100", "FTSE100"]),
    ("fra", "France 40", "Indices", "spx", ["FRA40", "FR40", "CAC40"]),
    ("eu50", "Euro 50", "Indices", "spx", ["EU50", "EUSTX50", "STOXX50"]),
    ("rus", "Russell 2000", "Indices", "spx", ["US2000", "RUSSELL2000"]),
    ("jap", "Japan 225", "Indices", "spx", ["JP225", "JPN225", "NIKKEI225"]),
    ("hk", "Hong Kong 50", "Indices", "spx", ["HK50", "HSI50"]),
    ("aus", "Australia 200", "Indices", "spx", ["AUS200", "AU200"]),
    ("wti", "US oil", "Energy and crypto", "brent", ["XTIUSD", "USOIL", "WTI"]),
    ("brent", "Brent oil", "Energy and crypto", "wti", ["XBRUSD", "UKOIL", "BRENT"]),
    ("gas", "Natural gas", "Energy and crypto", None, ["XNGUSD", "NATGAS", "NGAS"]),
    ("btc", "Bitcoin", "Energy and crypto", "eth", ["BTCUSD"]),
    ("eth", "Ethereum", "Energy and crypto", "btc", ["ETHUSD"]),
    ("sol", "Solana", "Energy and crypto", "btc", ["SOLUSD"]),
    ("xrp", "XRP", "Energy and crypto", "btc", ["XRPUSD"]),
    ("ltc", "Litecoin", "Energy and crypto", "btc", ["LTCUSD"]),
    ("doge", "Dogecoin", "Energy and crypto", "btc", ["DOGEUSD", "DOGUSD"]),
]
SHARES = {"AAPL": "Apple", "NVDA": "Nvidia", "TSLA": "Tesla", "MSFT": "Microsoft", "AMZN": "Amazon", "GOOGL": "Google", "META": "Meta"}
# Listed first is named first, as brokers do.
MONEY = ["EUR", "GBP", "AUD", "NZD", "USD", "CAD", "CHF", "SGD", "NOK", "SEK", "DKK", "PLN", "TRY", "ZAR", "MXN", "HKD", "CNH", "CNY", "CZK", "HUF", "ILS", "THB", "INR", "KRW", "JPY"]
KINDS = [("Metals", "metal"), ("Shares", "stock|share|equit|nasdaq|nyse"), ("Currencies", "forex|currenc|majors|minors|exotics|\\bfx"),
         ("Indices", "indic|index"), ("Energy and crypto", "crypto|energ|oil|commodit|futures")]
# News in a currency moves everything priced in it. An index also follows its own country.
OTHER_MONEY = {"nas": "USD", "spx": "USD", "dow": "USD", "ger": "EUR", "fra": "EUR", "eu50": "EUR", "uk": "GBP", "jap": "JPY", "aus": "AUD", "hk": "CNY"}


def starts(name, want):
    """XAUUSDm or DE40.cash match XAUUSD and DE40, but US500 does not match US5000."""
    return name.upper().startswith(want) and not name[len(want):len(want) + 1].isdigit()


def family(name):
    return next((f for f in FAMILIES if any(starts(name, w) for w in f[4])), None)


def describe(s):
    """What the app shows for one of the broker's symbols. s is what MetaTrader 5 says about it."""
    name, up = s.name, s.name.upper()
    f, token = family(name), re.split(r"[^A-Z0-9]", up)[0]
    text, path = str(getattr(s, "description", "") or ""), str(getattr(s, "path", "") or "")
    d = dict(key="x:" + name, name=name, sym=text[:40] or name, group="Your own symbols", pal=None, names=[name], fam=f[0] if f else None)
    if f:
        d.update(name=f[1], group=f[2], pal=f[3], sym=name)
    elif up[:3] in MONEY and up[3:6] in MONEY and up[:3] != up[3:6]:
        d.update(name=up[:3] + "/" + up[3:6], group="Currencies", sym=name)
    elif token in SHARES:
        d.update(name=SHARES[token], group="Shares", pal="nas", sym=name)
    else:
        folder = path.rsplit("\\", 1)[0].lower()
        d["group"] = next((g for g, w in KINDS if re.search(w, folder)), "Your own symbols")
        if d["group"] == "Shares":
            d["pal"] = "nas"
    return d


def money_in(key, fam, s):
    """Currencies whose news can move this market."""
    found = {str(getattr(s, n, "") or "").upper() for n in ("currency_base", "currency_profit")}
    found.add(OTHER_MONEY.get(fam or key, ""))
    return found - {""}
