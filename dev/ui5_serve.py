# real bot + real web server, stand-in prices moving
import sys,os,json,time,shutil,tempfile,threading
D=tempfile.mkdtemp();shutil.copytree(os.path.join(os.path.dirname(os.path.abspath(__file__)),"..","practice"),D+"/p");sys.path[:0]=[os.path.dirname(os.path.abspath(__file__)),D+"/p"]
import MetaTrader5 as mt5, news as NW
NW.News.refresh=lambda s:None
import bot as B
J=json.load(open("dump-1m.json"));K={"gold":"XAUUSDm","sil":"XAGUSDm","nas":"USTECm","spx":"US500m","eur":"EURUSDm","gbp":"GBPUSDm"}
w=int(time.time())//60*60+7200;mt5.now[0]=int(time.time())+7200
for k,s in K.items():
    cs=J["start"][k]["c"]; mt5.C[s]=[[w+(j-len(cs)+1)*60,b["o"],b["h"],b["l"],b["c"]] for j,b in enumerate(cs)]
mt5.mode=2 if os.environ.get('REAL') else 0;mt5.loggedin=True;mt5.bal=100000.
import random;R=random.Random(2)
for s in mt5.X:
    p=mt5.S[s][0];C=mt5.C[s]=[]
    for j in range(420): q=[p]+[p:=p+R.gauss(0,mt5.S[s][1]*.3) for _ in range(6)];C.append([w-(419-j)*60,q[0],max(q),min(q),q[-1]])
for s in list(mt5.S):
    C=mt5.C.get(s)
    if not C: continue
    p=C[0][1];old=[];t=C[0][0]
    for j in range(int(os.environ.get('BARS',3200))):
        q=[p]+[p:=p+R.gauss(0,mt5.S[s][1]*.3) for _ in range(6)];t-=60;old.insert(0,[t,q[-1],max(q),min(q),q[0]])
    C[:0]=old
B.PORT=int(os.environ.get('P',8765))
b=B.Bot();b.sessions=lambda early=True:["no"];srv=B.server(b);threading.Thread(target=srv.serve_forever,daemon=True).start();t0=time.time()
b.calendar.events=[(int(time.time())+3600,'CPI y/y','GBP')];b.calendar.read_at=9e18;b.calendar.ok=lambda:True
def drive():
    n=0
    while time.time()-t0<50:
        el=time.time()-t0
        if el>4: mt5.loggedin=True
        if el>3 and n<1500:
            st=J["steps"][n];n+=1;t=mt5.C["XAUUSDm"][-1][0]+60;mt5.now[0]=t
            for k,s in K.items(): x=st[k]["b"];mt5.C[s].append([t,x["o"],x["h"],x["l"],x["c"]])
            for s in mt5.X: p=mt5.C[s][-1][4];q=[p]+[p:=p+R.gauss(0,mt5.S[s][1]*.3) for _ in range(6)];mt5.C[s].append([t,q[0],max(q),min(q),q[-1]])
            mt5.stops()
        time.sleep(.35)
    os._exit(0)
threading.Thread(target=drive,daemon=True).start()
B.time=type("T",(),dict(time=staticmethod(lambda:mt5.now[0]-7200),monotonic=time.monotonic,sleep=lambda s:time.sleep(min(s,.05))))
b.loop()
