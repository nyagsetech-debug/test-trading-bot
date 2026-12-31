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
await hit('Bot perks');const lab=(l)=>p.locator('button[aria-label^="'+l+'"]').first();
await lab('Learn from wins').click();await lab('Trade on news').click();const bx=p.locator('input[aria-label^="When off"]');await bx.click();await p.keyboard.press('Control+A');await p.keyboard.type('30');await p.keyboard.press('Enter');
console.log(k,await p.evaluate(()=>JSON.stringify([C.state.learn,C.state.news,C.state.newsPre])),'overflow',await ov());
await p.evaluate(()=>{C.setState({playing:false});const d=window.draw;window.draw=null;for(let n=0;n<4000&&!(C.clock>=880&&C.clock<900);n++)C.tick();window.draw=d;draw()});await p.screenshot({path:k+'n.png',fullPage:true});
await hit('Dashboard');console.log(k,'ready box:',await p.evaluate(()=>{const v=C.renderVals();return v.rdTitle+' | '+v.rdRows.map(r=>r.mark+r.text).join(' | ')}));await hit('Bot perks');await hit('Forget and start again');console.log(k,'forgot',await p.evaluate(()=>Object.keys(C.state.lessons).length))}));await b.close()})()