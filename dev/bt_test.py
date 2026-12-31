import os
import sys,random,types,json,time,contextlib,io
sys.dont_write_bytecode=True; sys.path[:0]=['.',os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','practice')]
import bot as B, backtest as T; from zoneinfo import ZoneInfo; from datetime import date
tf,seed=sys.argv[1],int(sys.argv[2]); R=random.Random(seed); OFF=7200; day0=1798588800  # Wed 30 Dec 2026 00:00 London
A0={"gold":(4310,.6,100,2,.05),"sil":(60,.014,5000,3,.0008),"nas":(26600,8,1,2,.4),"spx":(6950,1.6,1,2,.1),"eur":(1.175,.00022,100000,5,.00001),"gbp":(1.345,.00027,100000,5,.00001)}
SP=float(sys.argv[3]) if len(sys.argv)>3 else 1
def agg(m,w):
    g={}
    for b in m:
        q=g.setdefault(b['t']//w*w,dict(b,t=b['t']//w*w)); q['h']=max(q['h'],b['h']);q['l']=min(q['l'],b['l']);q['c']=b['c']
    return list(g.values())
def make():
    D={}
    n0=day0+OFF-(2880 if tf!='1h' else 60*24*20)*60
    for k,(p,a,v,dec,sp) in A0.items():
        m=[]
        for i in range((day0+OFF+86400-n0)//60):
            w=[p]+[p:=p+R.gauss(0,a*.29) for _ in range(12)]; m.append(dict(t=n0+i*60,o=w[0],h=max(w),l=min(w),c=w[-1],s=max(1,round(sp*SP*10**dec)) if SP else 0))
        s=B.SECONDS[tf]
        D[k]=dict(sym=k,dec=dec,value=v,point=10**-dec,step=.0001,min=.0001,max=1e9,level=0,spread=0,money={'USD'},m1=m,tf=agg(m,s) if s>60 else m,m15=agg(m,900),d1=agg(m,86400),w1=[],mn=[])
    return D
def run(D,which='today',today=date(2026,12,30)):
    c=dict(be=True,beAt=2e4,trail='trail' in sys.argv,trailAt=1e4,trailGap=8e3,learn=False,news=True,newsPre=15,newsPost=15,on={k:True for k in A0},hours={"any":True},risk=1,limit=1e12,max=10,tf=tf); b=T.Backtest(D,B.MARKETS,c,OFF,B.LONDON,B.open_hours,B.SECONDS[tf],B.Bot.size,1e6)
    return b.run_day(today,today)
if __name__=='__main__':
    t0=time.time(); res=[];peek=0;runs=0;why={}
    while time.time()-t0<30:
        D=make(); r=run(D); runs+=1
        for x in r['trades']:
            if 1: res.append((x['exit']-x['entry'])*x['dir']/abs(x['entry']-x['stop'])); why[x['why']]=why.get(x['why'],0)+1
        cut=day0+OFF+R.randrange(200,1300)*60; E={k:dict(d,**{n:[b for b in d[n] if b['t']<cut] for n in('m1','tf','m15')}) for k,d in D.items()}
        e=run(E); f=lambda q:[(x['t0'],x['mk'],round(x['entry'],6),round(x['target'],6)) for x in q['trades'] if x['t0']<(cut-day0-OFF)//60-1]
        peek+=f(e)!=f(r)
    m=sum(res)/len(res);sd=(sum((x-m)**2 for x in res)/len(res))**.5
    print(tf,'days',runs,'trades',len(res),'average %.3f +- %.3f risk units'%(m,sd/len(res)**.5),'days where later prices changed earlier trades:',peek,why)
