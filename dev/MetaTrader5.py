"""Stand-in for MetaTrader 5, for testing only: moving prices, a demo account, and fills."""
import os,time,random,types,numpy as np
N=types.SimpleNamespace
for i,k in enumerate("TIMEFRAME_M1 TIMEFRAME_M5 TIMEFRAME_M15 TIMEFRAME_H1 TIMEFRAME_D1 TIMEFRAME_W1 TIMEFRAME_MN1".split()): globals()[k]=i+1
SEC={1:60,2:300,3:900,4:3600,5:86400,6:604800}
ACCOUNT_TRADE_MODE_DEMO=0;ACCOUNT_TRADE_MODE_REAL=2;SYMBOL_TRADE_MODE_FULL=4;POSITION_TYPE_BUY=0;ORDER_TYPE_BUY=0;ORDER_TYPE_SELL=1;TRADE_ACTION_DEAL=1;TRADE_ACTION_SLTP=6;ORDER_TIME_GTC=0
ORDER_FILLING_FOK=0;ORDER_FILLING_IOC=1;ORDER_FILLING_RETURN=2;TRADE_RETCODE_DONE=10009;DEAL_ENTRY_IN=0;DEAL_TYPE_BUY=0;DEAL_REASON_SL=4;DEAL_REASON_TP=5
CUT=30000;mode=0;loggedin=True;refuse=False;trade=True;orders=[];pos={};deals=[];bal=10000.0;now=[int(time.time())//60*60+7200];seq=[100]
S={"XAUUSDm":(4310,.6,100,2,.05),"XAGUSDm":(60,.014,5000,3,.0008),"USTECm":(26600,8,1,2,.4),"US500m":(6950,1.6,1,2,.1),"EURUSDm":(1.175,.00022,100000,5,.00001),"GBPUSDm":(1.345,.00027,100000,5,.00001),"US500Cash2":(1,1,1,2,1)}
X={"GBPCADm":(1.84,.0003,73000,5,.00003),"AUDUSDm":(.665,.00015,100000,5,.00001),"USDJPYm":(156.2,.03,640,3,.002),"USDCHFm":(.794,.00016,125000,5,.00001),"AAPL.us":(273,.1,10,2,.02),"DE40.cash":(24300,6,1,2,.5),"NOTRADE":(5,1,1,2,.1)}
S.update(X)
LESS=set();margin=2
R=random.Random(4);C={}
def feed(bars):
    C.update(bars)
def symbols_get(): return [_si(n) for n in S if n not in LESS]
def symbol_select(n,x): return n in S
def _si(n):
    u=n.upper();fx=u[:3].isalpha() and len(u)>=6 and u[:6].isalpha(); return N(name=n,path={"AAPL.us":"Stocks\\US\\AAPL.us","DE40.cash":"Indices\\DE40.cash"}.get(n,"Forex\\"+n),description=n+" thing",currency_base=u[:3] if fx else "USD",currency_profit=u[3:6] if fx else "EUR" if n[:2]=="DE" else "USD",trade_mode=0 if n=="NOTRADE" else 4,**vars(_s0(n)))
def symbol_info(n): return _si(n) if n in S and n not in LESS else None
level=0
def _s0(n): return N(digits=S[n][3],volume_step=.01,volume_min=.01,volume_max=50.,trade_stops_level=level,point=10**-S[n][3],filling_mode=1)
def symbol_info_tick(n):
    if n not in C: return None
    p=C[n][-1][4]; return N(bid=p,ask=p+S[n][4],time=now[0],time_msc=int(p*1e6)+now[0]*7)
def initialize(): return loggedin
def account_info(): return N(login=555,server="Test-Demo",trade_mode=mode,currency="USD",margin_mode=margin,balance=bal,equity=bal+sum(p.profit for p in positions_get()),trade_allowed=True,trade_expert=True) if loggedin else None
def terminal_info(): return N(connected=True,trade_allowed=trade)
def last_error(): return (-1,"test")
def copy_rates_from_pos(n,f,start,count):
    dt=[("time","i8"),("open","f8"),("high","f8"),("low","f8"),("close","f8"),("spread","i4")]; sp=round(S[n][4]/10**-S[n][3]) if n in S else 0
    if n not in C: return None
    if f!=1:
        w=300 if f==2 else 3600 if f==4 else 900 if f==3 else 86400 if f==5 else 604800 if f==6 else 2629800; g={}
        for x in C[n][-CUT:]:
            t=x[0]//w*w
            if t in g: q=g[t]; q[2]=max(q[2],x[2]);q[3]=min(q[3],x[3]);q[4]=x[4]
            else: g[t]=[t,*x[1:]]
        return np.array([(*g[t],sp) for t in sorted(g)][-count:],dtype=dt)
    b=C.get(n,[])[-count:]; return np.array([(*x,sp) for x in b],dtype=dt)
def order_calc_profit(t,n,v,a,b): return (b-a)*(1 if t==0 else -1)*v*S[n][2]
def positions_get():
    for p in pos.values(): p.price_current=symbol_info_tick(p.symbol).bid if p.type==0 else symbol_info_tick(p.symbol).ask; p.profit=order_calc_profit(p.type,p.symbol,p.volume,p.price_open,p.price_current)
    return tuple(pos.values())
def end(p,at,reason):
    global bal
    g=order_calc_profit(p.type,p.symbol,p.volume,p.price_open,at); bal+=g; pos.pop(p.ticket); deals.append(N(position_id=p.ticket,magic=0,entry=1,type=1-p.type,price=at,symbol=p.symbol,volume=p.volume,profit=g,commission=0.,swap=0.,fee=0.,time=now[0],reason=reason))
def stops():
    for p in list(positions_get()):
        d=1 if p.type==0 else -1
        if p.sl and (p.price_current-p.sl)*d<=0: end(p,p.sl,4)
        elif p.tp and (p.price_current-p.tp)*d>=0: end(p,p.tp,5)
def order_send(q):
    orders.append(q)
    if q['action']==6 and refuse: return N(retcode=10016,comment='Invalid stops',price=0)
    if q['action']==6:
        p=pos[q['position']]; d=1 if p.type==0 else -1; assert (q['sl']-p.sl)*d>0 and (q['sl']-p.price_current)*d<=0,'stop moved the wrong way'; p.sl=q['sl']; return N(retcode=10009,comment='ok',price=0)
    if refuse: return N(retcode=10019,comment="No money",price=0)
    if q.get("position"): end(pos[q["position"]],q["price"],0); return N(retcode=10009,comment="ok",price=q["price"])
    seq[0]+=1;t=seq[0]
    pos[t]=N(ticket=t,symbol=q["symbol"],type=q["type"],volume=q["volume"],price_open=q["price"],sl=q.get("sl",0),tp=q.get("tp",0),magic=q["magic"],swap=0.,time=now[0],profit=0.,price_current=q["price"])
    deals.append(N(position_id=t,magic=q["magic"],entry=0,type=q["type"],price=q["price"],symbol=q["symbol"],volume=q["volume"],profit=0.,commission=0.,swap=0.,fee=0.,time=now[0],reason=3)); return N(retcode=10009,comment="ok",order=t,price=q["price"])
def history_deals_get(a,b): return tuple(d for d in deals if a<=d.time<=b)

ERR=(-1,"test");acct=555;tried=[]
def last_error(): return ERR
def _in(a,p,s):
    global loggedin,acct,mode,ERR
    tried.append((a,len(p),s)); time.sleep(1)
    if p!="right pass": ERR=(-6,"Authorization failed"); return False
    loggedin=True;acct=a;mode=2 if a==999 else 0; return True
def login(a,password="",server="",timeout=0): return _in(a,password,server)
def initialize(login=None,password="",server="",timeout=0): return loggedin if login is None else _in(login,password,server)
_ti=terminal_info
def terminal_info(): return _ti() if loggedin else None
_ai=account_info
def account_info():
    x=_ai()
    if x: x.login=acct
    return x
