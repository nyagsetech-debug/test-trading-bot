// the study page in the running app: node study_ui.js W H port tag
const {chromium}=require('playwright');const [W,H,P,tag]=process.argv.slice(2);(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:+W,height:+H}});p.setDefaultTimeout(8000);let err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()=='error'&&err.push(m.text()));p.on('dialog',d=>d.accept());
const L=(...a)=>console.log(tag,...a),nav=n=>p.locator('nav').getByRole('button',{name:n}).click(),btn=n=>p.getByRole('button',{name:n,exact:true}).first().click(),st=()=>p.evaluate(async()=>{const d=await(await fetch('/state')).json();return [d.ai,d.study,d.found.mine,d.found.tests,d.found.rows.length].join()});
try{for(let i=0;i<20;i++){try{await p.goto('http://127.0.0.1:'+P);break}catch(e){await p.waitForTimeout(500)}}
await p.waitForFunction(()=>typeof C!=='undefined'&&C.state.account,null,{timeout:15000});await p.waitForTimeout(1500);await p.screenshot({path:process.env.OUT+'/a_'+tag+'home.png'});
await nav('Charts');await p.waitForTimeout(500);await p.screenshot({path:process.env.OUT+'/a_'+tag+'charts.png'});
await nav('Trade study');await p.waitForTimeout(500);L('empty page',await p.getByText('Nothing to study yet').isVisible(),await st());
await btn('Go to Backtest');await btn('1 week');await btn('Start backtest');for(let i=0;i<50&&/,0,0,0$/.test(await st());i++)await p.waitForTimeout(700);await p.waitForTimeout(900);
await nav('Trade study');await p.waitForTimeout(500);L('learned',await st());await p.getByRole('radio',{name:/^Skip weak/}).click();await p.waitForTimeout(1800);L('choice kept',await st(),await p.getByRole('radio',{name:/^Skip weak/}).getAttribute('aria-checked'));
for(const t of ['Market','Time of day','Spread','Buy or sell'])await btn(t);await p.screenshot({path:process.env.OUT+'/a_'+tag+'study.png',fullPage:true});L('bad text',await p.evaluate(()=>/NaN|undefined|made-up/.test(document.querySelector('main').innerText)),'sideways',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth));
}catch(e){L('ERR',e.message.slice(0,250))}L('errors',err.length,err.slice(0,3).join('|'));await b.close()})();
