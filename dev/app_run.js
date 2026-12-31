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
await p.evaluate(()=>C.setState({playing:false}));const fit=()=>p.evaluate(()=>{const e=document.querySelector('.home'),a=document.querySelector('.desk section'),d=document.querySelector('.desk');return e?[e.scrollHeight-e.clientHeight,a.scrollHeight-d.clientHeight,document.documentElement.scrollHeight-innerHeight].join():''});
console.log(k,'home fit',await fit(),'side',await ov());await p.screenshot({path:k+'A0.png'});
await p.evaluate(()=>{const d=window.draw;window.draw=null;for(let n=0;n<30000&&!C.state.open.some(t=>t.mk=='nas');n++)C.tick();for(let q=0;q<25;q++)C.renderVals();window.draw=d;draw();for(let q=0;q<4;q++)C.size()});console.log(k,'in trade fit',await fit());await p.screenshot({path:k+'A1.png',fullPage:k=='p'});
for(const [n,l] of ['Charts','Strategy','Bot perks','Trade history','Backtest','Settings'].entries()){await hit(l);console.log(k,l,'side',await ov(),await p.evaluate(()=>{const e=document.querySelector('.pane');return e.scrollWidth-e.clientWidth}));await p.screenshot({path:k+'A'+(n+2)+'.png',fullPage:k=='p'})}
if(k=='d')for(const [w,h] of [[1024,720],[1600,1000],[1366,700]]){await hit('Dashboard');await p.setViewportSize({width:w,height:h});await p.evaluate(()=>{for(let q=0;q<4;q++)C.size()});console.log(w,h,'fit',await fit(),await ov());await p.screenshot({path:'dB'+w+'.png'})}}));await b.close()})()