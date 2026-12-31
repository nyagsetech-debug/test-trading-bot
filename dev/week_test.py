# the past week: same rules as single days, no peeking at later prices, daily limit kept, odd history handled
import sys,os,time,json,zlib,subprocess,types
from datetime import date,timedelta
sys.argv=['x',sys.argv[1],sys.argv[2]]
import bt_test as H,backtest as N,random
B=H.B;tf=sys.argv[1];sec=B.SECONDS[tf];today=date(2026,12,30);bad=[]
def ok(n,x,i=""): print("PASS" if x else "FAIL",n,i); bad.append(n) if not x else None
def week(days=9,last=1440):
    "random prices for the week before, closed at the weekend"
    out={};n0=H.day0+H.OFF-days*86400
    for k,(p,a,v,dec,sp) in H.A0.items():
        m=[]
        for i in range(days*1440+last):
            t=n0+i*60; w=date.fromtimestamp(t-H.OFF).weekday()
            if w>4: continue
            q=[p]+[p:=p+H.R.gauss(0,a*.33) for _ in range(8)];m.append(dict(t=t,o=q[0],h=max(q),l=min(q),c=q[-1],s=max(1,round(sp*10**dec))))
        out[k]=dict(sym=k,dec=dec,value=v,point=10**-dec,step=.01,min=.01,max=1e9,level=0,spread=0,money={'USD'},m1=m,tf=H.agg(m,sec) if sec>60 else m,m15=H.agg(m,900),d1=H.agg(m,86400),w1=[],mn=[])
    return out
C=dict(be=True,beAt=2e3,trail=False,trailAt=1e4,trailGap=8e3,learn=False,news=False,newsPre=15,newsPost=15,on={k:True for k in H.A0},hours={"any":True},risk=1,limit=1500,max=3,tf=tf)
def run(D,c=C,news=None,a=date(2026,12,24),b=today):
    mk=lambda bal,car=():N.Backtest(D,B.MARKETS,c,H.OFF,B.LONDON,B.open_hours,sec,B.Bot.size,bal,lambda k,g:[],news,car)
    w=N.Days(mk,1e5);return w,w.run(a,b,today)
key=lambda r:[(x["mk"],x["t0"],x["t1"],x["entry"],x["lots"],x["p"],x["why"]) for x in r["trades"]]
D=week();t=time.time();w,r=run(D);sec1=time.time()-t;days=[json.loads(zlib.decompress(x)) for x in w.days]
ok("five trading days, today last",[d["day"] for d in r["days"]]==["Thursday 24 December","Friday 25 December","Monday 28 December","Tuesday 29 December","Wednesday 30 December"] and r["days"][-1]["today"],f"{sec1:.1f}s {[d['n'] for d in r['days']]} trades")
ok("totals add up",abs(sum(d["p"] for d in r["days"])-sum(x["p"] for x in r["trades"]))<.1 and all(d["n"]==len(e["trades"]) for d,e in zip(r["days"],days)))
ok("days in time order",r["trades"]==sorted(r["trades"],key=lambda x:x["t"]) and max(len(x) for x in w.days)<9e6,max(len(x) for x in w.days))
ok("no day breaks the daily limit",all(sum(x["p"] for x in e["trades"])>=-1500*1.12 for e in days),[d["p"] for d in r["days"]])
one=N.Backtest(D,B.MARKETS,C,H.OFF,B.LONDON,B.open_hours,sec,B.Bot.size,days[4]["start"],lambda k,g:[],None).run_day(today,today)
late=any(x["t1"]>=1440 for x in days[3]["trades"]);ok("same trades as testing that day alone",late or key(one)==key(days[4]),"carried over a trade" if late else len(one["trades"]))
cut=H.day0+H.OFF-86400;E={}
for k,d in D.items():
    m=[b if b["t"]<cut else dict(b,**{n:b[n]*(1+(b["t"]-cut)*3e-7) for n in "ohlc"}) for b in d["m1"]]
    E[k]=dict(d,m1=m,tf=H.agg(m,sec) if sec>60 else m,m15=H.agg(m,900),d1=H.agg(m,86400))
w1,_=run(E);e=[json.loads(zlib.decompress(x)) for x in w1.days];ok("later prices never change earlier days",all([z for z in key(a) if z[2]<1440]==[z for z in key(b) if z[2]<1440] for a,b in zip(days[:3],e[:3])) and key(days[3])!=key(e[3]),sum(len(d["trades"]) for d in days[:3]))
part={k:dict(d,m1=[b for b in d["m1"] if b["t"]>=H.day0+H.OFF-86400*1.5]) for k,d in D.items()}
if sec==60:
    for d in part.values(): d["tf"]=d["m1"]
w2,r2=run(part);ok("short history says so",r2["short"]=="Tuesday 29 December" and len(r2["days"])==2,len(r2["days"]))
part=dict(D,gold=dict(part["gold"]));w3,r3=run(part);ok("one chart with too little history",len(r3["days"])==5 and r3["days"][0]["left"]==["Gold"] and r3["days"][4]["left"]==[],r3["days"][0]["left"])
try: run({k:dict(d,m1=d["m1"][-60:],tf=d["m1"][-60:]) for k,d in D.items()});ok("nothing loaded",False)
except ValueError as x: ok("nothing loaded",True,x)
nw=types.SimpleNamespace(now=lambda *a:(0,"NFP","USD"));_,r4=run(D,C,nw);ok("news only used for this week",[d["n"]>0 and not d["news"] for d in r4["days"][:2]]==[True]*2 and [d["n"] for d in r4["days"][2:]]==[0]*3,[(d["n"],d["news"]) for d in r4["days"]])
big=week(30);t=time.time();w5,r5=run(big,C,None,date(2026,12,3));ok("4 weeks",len(r5["days"])==20 and not r5["short"] and r5["days"][0]["date"]=="2026-12-03",f"{time.time()-t:.0f}s {sum(d['n'] for d in r5['days'])} trades, {sum(map(len,w5.days))/1e6:.0f} MB")
w6,r6=run(big,C,None,date(2026,12,10),date(2026,12,15));ok("days in the middle",[d["date"][-2:] for d in r6["days"]]==["10","11","14","15"] and key(json.loads(zlib.decompress(w6.days[0])))==key(N.Backtest(big,B.MARKETS,C,H.OFF,B.LONDON,B.open_hours,sec,B.Bot.size,1e5,lambda k,g:[],None).run_day(date(2026,12,10),today)))
_,r7=run(big,C,None,date(2026,12,15),date(2026,12,15));ok("one day gives that day",r7["day"]=="Tuesday 15 December" and "charts" in r7)
for n,a,b in(("older than the candles",date(2026,12,3),date(2026,12,4)),("weekend",date(2026,12,26),date(2026,12,26))):
    try: run(D,C,None,a,b);ok(n,False)
    except ValueError as e: ok(n,("back to" in str(e))==(n[0]=="o"),e)
x=dict(mk="gold",dir=1,entry=100.,stop=90.,value=50.,p=-400,until=H.day0+H.OFF+3600*5)
b=N.Backtest(D,B.MARKETS,C,H.OFF,B.LONDON,B.open_hours,sec,B.Bot.size,1e5,lambda k,g:[],None,[x]);z=b.run_day(today,today);ok("no gold trade while yesterday's is open",all(q["t0"]>=300 for q in z["trades"] if q["mk"]=="gold"))
print("FAILED:",bad)
