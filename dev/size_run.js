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
// nothing may slide sideways, on any page, with many pairs added
(async()=>{const b=await chromium.launch(),O=process.env.OUT||'.';await Promise.all([['d',1280,800],['s',1000,640],['p',390,844],['n',340,700]].map(async([k,w,hh])=>{const p=await b.newPage({viewport:{width:w,height:hh}});p.on('pageerror',e=>console.log('ERR',e.message));await p.setContent(page0);
await p.evaluate(()=>{C.setState({playing:false});for(const x of MORE.slice(0,7))C.addPair(x.key);for(let i=0;i<5;i++)C.size()});if(process.env.FEW)await p.evaluate(()=>{C.setState({added:[],on:{gold:true,nas:true}})});
for(const t of ['home','charts','plan','perks','past','study','back','set']){await p.evaluate(t=>{C.setState({tab:t});C.size()},t);const bad=await p.evaluate(()=>{const o=[];for(const e of document.querySelectorAll('*')){const c=getComputedStyle(e);if(/auto|scroll/.test(c.overflowX)&&e.scrollWidth>e.clientWidth+1)o.push(e.className||e.tagName)}if(document.documentElement.scrollWidth>innerWidth)o.push('PAGE');for(const e of document.querySelectorAll('main button,nav button')){const r=e.getBoundingClientRect();if(r.width&&(r.right>innerWidth+1||r.left<-1))o.push('out:'+e.textContent)}const pr=document.querySelector('.pairs');if(pr){const t=pr.getBoundingClientRect().top;for(const e of document.querySelectorAll('.desk button,.desk svg,.scroll'))if(e.getBoundingClientRect().bottom>t+1)o.push('overlaps')}return o});console.log(bad.length?'FAIL':'PASS',k,t,bad.join());if(t==='home'||t==='charts')await p.screenshot({path:O+'/z_'+k+t+'.png',fullPage:k==='p'})}
console.log(k,'chart height',await p.evaluate(()=>C.state.H));
const o=await p.evaluate(()=>{C.setState({tab:'home'});for(let i=0;i<4;i++)C.size();return [C.state.H,document.querySelector('.scroll').clientHeight]});console.log(k,'home chart, log',o)}));await b.close()})()
