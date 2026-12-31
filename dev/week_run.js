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
await p.evaluate(()=>C.setState({playing:false,tab:'back',hours:{any:true}}));const at=Date.now();let done=[];await btn('4 weeks').click();await btn('Start backtest').click();
for(;;){const x=await p.evaluate(()=>[C.state.bt&&C.state.bt.done,!!C.state.wk]);if(x[1])break;if(x[0]!=null)done.push(x[0]);if(Date.now()-at>45000)throw 'slow';await p.waitForTimeout(300)}
L('week',(Date.now()-at)/1000+'s','progress only up',done.every((x,i)=>!i||x>=done[i-1]),await p.evaluate(()=>C.state.wk.days.map(d=>d.day+' '+d.n+' '+d.p.toFixed(0)).join(' | ')));
L('sum',await p.evaluate(()=>{const w=C.state.wk;return Math.abs(w.days.reduce((a,d)=>a+d.p,0)-w.trades.reduce((a,t)=>a+t.p,0))<.01}));await p.screenshot({path:process.env.OUT+'/pw_'+k+'.png'});L('overflow',await ov());
await p.locator('button[aria-label^="Watch "]').nth(1).click();L('replay',await p.evaluate(()=>[!!C.state.rp,C.state.bt.wkDay,C.state.bt.day===C.state.wk.days[1].day].join()));
await btn('Skip to result').click();await btn('Back to all days').click();L('back',await p.getByText('Day by day').isVisible());
await btn('Test other days').click();await btn('Today').click();await btn('Start backtest').click();await p.waitForFunction(()=>C.state.rp,null,{timeout:20000});L('one day after a week',await p.evaluate(()=>[C.state.wk,C.renderVals().wkIn].join()),'NaN',await p.evaluate(()=>/NaN|undefined/.test(document.body.innerText)));
await p.close()}));await b.close()})()
