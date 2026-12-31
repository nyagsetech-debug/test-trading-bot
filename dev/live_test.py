import sys,json,os,time,shutil,tempfile
D=tempfile.mkdtemp();shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","practice"),D+"/p");sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),D+"/p"]
import MetaTrader5 as mt5, news as NW
NW.News.refresh=lambda s:None
import bot as B, io, contextlib
case=sys.argv[1]
J=json.load(open(f"dump-1m.json"));K={"gold":"XAUUSDm","sil":"XAGUSDm","nas":"USTECm","spx":"US500m","eur":"EURUSDm","gbp":"GBPUSDm"}
real=time.time
if case=="fair":  # coin-flip prices: average result must come out near zero
    import random; R=random.Random(int(sys.argv[2])); A0={"gold":.6,"sil":.014,"nas":8,"spx":1.6,"eur":.00022,"gbp":.00027}; mt5.S={k:v[:4]+(0,) for k,v in mt5.S.items()}; W=[]
    last={k:J["start"][k]["c"][-1]["c"] for k in K}
    for n in range(1500):
        d={}
        for k in K:
            w=[last[k]]
            for _ in range(8): w.append(w[-1]+R.gauss(0,A0[k]*.33))
            last[k]=w[-1]; d[k]={"b":dict(o=w[0],h=max(w),l=min(w),c=w[-1]),"w":w[1:]}
        W.append(d)
    J["steps"]=W
base=1798700400//60*60-480*60  # a weekday
clock=[base];B.time=type("T",(),dict(time=staticmethod(lambda:clock[0]),monotonic=time.monotonic,sleep=lambda s:None))
def bar(t,b): return [t,b["o"],b["h"],b["l"],b["c"]]
n0=300
for k,s in K.items(): 
    cs=J["start"][k]["c"]; mt5.C[s]=[bar(base+7200+(j-len(cs)+1)*60,b) for j,b in enumerate(cs)]
b=B.Bot();b.sessions=lambda early=True:["no"]
b.cfg.update(on={k:True for k in K},limit=1000,max=3)
if case=="compare": b.cfg.update(limit=1e9,max=10); b.sessions=lambda early=True:["any"]; b.cfg["hours"]={"any":True}; ENT=[]; _e=B.Bot.enter
if case=="fair": b.cfg.update(limit=1e9,max=10)
# real money: real = no permission, real-once, real-ask (asks, never answered), real-yes, real-no, real-stop, real-wrong (bad permissions), real-swap (another real account appears)
if case.startswith("real"): mt5.mode=2
perm=lambda **x:b.jobs.put(("real",dict(dict(login=555,ask="once",sure=True),**x)));after=None
news=lambda:sum(not o.get("position") for o in mt5.orders)
if case=="algo": mt5.trade=False
if case=="missing": del mt5.S["US500m"]; K.pop("spx")
if case=="refuse": mt5.refuse=True
out=io.StringIO();bad=[];fail="";peak=0
import collections
LOGS=collections.Counter();MISS=[]
import strategy as ST
_say=ST.Market.say
def say(self,t,*a):
    LOGS[''.join('#' if ch.isdigit() else ch for ch in t)[:80]]+=1
    if 'moved away' in t or 'straight past' in t: MISS.append(((int(clock[0])-1798675200)//60,self.key,t[-60:]))
    return _say(self,t,*a)
ST.Market.say=say
if case in("study-skip","study-half","study-show"):
    B.AI=True;b.cfg["study"]=case[6:];b.learn=lambda:None;b.found=dict(b.found,mine=0,tests=0,rows=[dict(by="dir",key="sell",name="Sells",side=-1,held=True,all=0,old=0,late=0)])
def turn():
    global fail
    try: b.turn(); json.dumps(b.state)
    except RuntimeError as e: fail=str(e); b.running=False
with contextlib.redirect_stdout(out):
    mt5.now[0]=base+7200;turn()
    if case!="stopped": b.jobs.put(("set",{"running":True}))
    if case in("real-once","real-stop","real-swap"): perm()
    if case in("real-ask","real-yes","real-no"): perm(ask="each")
    if case=="real-wrong": perm(sure=1);perm(sure=None);perm(login=556);perm(login="555");perm(ask="x");perm(ask=None)
    t0=real()
    for n,st in enumerate(J["steps"][:1500]):
        if real()-t0>30: break
        clock[0]=base+(n+1)*60; bars={k:st[k]["b"] for k in K}
        path=[("o","l","h","c") if x["c"]>=x["o"] else ("o","h","l","c") for x in bars.values()]
        for q in range(8 if case=='fair' else 4):
            clock[0]+=6; mt5.now[0]=clock[0]+7200
            for (k,x),p in zip(bars.items(),path):
                pr=st[k]['w'][q] if case=='fair' else x[p[q]];c=mt5.C[K[k]]
                if q==0: c.append([base+7200+(n+1)*60,pr,pr,pr,pr])
                else: c[-1][2]=max(c[-1][2],pr);c[-1][3]=min(c[-1][3],pr);c[-1][4]=pr
            mt5.stops();before=len(mt5.orders);turn()
            if case in("real-yes","real-no","real-bad"):
                for k,m in b.markets.items():
                    if m.setup and not m.setup.get("ok"):
                        b.jobs.put(("allow",dict(mk=k,terms=[1,2,3,4],ok=True)));b.jobs.put(("allow",json.loads(json.dumps(dict(mk=k,terms=b.terms(m.setup),ok=case=="real-yes")))))
            if case=="real-stop" and after is None and news()>=3: b.jobs.put(("set",{"running":False}));b.jobs.put(("set",{"running":True}));after=news()
            if case=="real-swap" and after is None and news()>=3: _a=mt5.account_info;mt5.account_info=lambda:B.mt5.N(**dict(vars(_a()),login=777));after=news()
            peak=max(peak,len(mt5.pos))
            sy=[p.symbol for p in mt5.pos.values()]
            if len(sy)!=len(set(sy)): bad.append("two in one market")
            for o in mt5.orders[before:]:
                if o.get("position"): continue
                d=1 if o["type"]==0 else -1;risk=-mt5.order_calc_profit(o["type"],o["symbol"],o["volume"],o["price"],o["sl"])
                if not 0<risk<=mt5.bal*b.cfg['risk']/100+0.02: bad.append(f"risk {risk}")
                if (o["tp"]-o["price"])*d<=0: bad.append("target wrong side")
        if case=="switch" and len(mt5.orders)>=3 and mt5.mode==0: mt5.mode=2; at=len(mt5.orders)
        if case=="switch" and mt5.mode: b.jobs.put(("set",{"running":True}))
        if case=="close" and mt5.pos: b.jobs.put(("close",{"ids":list(mt5.pos)}))
        if case=="tf" and n%40==0: b.jobs.put(("set",{"tf":["5m","1m"][n//40%2],"risk":9999,"max":"x"}))
    if case=="loss": pass
day={}
for d in mt5.deals:
    if d.entry: day[d.time//86400]=day.get(d.time//86400,0)+d.profit
ent=[o for o in mt5.orders if not o.get("position")]; mv=[o['position'] for o in mt5.orders if o['action']==6]; print(case,'stops moved',len(mv),'repeats',len(mv)-len(set(mv)))
S=b.state
print(f"{case:8} candles {n+1} orders {len(ent)} closed {sum(d.entry for d in mt5.deals)} most open {peak} worst day {min(day.values(),default=0):.0f} problems {bad[:3]} msg: {fail or S.get('why')} risk {b.cfg['risk']} ready {S['ready']}")
if case=="normal": print({w:sum(1 for d in mt5.deals if d.entry and d.reason==r) for w,r in(("stop",4),("target",5))},"bot says",[ (c['sym'],c['p'],c['why']) for c in b.closed[:3]],"days",b.days[-2:],"markets",list(b.symbols.values()))

if len(sys.argv)>2:
    for k,v in LOGS.most_common(): 
        if any(w in k for w in ('Cancel','drop','enter','refus','Holding')): print(v,k)
    print("offset",b.offset,"running",b.running,"on",b.is_on("gold"),"tick age",b.ticks.get("gold"),"keys",b.markets["gold"].keys[:4])

if case=="switch": 
    later=mt5.orders[at:];new=[o for o in later if not o.get("position")]
    print("PASS" if not new else "FAIL","new trades after the switch to a real account:",len(new),"stop moves:",sum(o["action"]==6 for o in later),"closes:",sum(o["action"]==1 and bool(o.get("position")) for o in later))
if case=="missing": print("markets",list(b.symbols))

if case=="fair":
    risk={}; 
    for o,d in zip(ent,[d for d in mt5.deals if d.entry==0]): risk[d.position_id]=-mt5.order_calc_profit(o["type"],o["symbol"],o["volume"],o["price"],o["sl"])
    r=[d.profit/risk[d.position_id] for d in mt5.deals if d.entry]; m=sum(r)/len(r); sd=(sum((x-m)**2 for x in r)/len(r))**.5
    print("trades",len(r),"average result in risk units %.2f +- %.2f"%(m,sd/len(r)**.5),"targets",sum(x>1.5 for x in r),"at entry",sum(abs(x)<.3 for x in r),"stopped",sum(x<-.7 for x in r))

if case=="compare":
    out2=io.StringIO(); d0=str(B.london_day());b.jobs.put(("backtest",{"from":d0,"to":d0}))
    with contextlib.redirect_stdout(out2): turn()
    t1=real()
    done=list(mt5.deals)
    while b.test["busy"] and real()-t1<25:
        with contextlib.redirect_stdout(out2): turn()
        time.sleep(.05)
    r=json.loads(b.test_result or "null"); print("took",round(real()-t1,1),"s",b.test["error"],out2.getvalue()[-300:])
    mid=1798675200; name={v:k for k,v in K.items()}
    live={((d.time-7200-mid)//60,name[d.symbol],1 if d.type==0 else -1) for d in done if d.entry==0}; test={(x["t0"],x["mk"],x["dir"]) for x in r["trades"]}
    last=(clock[0]-mid)//60; live={x for x in live if 180<=x[0]<1440}; test={x for x in test if 180<=x[0]<1440}
    print(r["day"],"until",r["until"],"live",len(live),"backtest",len(test),"same",len(live&test)); print("only live",sorted(live-test)[:12]); print("only test",sorted(test-live)[:12],"of those, live refused for speed:",sum(any(m[1]==x[1] and abs(m[0]-x[0])<=1 for m in MISS) for x in test-live)); print(r["seen"],r["why"],"bytes",len(b.test_result)); print(r["trades"][0])

if case.startswith("real"):
    want={"real":0,"real-ask":0,"real-no":0,"real-wrong":0}.get(case)
    good=news()==want if want is not None else news()==after if after is not None else news()>5
    print("PASS" if good else "FAIL",case,"new trades",news(),"after the change",None if after is None else news()-after,"running",b.running,"skipped for no answer",sum(v for k,v in LOGS.items() if "before you allowed" in k),"said no",sum(v for k,v in LOGS.items() if "you said no" in k))
    n=len(mt5.orders);b.jobs.put(("try",{}));turn();print("PASS" if len(mt5.orders)==n else "FAIL","no test trade with real money:",b.trial["text"])
    print("PASS" if not any("ask" in open(f).read() or "allow" in open(f).read() for f in [D+"/p/settings.json"] if os.path.exists(f)) else "FAIL","permission is not saved")

if case.startswith("study"):
    new=[o for o in mt5.orders if not o.get("position")];risk=lambda o:-mt5.order_calc_profit(o["type"],o["symbol"],o["volume"],o["price"],o["sl"])
    buys=[risk(o) for o in new if o["type"]==0];sells=[risk(o) for o in new if o["type"]==1];top=lambda x:round(max(x,default=0))
    good={"study-skip":not sells and buys,"study-half":sells and top(sells)<=52 and top(buys)>85,"study-show":sells and top(sells)>85}[case]
    t=[x for x in b.book["trades"].values()]
    print("PASS" if good else "FAIL",case,"buys",len(buys),"most risk",top(buys),"sells",len(sells),"most risk",top(sells),"| saved with time and spread:",sum(x.get("at") is not None and x.get("gap") in("low","mid","high") and bool(x.get("in")) for x in t),"of",len(t))
