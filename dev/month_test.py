# three months in one go: python3 month_test.py 1m|5m
import sys,time,resource,json,zlib
tf=sys.argv[1];sys.argv=['x',tf,'8']
import bt_test as H,numpy as np
from datetime import date
B=H.B;sec=B.SECONDS[tf];today=date(2026,12,30);src=open(__file__.replace('month_','week_')).read()
exec(src[src.index("def week("):src.index("def run(")])
import backtest as N
dt=[("time","i8"),("open","f8"),("high","f8"),("low","f8"),("close","f8"),("spread","i4")];D=week(95)
bars=lambda m:N.Bars(np.array([tuple(b[x] for x in "tohlcs") for b in m],dtype=dt))
D={k:dict(d,m1=(m:=bars(d["m1"])),tf=m if sec==60 else bars(d["tf"])) for k,d in D.items()};m0=resource.getrusage(resource.RUSAGE_SELF).ru_maxrss
w=N.Days(lambda bal,car=():N.Backtest(D,B.MARKETS,C,H.OFF,B.LONDON,B.open_hours,sec,B.Bot.size,bal,lambda k,g:[],None,car),1e5);t=time.time();r=w.run(date(2026,9,30),today,today)
bad=[];late=0  # by the London day each trade CLOSED: its own trades closed that day, plus yesterday's that closed after midnight
for d,x in zip(r["days"],w.days):
    own=json.loads(zlib.decompress(x))["trades"];p=sum(t["p"] for t in own if t["t1"]<1440)+late
    late=sum(t["p"] for t in own if t["t1"]>=1440)
    if p<-1500*1.02: bad.append((d["date"],round(p)))
print("PASS" if len(r["days"])==66 and not bad and not r["short"] and abs(sum(d["p"] for d in r["days"])-sum(x["p"] for x in r["trades"]))<1 else "FAIL",tf,len(r["days"]),"days",len(r["trades"]),"trades",r["candles"],"candles",f"{time.time()-t:.0f}s, extra memory {(resource.getrusage(resource.RUSAGE_SELF).ru_maxrss-m0)//1024} MB, results {sum(map(len,w.days))/1e6:.0f} MB")
print("days over the limit:",bad)
