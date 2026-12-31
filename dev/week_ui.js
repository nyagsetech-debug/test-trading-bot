const {chromium}=require('playwright');const [W,H,P,tag]=process.argv.slice(2);(async()=>{const b=await chromium.launch(),p=await b.newPage({viewport:{width:+W,height:+H}});let err=[];p.on('pageerror',e=>err.push(e.message));p.on('console',m=>m.type()=='error'&&err.push(m.text()));
const L=(...a)=>console.log(tag,...a),out=process.env.OUT||'.',shot=async n=>{await p.screenshot({path:out+'/w_'+tag+n+'.png'});L('sideways',await p.evaluate(()=>document.documentElement.scrollWidth-innerWidth))};
try{for(let i=0;i<20;i++){try{await p.goto('http://127.0.0.1:'+P);break}catch(e){await p.waitForTimeout(500)}}
await p.waitForFunction(()=>typeof C!=='undefined'&&C.state.account,null,{timeout:15000});await p.waitForTimeout(6000);
await p.evaluate(()=>C.setState({tab:'back',hours:{...C.state.hours,any:true}}));await p.waitForTimeout(400);
await shot('0');await p.getByRole('button',{name:process.env.PICK||'2 weeks'}).click();await p.getByRole('button',{name:'Start backtest'}).click();await p.waitForTimeout(700);L('busy',await p.evaluate(()=>JSON.stringify(C.state.bt)));
await p.waitForFunction(()=>C.state.wk||C.state.bt&&C.state.bt.error,null,{timeout:38000});await p.waitForTimeout(500);L(await p.evaluate(()=>C.state.bt?JSON.stringify(C.state.bt).slice(0,200):C.state.wk.days.map(d=>d.day+' '+d.n+' '+d.p).join(' | ')));await shot('1');
const v=await p.evaluate(()=>/NaN|undefined|Infinity/.test(document.getElementById('app').innerText));L('bad text',v);
await p.getByRole('button',{name:/^Watch \w+day/}).first().click();await p.waitForFunction(()=>C.state.rp,null,{timeout:8000});await p.waitForTimeout(1500);await shot('2');
await p.getByRole('button',{name:'Skip to result'}).click();await p.waitForTimeout(500);await shot('3');
await p.getByRole('button',{name:'Back to all days'}).click();await p.waitForTimeout(500);L('back on week',await p.getByText('Day by day').isVisible());
await p.getByRole('button',{name:/^Watch \w+day/}).last().click();await p.waitForFunction(()=>C.state.rp,null,{timeout:8000});
await p.getByRole('button',{name:'Skip to result'}).click();
await p.evaluate(()=>C.setState({tab:'real'}));await p.waitForTimeout(400);L('real needs login',await p.getByText('Log in to your real account first').isVisible(),'allow buttons',await p.getByRole('button',{name:/Allow/}).count());await shot('4');
}catch(e){L('ERR',e.message.slice(0,300));await shot('x')}L('errors',err.length,err.slice(0,3).join('|'));await b.close()})();
