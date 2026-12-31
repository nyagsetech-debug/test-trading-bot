const {chromium}=require('playwright'),fs=require('fs');
let h=fs.readFileSync(__dirname+'/../dashboard-source/Main.dc.html','utf8');
const css=/<style>([\s\S]*?)<\/style>/.exec(h)[1],tpl=/<\/helmet>([\s\S]*)<\/x-dc>/.exec(h)[1],js=/data-dc-script[^>]*>([\s\S]*?)<\/script>/.exec(h)[1];
const page0=`<!doctype html><meta name=viewport content="width=device-width"><style>${css}</style><div id=app></div><script>
class DCLogic{constructor(p){this.props=p}setState(u){Object.assign(this.state,typeof u=='function'?u(this.state):u);window.draw&&draw()}}
${js}
const T=new DOMParser().parseFromString(${JSON.stringify(tpl)}.replace(/<\\/script/g,''),'text/html').body;
const get=(p,s)=>p==='true'?true:p==='false'?false:p.split('.').reduce((o,k)=>o==null?o:o[k],s);
function rn(n,s,out){if(n.nodeType===3){out.append(n.data.replace(/{{\\s*(.*?)\\s*}}/g,(_,p)=>get(p,s)));return}if(n.nodeType!==1)return;const t=n.localName;
if(t==='sc-for'){for(const x of get(n.getAttribute('list').slice(2,-2).trim(),s)||[])for(const c of n.childNodes)rn(c,{...s,[n.getAttribute('as')]:x},out);return}
if(t==='sc-if'){if(get(n.getAttribute('value').slice(2,-2).trim(),s))for(const c of n.childNodes)rn(c,s,out);return}
const e=document.createElementNS(n.namespaceURI,t);for(const a of n.attributes){const m=/^{{\\s*(.*?)\\s*}}$/.exec(a.value);if(/^on/.test(a.name)&&m){e[a.name==='onchange'?'oninput':a.name]=get(m[1],s);continue}e.setAttribute(a.name,a.value.replace(/{{\\s*(.*?)\\s*}}/g,(_,p)=>get(p,s)))}
for(const c of n.childNodes)rn(c,s,e);out.append(e)}
const C=new Component({});window.draw=()=>{const f=document.createElement('div');const v=C.renderVals();for(const c of T.childNodes)rn(c,v,f);const w=document.activeElement&&document.activeElement.localName==='input'&&document.activeElement.getAttribute('aria-label');app.replaceChildren(f);if(w){const n=[...app.querySelectorAll('input')].find(i=>i.getAttribute('aria-label')===w);n&&(n.focus(),n.setSelectionRange(99,99))}};draw();window.C=C;for(let q=0;q<4;q++)C.size();
<\/script>`;
(async()=>{const b=await chromium.launch();await Promise.all([['d',1280,800],['p',390,844]].map(async([k,w,hh])=>{const p=await b.newPage({viewport:{width:w,height:hh}});p.setDefaultTimeout(6000);p.on('pageerror',e=>console.log('ERR',e.message));await p.setContent(page0);
const ov=()=>p.evaluate(()=>document.documentElement.scrollWidth-innerWidth);const hit=(t)=>p.evaluate((t)=>[...document.querySelectorAll('button')].find(b=>b.textContent.trim()===t).click(),t);

await p.evaluate(()=>C.setState({playing:false}));const fit=()=>p.evaluate(()=>{for(let q=0;q<4;q++)C.size();const e=document.querySelector('.home');return e?e.scrollHeight-e.clientHeight:''});
await fit();await p.screenshot({path:k+'P0.png'});
console.log(k,'ghosts',await p.evaluate(()=>{const v=C.renderVals(),g=v.ghosts,c=v.candles;return JSON.stringify([g.length,c.length,Math.round(Math.max(...g.map(x=>x.x+x.w))),g[0].x>c[c.length-1].x+c[0].w,v.readout])}),'fit',await fit());
await hit('Projection on');console.log(k,'off',await p.evaluate(()=>C.renderVals().ghosts.length));await hit('Projection off');
await hit('Charts');await hit('Add any pair');await p.screenshot({path:k+'P1.png'});
const add=(l)=>p.evaluate((l)=>{const b=[...document.querySelectorAll('button')].find(b=>b.getAttribute('aria-label')===l);if(!b)throw Error('no '+l);b.click()},l);
await add('Add USD/JPY');await hit('Add any pair');await add('Add Platinum');await hit('Add any pair');await add('Add Bitcoin');console.log(k,await p.evaluate(()=>C.state.addMsg+' '+C.renderVals().pickText),'overflow',await ov());await p.screenshot({path:k+'P2.png',fullPage:k=='p'});
const r=await p.evaluate(()=>{const d=window.draw;window.draw=null;const o={};const sync=()=>{const g=C.sims.gold;return Object.values(C.sims).every(m=>m.i===g.i&&m.path.length===g.path.length)};o.sync=sync();for(let n=0;n<7;n++)C.tick();C.addPair('gbpjpy');C.addPair('uk');C.addPair('eth');C.addPair('chf');o.syncMid=sync();o.len=Object.values(C.sims).map(m=>m.c.length).join();C.setState({on:Object.fromEntries(C.state.added.map(x=>[x,true])),limit:1000,max:10,hours:{any:true},learn:true});const seen={};let nan=0;for(let n=0;n<25000;n++){C.tick();for(const t of C.state.open)seen[t.mk]=seen[t.mk]||t.size;if(n%2000===0){C.setState({view:C.state.added[n/2000%C.state.added.length]});if(/NaN|Infinity|undefined/.test(JSON.stringify(C.renderVals())))nan++}}o.sync2=sync();o.traded=seen;o.nan=nan;o.groups=C.renderVals().groups.map(g=>g.name+':'+g.markets.map(m=>m.name).join('/'));
const t=C.state.open[0]||null;if(t){C.dropPair(t.mk);o.blocked=C.state.added.includes(t.mk)&&C.state.addMsg}for(const x of [...C.state.added])if(!C.state.open.some(t=>t.mk===x)&&x!=='jpy'){C.dropPair(x)}o.left=C.state.added.join();C.renderVals().frames[1].pick();o.sync5m=sync();o.keep=C.state.added.join();C.renderVals();C.setState({view:'nas',on:{gold:true,nas:true,jpy:true}});window.draw=d;draw();return o});console.log(k,JSON.stringify(r));
await hit('Dashboard');console.log(k,'fit with more pairs',await fit());await p.screenshot({path:k+'P3.png'});
await hit('Backtest');await hit('Test today');await p.waitForFunction(()=>C.state.bt&&!C.state.bt.busy,{timeout:20000});await p.waitForTimeout(100);console.log(k,'backtest charts',await p.evaluate(()=>Object.keys(C.state.bt.charts).join()+' scroll '+(document.querySelector('.pane').scrollHeight-document.querySelector('.pane').clientHeight)),'overflow',await ov());await p.screenshot({path:k+'P4.png'});}));await b.close()})()