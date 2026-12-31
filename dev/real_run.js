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
const L=(...a)=>console.log(k,...a),btn=t=>p.locator('button',{hasText:t}).first(),shot=n=>p.screenshot({path:'M'+k+n+'.png'}),st=()=>p.evaluate(()=>JSON.stringify({money:C.state.money,run:C.state.running,ask:C.state.ask,open:C.state.open.length,closed:C.state.closed.length,feed:C.renderVals().feed,eq:C.renderVals().equity,last:C.state.last})),ov=()=>p.evaluate(()=>{const q=document.querySelector('.pane');return [document.documentElement.scrollWidth-innerWidth,q.scrollWidth-q.clientWidth].join()});
await p.evaluate(()=>C.setState({playing:false,on:{gold:true,sil:true,nas:true,spx:true,eur:true,gbp:true},hours:{any:true},limit:1000}));
L('demo',await st());await btn('Real money').click();await shot(1);L('overflow',await ov());
await btn('Allow and start').click({force:true});L('no tick, stays off',await st());
await p.locator('[role=checkbox]').click();await btn('Allow and start').click();L('allowed',await st());
const run=(f,n)=>p.evaluate(([f,n])=>{const d=window.draw;window.draw=null;const g=new Function('return '+f);let i=0;for(;i<n;i++){C.tick();if(g())break}window.draw=d;draw();return i},[f,n]);
L('until asked',await run('C.renderVals().mWait.length>0',20000));await shot(2);L('overflow',await ov());
L('never enters without OK',await p.evaluate(()=>{const d=window.draw;window.draw=null;let bad=0;for(let i=0;i<15000;i++){C.tick();if(C.state.open.length)bad++}window.draw=d;draw();return bad}),await st());
await run('C.renderVals().mWait.length>0',20000);await p.locator('button[aria-label^="Skip the"]').first().dispatchEvent('click');L('skipped',await p.evaluate(()=>Object.values(C.sims).flatMap(m=>m.log||[]).some(x=>/you said no/.test(x.text))));
let got=0;for(let q=0;q<60&&!got;q++){await run('C.renderVals().mWait.length>0||C.state.open.length>0',20000);const b=p.locator('button[aria-label^="Allow the"]');while(await b.count())await b.first().dispatchEvent('click');await run('C.state.open.length>0||!Object.values(C.sims).some(m=>m.setup&&m.setup.ok)',4000);got=await p.evaluate(()=>C.state.open.length)}
L('allowed one enters',got,await st());await shot(3);
await btn('Stop bot').dispatchEvent('click');L('stopped',await st());await btn('Start bot').dispatchEvent('click');L('asks again',await p.evaluate(()=>[C.state.tab,C.state.running].join()));
await p.locator('[role=radio]').nth(1).dispatchEvent('click');await p.locator('[role=checkbox]').dispatchEvent('click');await btn('Allow and start').dispatchEvent('click');L('once: no cards',await p.evaluate(()=>{let c=0,d=window.draw,o=C.state.closed.length;window.draw=null;for(let i=0;i<15000;i++){C.tick();if(i%50==0)c+=C.renderVals().mWait.length}window.draw=d;draw();return [c,C.state.closed.length-o,C.state.open.length].join()}));
await btn('Practice').dispatchEvent('click');L('practice again',await st());await btn('Start bot').dispatchEvent('click');L('demo starts straight away',await p.evaluate(()=>[C.state.running,C.state.money,C.state.tab].join()));
for(const t of ['Charts','Strategy','Bot perks','Trade history','Backtest','Settings'])await p.locator('nav button',{hasText:t}).dispatchEvent('click');L('NaN',await p.evaluate(()=>/NaN|undefined/.test(document.body.innerText)));
await p.close()}));await b.close()})()
