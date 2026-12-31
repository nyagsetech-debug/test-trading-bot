# Trade study in the bot: python3 study_test.py
import sys,json,os,time,random
sys.argv=['live_test.py','stopped'];src=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'live_test.py')).read()
exec(src[:src.index("out=io.StringIO()")])
B.AI=True  # off in later versions
import study as S
from datetime import timedelta
bad=[]
def ok(n,x,i=""):
    print("PASS" if x else "FAIL",n,i); bad.append(n) if not x else None
R=random.Random(5)
def make(n,p,**kw): return [dict(dict(t=i*600+R.random(),r=2.5 if R.random()<p(i) else -1,kind="ob",mk="gold",name="Gold",at="lo",gap="low",dir="buy"),**{k:v(i) for k,v in kw.items()}) for i in range(n)]
T=make(400,lambda i:.12 if i%2 else .45,kind=lambda i:"gap" if i%2 else "bpr")
f=S.learn(T);row={r["key"]:r for r in f["rows"]}
ok("finds the planted winner and loser",row["bpr"]["side"]==1 and row["bpr"]["held"] and row["gap"]["side"]==-1 and row["gap"]["held"])
ok("weak names the loser only",S.weak(f,dict(kind="gap"))==["Plain gaps"] and S.weak(f,dict(kind="bpr"))==[])
ok("skipping helps on unseen trades",f["kept"]["avg"]>f["late"]["avg"])
flip=S.learn([dict(t,r=1 if i>=280 and i%2 else t["r"]) for i,t in enumerate(T)])
ok("a loser that did not repeat is not acted on",S.weak(flip,dict(kind="gap"))==[])
ok("few trades judge nothing",not any(r["side"] for r in S.learn(T[:25])["rows"])); ok("no trades",S.learn([])["all"]["n"]==0 and S.learn(T[:1])["all"]["n"]==1)
noise=sum(bool(r["side"]<0 and r["held"]) for k in range(60) for r in S.learn(make(400,lambda i:.2857,kind=lambda i:R.choice(["ob","gap","bpr","flip"]),at=lambda i:R.choice(["lo","no","lc","nc"]),dir=lambda i:R.choice(["buy","sell"])))["rows"])
ok("coin flips are rarely called losers",noise<60*10*.05,f"{noise} of 600 groups")
# in the bot
quiet=lambda f,*a:contextlib.redirect_stdout(io.StringIO()).__enter__() and f(*a)
def turn():
    with contextlib.redirect_stdout(io.StringIO()): b.turn(); json.dumps(b.state)
b.jobs.put(("set",{"study":"skip"}));mt5.now[0]=clock[0]+7200;turn();ok("choice is saved",json.load(open(B.SETTINGS))["study"]=="skip" and b.state["study"]=="skip")
b.jobs.put(("set",{"study":"double"}));turn();ok("unknown choice refused",b.cfg["study"]=="skip"); ok("state carries the findings",b.state["ai"] and b.state["found"]["all"]["n"]==0)
day=lambda n:(B.london_day()-timedelta(days=n)).isoformat()
tr=lambda i,p:dict(open=False,r0=100,t0=490+i,p=p,kind="gap",mk="gold",name="Gold",gap=.05,dir=1)
b.jobs.put(("study",dict(tf="1m",days=[(day(k),dict(trades=[tr(i,-100) for i in range(5)])) for k in range(1,21)])));turn()
ok("backtest trades are learned",b.found["tests"]==100 and b.found["mine"]==0,b.found["all"])
ok("trade hours worked out",{t["at"] for t in b.tested["trades"]}<={"lo",""} and any(t["at"]=="lo" for t in b.tested["trades"]))
b.jobs.put(("study",dict(tf="1m",days=[(day(1),dict(trades=[tr(0,250)]))])));turn();ok("testing a day again replaces it",b.found["tests"]==96)
b2=B.Bot();ok("remembered after a restart",len(b2.tested["trades"])==96 and b2.cfg["study"]=="skip")
b.jobs.put(("study",dict(tf="5m",days=[(day(1),dict(trades=[tr(0,250)]))])));turn();ok("another candle size starts over",b.found["tests"]==1)
open(B.STUDY_FILE,"w").write('{"tf":"1m","trades":[{"x":1}]}')
with contextlib.redirect_stdout(io.StringIO()): b3=B.Bot()
ok("damaged file does not stop the bot",b3.tested["trades"]==[])
print("FAILED:",bad)
