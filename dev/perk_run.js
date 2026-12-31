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
await hit('Bot perks');console.log(k,'overflow',await ov(),(await p.innerText('main')).replace(/\n+/g,' | ').slice(0,420));
const lab=(l)=>p.locator('button[aria-label^="'+l+'"]').first();
await p.evaluate(()=>{const dr=window.draw;window.draw=null;C.setState({playing:false,running:true,limit:1000,on:{gold:true,sil:true,nas:true,spx:true,dow:true,eur:true,gbp:true},hours:{any:true}});for(let n=0;n<20000;n++){C.tick();const r=C.perkView(C.state).pkRows;if(r.some(x=>x.can)&&r.some(x=>x.state=='Waiting to enter'))break}window.draw=dr;draw()});
const st=()=>p.evaluate(()=>JSON.stringify({be:C.state.be,trail:C.state.trail,gap:C.state.trailGap,open:C.state.open.map(o=>[o.be,o.trail,o.stopN===o.entryN])}));
console.log(k,'start',await st());await lab('Trailing stop for all').click();console.log(k,'trailing on for all',await st());const bx=p.locator('input[aria-label^="Stay behind"]');await bx.click();await p.keyboard.press('Control+A');await p.keyboard.type('75');console.log(k,'typed, not set',await st());await p.keyboard.press('Enter');console.log(k,'set 75',await st());await bx.click();await p.keyboard.press('Control+A');await p.keyboard.type('abc');console.log(k,'bad:',await p.locator('main [role=alert]').first().innerText());await p.keyboard.press('Escape');const b2=p.locator('input[aria-label^="Move to entry"]');await b2.click();await p.keyboard.press('Control+A');await p.keyboard.type('$1,250.50');await lab('Set: Move').click();console.log(k,'set button',await p.evaluate(()=>C.state.beAt));
await p.locator('button[aria-label^="Break-even on this"]').first().click();console.log(k,'break-even off on one',await st());await p.getByText('Move stop to entry now').first().click();console.log(k,'moved now',await st(),'overflow',await ov());
await p.locator('button[aria-label*="setup"]').first().click();await p.evaluate(()=>scrollTo(0,0));console.log(k,'price shown',await p.evaluate(()=>C.renderVals().price));await p.screenshot({path:k+'k.png',fullPage:true})}));await b.close()})()