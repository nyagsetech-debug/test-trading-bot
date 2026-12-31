import sys,os,shutil,tempfile,time,types,json,random
D=tempfile.mkdtemp();shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","practice"),D+"/p");sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),D+"/p"]
import MetaTrader5 as mt5,news as NW,io,contextlib
R0=NW.News.refresh;NW.News.refresh=lambda s:None
import bot as B
os.environ.pop("x",None);bad=[]
def ok(name,x,info=""):
    print("PASS" if x else "FAIL",name,info); bad.append(name) if not x else None
R=random.Random(3);w=int(time.time())//60*60+7200
for s,v in mt5.S.items():
    p=v[0];C=[]
    for j in range(5000):
        q=[p]+[p:=p+R.gauss(0,v[1]*.3) for _ in range(6)];C.append([w-(5000-j-1)*60,q[0],max(q),min(q),q[-1]])
    mt5.C[s]=C
def quiet(f,*a):
    with contextlib.redirect_stdout(io.StringIO()): return f(*a)
def turn(): mt5.now[0]=int(time.time())+7200; mt5.C["XAUUSDm"][-1][4]+=.001; quiet(b.turn); json.dumps(b.state)
b=B.Bot();b.sessions=lambda early=True:["no"];mt5.bal=100000.;turn();turn()
job=lambda k,**d:(b.jobs.put((k,d)),turn())
# pairs
cat=json.loads(b.sym_json);n={x["key"]:x for x in cat}
ok("list has names, no untradable",n["x:GBPCADm"]["name"]=="GBP/CAD" and n["x:AAPL.us"]["group"]=="Shares" and n["x:AAPL.us"]["name"]=="Apple" and n["x:DE40.cash"]["name"]=="Germany 40" and "x:NOTRADE" not in n and "x:XAUUSDm" not in n)
job("set",running=True)
b.markets["gold"].setup=su=dict(g=dict(dir=1,lo=1,hi=2,mark=b.markets["gold"].i,i=0,edge=1),sweep=dict(i=0,dir=1,csd=True),at=0,dir=1,entry=4000.,stop=3999.,target=5000.,liq=False)
job("add",name="GBPCADm");ok("added, others keep setups","x:GBPCADm" in b.markets and b.markets["gold"].setup is su and b.cfg["on"]["x:GBPCADm"],b.pair_msg)
job("add",name="USDJPYm");ok("partner loaded, off",b.markets["x:USDJPYm"].pal=="x:USDCHFm" and "x:USDCHFm" in b.markets and not b.cfg["on"].get("x:USDCHFm"))
job("add",name="USDCHFm");job("drop",name="USDJPYm");ok("shared partner kept","x:USDJPYm" in b.markets and [e["added"] for e in b.state["extra"] if e["key"]=="x:USDJPYm"]==[False])
job("drop",name="USDCHFm");ok("then both go",not any("USD" in k and "x:" in k for k in b.markets))
for x in ("NOPE",None,"NOTRADE",5): job("add",name=x);ok(f"refuse {x}",b.cfg["added"]==["GBPCADm"],b.pair_msg)
job("add",name="AAPL.us");job("set",added=["EVIL"],forgot=9e9,on={"x:GBPCADm":True,"gold":True,"x:EVIL":True});ok("page cannot slip settings in",b.cfg["added"]==["GBPCADm","AAPL.us"] and b.cfg["forgot"]==0 and "x:EVIL" not in b.cfg["on"])
b.markets["gold"].setup=None
# trades through enter()
job("set",running=True,on={k:True for k in ("gold","sil","nas","eur","gbp","x:GBPCADm","x:AAPL.us")},limit=1000)
for m in b.markets.values(): m.against=lambda d,held=False:""
def enter(k,d,kind=None,**e):
    m=b.markets[k];s=b.symbols[k];p=mt5.symbol_info_tick(s).bid;A=mt5.S[s][1]*8
    u=dict(g=dict(dir=d,lo=p,hi=p,mark=m.i,i=m.i,edge=p,**({"kind":kind} if kind else {})),sweep=dict(i=m.i,dir=d,csd=True),at=m.i,dir=d,entry=p,stop=p-d*A,target=p+d*4*A,liq=False,**e)
    m.setup=u;a=len(mt5.orders);quiet(b.enter,k,m,u,s,mt5.symbol_info_tick(s),"");return [o for o in mt5.orders[a:] if o["action"]==1]
def move(s,by): mt5.C[s][-1][4]+=by;mt5.C[s][-1][2]=max(mt5.C[s][-1][2:3]+[mt5.C[s][-1][4]]);mt5.stops()
P=lambda s:next(p for p in mt5.pos.values() if p.symbol==s)
o=enter("gold",1);risk=100000*.01
ok("entered at 1% risk",len(o)==1 and abs(b.book["live"][str(P("XAUUSDm").ticket)]["risk"]-o[0]["volume"]*100*(o[0]["price"]-o[0]["sl"]))<1)
p=P("XAUUSDm");v=b.value(p);move("XAUUSDm",(150-p.profit)/v);turn();ok("no break-even at 150",p.sl==o[0]["sl"])
move("XAUUSDm",60/v);turn();ok("break-even at 200",p.sl==p.price_open,p.sl);b.wait.clear()
job("perk",id=p.ticket,key="trail",on=True);turn();ok("trailing 100 behind",abs((p.sl-p.price_open)*v-110)<8,round((p.sl-p.price_open)*v));b.wait.clear();old=p.sl
move("XAUUSDm",-50/v);turn();ok("never back",p.sl==old);turn()
gold_log=[x["text"] for x in b.markets["gold"].log];ok("log filled",any("Break-even" in x for x in gold_log) and any("Trailing stop started" in x for x in gold_log),len(gold_log))
move("XAUUSDm",-80/v);b.next_history=0;turn();h=json.loads(b.hist_json);ok("history: trailing stop hit",h and h[0]["why"]=="trailing stop hit" and h[0]["p"]>0 and h[0]["at1"] and h[0]["exit"],h[0])
# stop level and refusals
o=enter("eur",-1,be=False,trail=True);p=P("EURUSDm");ok("setup's own perks used",b.meta(p)["trail"] and not b.meta(p)["be"]);v=b.value(p)
mt5.level=200000000;move("EURUSDm",-250/v);turn();ok("broker's gap respected",p.sl==o[0]["sl"]);mt5.level=0
mt5.refuse=True;turn();turn();mt5.refuse=False;ok("refused stop told once",sum("refused to move" in c["text"] for c in b.clashes)==1 and p.sl==o[0]["sl"]);b.wait.clear();turn();ok("then moves",p.sl!=o[0]["sl"]);
job("perk",id=p.ticket,now=True);ok("Move to entry never loosens a better stop",(p.sl-p.price_open)*-1>=0,b.markets["eur"].log[0]["text"])
# collisions
enter("gbp",1);ok("opposite partner",any("usually move together" in c["text"] for c in b.clashes))
b.cfg["max"]=2;ok("max",not enter("x:GBPCADm",1) and "maximum" in b.clashes[0]["text"],b.clashes[0]["name"]);b.cfg["max"]=10
job("drop",name="GBPCADm");ok("dropped","x:GBPCADm" not in b.markets)
o=enter("x:AAPL.us",1);ok("added share trades",len(o)==1);job("drop",name="AAPL.us");ok("cannot drop while in a trade","AAPL.us" in b.cfg["added"],b.pair_msg)
own=mt5.order_send(dict(action=1,symbol="XAGUSDm",type=1,volume=.1,price=60,sl=0,tp=0,magic=0));mt5.margin=0
ok("one-position account: your own trade left alone",not enter("sil",1) and any("left alone" in c["text"] for c in b.clashes));mt5.margin=2
b.cfg["limit"]=1e9
ok("own trade other way",len(enter("sil",1))==1 and any("your own trade here goes the other way" in c["text"] for c in b.clashes))
b.started-=100;mt5.order_send(dict(action=1,symbol="USTECm",type=1,volume=.1,price=26000,sl=27000,tp=1,magic=B.MAGIC));turn();ok("second copy",any("another computer" in c["text"] for c in b.clashes))
# news
b.cfg["news"]=False;mt5.pos.clear();turn();ok("no times: stays out",not enter("gold",1) and "could not be loaded" in b.last,b.last)
ev=json.dumps([dict(title="CPI y/y",country="GBP",date=time.strftime("%Y-%m-%dT%H:%M:%S-05:00",time.gmtime(time.time()+600-5*3600)),impact="High"),dict(title="x",country="USD",date="2026-12-31T08:30:00-05:00",impact="Low")])
b.calendar.events=NW.parse(ev);b.calendar.read_at=time.time();ok("news parsed",len(b.calendar.events)==1)
ok("pound news stops pound only",not enter("gbp",1) and "CPI" in b.last and len(enter("gold",1))==1,b.last);turn();nv=b.state["newsList"];ok("shown",(not nv) or nv[0]["on"]==["gbp"],nv)
b.calendar.events=[(int(time.time())-14*60,"NFP","USD")];ok("dollar news stops all",not enter("eur",1));b.calendar.events=[(int(time.time())-16*60,"NFP","USD")];ok("after 15 min trades again",len(enter("eur",1))==1)
for junk in ("","[]","{}",'[{"a":1}]','[{"title":"x","country":"USD","date":"2026-12-31 08:30","impact":"High"}]',"<html>"):
    try: NW.parse(junk);ok("junk news "+junk[:9],False)
    except Exception: pass
b.cfg["news"]=True
# learning
mt5.pos.clear();turn()
for i in range(20): b.book["trades"][f"z{i}"]=dict(end=int(time.time()),utc=int(time.time())-50,p=-100,mk="gold",name="Gold",kind="ob",risk=100,why="stop loss hit",sym="XAUUSDm",side="Buy",lots="1",entry="1",exit="1")
b.show_book();full=enter("gold",1,"ob")[0]["volume"];mt5.pos.clear();turn();b.cfg["learn"]=True;half=enter("gold",1,"ob")[0]["volume"]
ok("half size on losers",abs(half/full-.5)<.03,(full,half));mt5.pos.clear();turn();job("forget");ok("forget",not b.lessons and abs(enter("gold",1,"ob")[0]["volume"]/full-1)<.03)
ok("history survives forget",len(b.book["trades"])>=20)
# accounts
mt5.pos.clear();turn();f1=b.book_file;mt5.acct=777;turn();ok("other account: empty history",json.loads(b.hist_json)!=None and b.book_file!=f1 and not b.running);k7=len(b.book["trades"])
mt5.acct=555;turn();ok("back: history is there",len(b.book["trades"])>=21,(k7,len(b.book["trades"])))
b2=B.Bot();b2.sessions=b.sessions;b_=b;b=b2;turn();turn();ok("restart: settings and history kept",len(b.book["trades"])>=21 and b.cfg["added"]==["AAPL.us"] and "x:AAPL.us" in b.markets and b.cfg["learn"])
mt5.LESS.add("AAPL.us");b=B.Bot();turn();ok("broker without that share",[e["key"] for e in b.state["extra"]]==["x:AAPL.us"] and "x:AAPL.us" not in b.state["sims"]);mt5.LESS.clear()
open(f1,"w").write('{"trades": 5');b=B.Bot();turn();ok("damaged history kept aside",os.path.exists(f1+".damaged") and b.state["ready"])
blob="".join(open(os.path.join(r,x),errors="ignore").read() for r,_,fs in os.walk(D+"/p") for x in fs if x.endswith((".json",".log")));ok("no password word in files","password" not in blob.lower())
# backtest result
def test(a,z,wait=30):
    b.jobs.put(("backtest",{"from":a,"to":z}));t=time.time();turn()
    while b.test["busy"] and time.time()-t<wait: turn();time.sleep(.02)
    return json.loads(b.test_result or b"null")
D0=B.london_day();prev=next(D0-B.timedelta(days=i) for i in range(1,4) if (D0-B.timedelta(days=i)).weekday()<5)
for a,z in((None,"x"),("2020-01-01","2020-01-02"),(str(D0),str(prev)),(str(D0-B.timedelta(days=93)),str(D0))): test(a,z);ok("refused days "+str(a),b.test["error"] in("Pick the days to test first.","Pick days from the past 3 months."))
# old candles still downloading: more come each time, and the bot waits for them
real=mt5.copy_rates_from_pos;calls=[0]
def slow(n,f,st,c):
    calls[0]+=1;return real(n,f,st,min(c,400+calls[0]*60) if f==1 and c>1000 else c)
mt5.copy_rates_from_pos=slow;r0=test(str(prev),str(prev),40);ok("waits for candles",bool(r0) and calls[0]>len(b.symbols),b.test["error"] or calls[0])
long=str(D0-B.timedelta(days=92));t9=time.time()
def busy(n,f,st,c):
    r=real(n,f,st,c)
    if f==1 and c>1000: s=mt5.C[n];s.append([s[-1][0]+60,*[s[-1][4]]*4])
    return r
mt5.copy_rates_from_pos=busy;test(long,str(D0),40);ok("new candles do not keep it waiting",not b.test["busy"] and time.time()-t9<35,(round(time.time()-t9),b.test["error"]))
mt5.copy_rates_from_pos=lambda n,f,st,c:None if c>3000 else real(n,f,st,c);ok("chart limit in MetaTrader 5",bool(test(str(prev),str(prev))),b.test["error"]);mt5.copy_rates_from_pos=real
test(str(prev),str(prev))
r=json.loads(b.test_result or b"null");ok("backtest",bool(r) and r["at"] and r["candles"]>0 and r["mins"]==1 and "events" in r and all("stops" in t for t in r["trades"]),b.test["error"] or (len(r["events"]),len(r["setups"]),len(r["trades"])))
print("FAILED:",bad)
