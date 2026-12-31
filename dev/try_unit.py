import sys,os,shutil,tempfile,time,types
D=tempfile.mkdtemp();shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","practice"),D+"/p");sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),D+"/p"]
import MetaTrader5 as mt5,bot as B
t=int(time.time())//60*60+7200
for s in mt5.S: mt5.C[s]=[[t-(400-j)*60]+[mt5.S[s][0]]*1+[mt5.S[s][0]+mt5.S[s][1],mt5.S[s][0]-mt5.S[s][1],mt5.S[s][0]] for j in range(401)]
b=B.Bot();b.turn();b.watch("")
def nudge():
    for s in mt5.S: mt5.C[s][-1][4]+=mt5.S[s][1]*.01
    mt5.now[0]=int(time.time())+7200;b.turn()
nudge()
O=mt5.order_send;T=mt5.terminal_info;A=mt5.account_info
def go(name): b.jobs.put(("try",{}));n=len(mt5.orders);b.turn();print(name,"|",b.trial["ok"],b.trial["text"],"| orders",len(mt5.orders)-n,"left open",len(mt5.pos),"counted as bot trades",len(b.closed))
go("normal")
def f(q):
    if q.get("type_filling")==0: mt5.orders.append(q); return types.SimpleNamespace(retcode=10030,comment="Unsupported filling mode",price=0)
    return O(q)
mt5.order_send=f;go("filling refused first");mt5.order_send=O
mt5.refuse=True;go("no money");mt5.refuse=False
mt5.trade=False;go("algo off");mt5.trade=True
mt5.terminal_info=lambda:types.SimpleNamespace(connected=True,trade_allowed=True,tradeapi_disabled=True);go("api blocked");mt5.terminal_info=T
def inv():
    x=A();x.trade_allowed=False;return x
mt5.account_info=inv;go("investor password");mt5.account_info=A
mt5.bal=20.;b.next_small=0;b.turn();print("too small at 20:",b.state["small"]);print(open(D+"/p/trades.log").read()[-300:])
