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
await p.evaluate(()=>C.setState({playing:false,tab:'study'}));
const f=await p.evaluate(()=>{const f=C.study();return {rows:f.rows.map(r=>[r.name,r.all.n,+r.all.avg.toFixed(2),+r.old.avg.toFixed(2),+r.late.avg.toFixed(2),r.side,r.held]),sums:STUDY_BY.every(([by])=>f.rows.filter(r=>r.by===by).reduce((a,r)=>a+r.all.n,0)===f.all.n),late:f.late,kept:f.kept,nan:document.body.innerText.includes('NaN')||document.body.innerText.includes('undefined')}});if(k==='d')console.log(JSON.stringify(f));
for(const t of ['Market','Time of day','Spread','Buy or sell','Setup']){await p.getByRole('button',{name:t,exact:true}).click();console.log(k,t,'sideways',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth))}
await p.screenshot({path:(process.env.OUT||'.')+'/st_'+k+'.png',fullPage:true});await p.evaluate(()=>{const e=document.querySelector('.pane');e&&e.scrollTo(0,650)});await p.screenshot({path:(process.env.OUT||'.')+'/st2_'+k+'.png'});
await p.getByRole('radio',{name:/^Skip weak/}).click();
console.log(k,await p.evaluate(()=>{const d=window.draw;window.draw=null;let sk=0,en=0;C.setState({hours:{any:true},on:{gold:true,nas:true,spx:true,eur:true},limit:1000,max:10,news:true});const o=C.say;C.say=function(t,...a){if(/Trade study says/.test(t))sk++;if(/entered a/.test(t))en++;return o.call(this,t,...a)};const t0=Date.now();const run=(ms)=>{const e=Date.now()+ms;while(Date.now()<e)C.tick()};if(!C.tick)return 'no tick';run(5000);const a=[sk,en];sk=en=0;C.setState({study:'half'});run(5000);window.draw=d;draw();return JSON.stringify({skipMode:{skipped:a[0],entered:a[1]},halfMode:{skipped:sk,entered:en}})}));
const app=await p.evaluate(()=>{C.live=true;const v=C.studyView({tab:'study'});C.live=false;return v.isStudy});console.log(k,'shown in the app',app)}));await b.close()})()
