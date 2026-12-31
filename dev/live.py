import os; os.chdir(os.path.dirname(os.path.abspath(__file__)))
"""Builds practice/dashboard.html from the design, fed by the bot instead of made-up prices."""
import re,json
h=open('../dashboard-source/Main.dc.html').read()
T='table|thead|tbody|tr|th|td'
css=re.search(r'<style>(.*?)</style>',h,re.S)[1]; tpl=re.search(r'</helmet>(.*)</x-dc>',h,re.S)[1]; js=re.search(r'data-dc-script[^>]*>(.*?)</script>',h,re.S)[1]
# table tags are renamed so the browser keeps loops inside tables
tpl=re.sub(r'<(/?)('+T+r')(?=[\s>])',r'<\1x-\2',tpl)
for x in ("...this.fresh('1m', 70)","componentDidMount() {","const NEWS = [","const MORE = ["): assert js.count(x)==1,x
js=js.replace("...this.fresh('1m', 70)","open: [], closed: []").replace("componentDidMount() {","unusedMount() {")
page='''<!doctype html><html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width"><title>Trading Bot</title><link rel="icon" href="/icon.png">
<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Archivo:wght@400;500;600;700&display=swap"><style>'''+css+'''
#wait{font:16px/1.5 Archivo,system-ui,sans-serif;color:#fff;max-width:560px;margin:12vh auto;padding:24px}#wait h1{font-size:28px;margin:0 0 8px}#wait p{margin:0 0 20px}#wait label{display:block;margin:0 0 16px;font-weight:600}#wait input{display:block;box-sizing:border-box;width:100%;min-height:48px;margin-top:6px;padding:0 14px;font:inherit;font-weight:400;color:#fff;background:#1d1d1d;border:1px solid #7a7a7a;border-radius:6px}#wait input:focus-visible{outline:3px solid #ffd21f;outline-offset:1px}#wait input::placeholder{color:#a0a0a0}
#wait button{min-height:48px;padding:0 24px;border-radius:6px;font-weight:700;border:1px solid #ffd21f;background:#ffd21f;color:#0d0d0d}#wait button:disabled{opacity:.6;cursor:default}#wait #back{background:transparent;color:#fff;border-color:#7a7a7a}#wait .row{display:flex;flex-wrap:wrap;gap:12px;margin:0 0 24px}#wait #bad{padding:12px 16px;border:1px solid #ff5a50;border-radius:6px}#wait .small{font-size:14px;color:#b5b5b5;margin:0 0 10px}
#algo{font:16px/1.5 Archivo,system-ui,sans-serif;background:#c8140d;color:#fff;padding:12px 24px}</style></head><body>
<div id="algo" hidden>Algo Trading is off, so the bot can't place trades. Click Algo Trading at the top of MetaTrader 5.</div>
<div id="wait"><h1>Log in to MetaTrader 5</h1><p id="why" role="status"></p>
<form id="login"><label>Account number<input name="number" inputmode="numeric" autocomplete="off" required></label><label>Password<input name="password" type="password" autocomplete="off" required></label><label>Server<input name="server" autocomplete="off" spellcheck="false" placeholder="For example MetaQuotes-Demo" required></label>
<p id="bad" role="alert" hidden></p><div class="row"><button id="go">Log in</button><button type="button" id="back" hidden>Back to dashboard</button></div></form>
<p class="small">Your broker gives you all three when you open an account. Start with a demo account: on a real one the bot trades nothing until you give permission. The password goes straight to MetaTrader 5 on this computer, and the app never saves it.</p>
<p class="small">Already logged in inside MetaTrader 5? The app connects by itself. Keep MetaTrader 5 open while the bot runs, with Algo Trading green.</p></div>
<div id="app" hidden></div>
<script>
const SENT = ['on', 'hours', 'limit', 'risk', 'max', 'tf', 'running', 'be', 'beAt', 'trail', 'trailAt', 'trailGap', 'learn', 'news', 'newsPre', 'newsPost', 'proj', 'study'], hold = {}, holdPerk = {};
const post = (path, d) => fetch(path, { method: 'POST', headers: { 'X-Bot': '1', 'Content-Type': 'application/json' }, body: JSON.stringify(d) }).catch(() => {});
class DCLogic {
  constructor(p) { this.props = p; }
  setState(u) {
    u = typeof u === 'function' ? u(this.state) : u; const d = {};
    for (const k of SENT) if (k in u && JSON.stringify(u[k]) !== JSON.stringify(this.state[k])) { d[k] = u[k]; hold[k] = Date.now() + 1500; }
    Object.assign(this.state, u); if (Object.keys(d).length) post('/set', d); soon();
  }
}
'''+js+'''
const TPL = new DOMParser().parseFromString('''+json.dumps(tpl).replace('</','<\\/')+''', 'text/html').body, app = document.getElementById('app');
const get = (p, s) => p === 'true' ? true : p === 'false' ? false : p.split('.').reduce((o, k) => o == null ? o : o[k], s);
const fill = (t, s) => t.replace(/{{\\s*(.*?)\\s*}}/g, (_, p) => get(p, s) ?? '');
function make(n, s, out) {
  if (n.nodeType === 3) { out.append(fill(n.data, s)); return; }
  if (n.nodeType !== 1) return;
  const arg = (a) => get(n.getAttribute(a).slice(2, -2).trim(), s);
  if (n.localName === 'sc-for') { for (const x of arg('list') || []) for (const c of n.childNodes) make(c, { ...s, [n.getAttribute('as')]: x }, out); return; }
  if (n.localName === 'sc-if') { if (arg('value')) for (const c of n.childNodes) make(c, s, out); return; }
  const e = document.createElementNS(n.namespaceURI, n.localName.replace(/^x-/, '')); e.on = {};
  for (const a of n.attributes) { if (/^on/.test(a.name)) e.on[a.name === 'onchange' ? 'oninput' : a.name] = get(a.value.slice(2, -2).trim(), s); else e.setAttribute(a.name, fill(a.value, s)); }
  for (const c of n.childNodes) make(c, s, e);
  Object.assign(e, e.on); out.append(e);
}
// Update the page in place, so clicks, focus and dragging survive each refresh.
function patch(a, b) {
  for (const x of [...b.childNodes]) {
    const i = [...b.childNodes].indexOf(x), y = a.childNodes[i];
    if (!y) { a.append(x.cloneNode(false)); swap(a.lastChild, x); }
    else if (y.localName !== x.localName && y.localName && x.localName && b.childNodes.length > a.childNodes.length) { const z = x.cloneNode(false); y.before(z); swap(z, x); } // something new in front: keep the box you are typing in
    else if (y.localName !== x.localName && a.childNodes.length > b.childNodes.length && a.childNodes[i + 1].localName === x.localName) { y.remove(); swap(a.childNodes[i], x); }
    else if (y.nodeType !== x.nodeType || y.localName !== x.localName) { const z = x.cloneNode(false); y.replaceWith(z); swap(z, x); }
    else swap(y, x);
  }
  while (a.childNodes.length > b.childNodes.length) a.lastChild.remove();
}
function swap(y, x) {
  if (x.nodeType === 3) { if (y.data !== x.data) y.data = x.data; return; }
  for (const t of [...y.attributes]) if (!x.hasAttribute(t.name)) y.removeAttribute(t.name);
  for (const t of x.attributes) if (y.getAttribute(t.name) !== t.value) y.setAttribute(t.name, t.value);
  // What is typed in a box, or where a slider stands, follows the app too.
  if (y.localName === 'input' && y.value !== x.getAttribute('value')) y.value = x.getAttribute('value') || '';
  for (const k in y.on || {}) if (!(k in x.on)) y[k] = null;
  y.on = x.on; Object.assign(y, x.on); patch(y, x);
}
const C = new Component({}); C.live = true; C.sims = {}; C.fresh = () => ({});
Object.assign(C.state, { hist: [], today: '', lessons: {}, clashes: [], running: false }); NEWS.length = MORE.length = 0; GROUPS[5] = 'Other';
C.perk = (d) => { if (d.id && d.key) holdPerk[d.id + d.key] = { v: d.on, until: Date.now() + 1500 }; if (d.mk) holdPerk[d.mk + d.key] = { v: d.on, until: Date.now() + 1500 }; if (d.all) for (const t of C.state.open) holdPerk[t.id + d.all] = { v: C.state[d.all], until: Date.now() + 1500 }; post('/perk', d); };
// Real money: the bot itself checks the permission again before every order.
C.useMoney = (on, more) => {
  if (on) { post('/real', { login: C.state.account.login, ask: C.state.ask, sure: true }); asking = Date.now() + 1500; return C.setState({ sure: false, tab: 'home' }); }
  C.setState({ running: false, tab: 'home' }); C.openLogin();
};
C.answer = (mk, u, ok) => post('/allow', { mk, terms: [u.dir, u.entry, u.stop, u.target], ok });
let asking = 0;
C.forget = () => post('/forget', {});
C.askPair = (what, key) => { const k = [...MORE, ...MARKETS].find((x) => x.key === key); post('/' + what, { name: key.slice(2) }); if (what === 'drop' && C.state.view === key && !C.state.open.some((t) => t.mk === key)) C.state.view = 'gold'; said = lastMsg; C.setState({ addOpen: false, addText: '', addMsg: (what === 'add' ? 'Adding ' : 'Removing ') + (k ? k.name : '') + '.' }); };
let said = '', lastMsg = '', symN = 0, histN = 0, all = [];
// The broker's own list, and this account's saved trades: only read again when they changed.
async function lists(d) {
  if (d.symN !== symN) { const x = await (await fetch('/symbols')).json(); symN = d.symN; all = x; }
  if (d.histN !== histN) { const x = await (await fetch('/history')).json(); histN = d.histN; C.state.hist = x; }
}
function pairs(d) {
  const want = d.extra, keys = want.map((k) => k.key);
  for (let i = MARKETS.length - 1; i >= 0; i--) if (!CORE.includes(MARKETS[i].key) && !keys.includes(MARKETS[i].key)) { delete C.sims[MARKETS[i].key]; MARKETS.splice(i, 1); }
  for (const k of want) { const had = MARKETS.find((x) => x.key === k.key), row = { base: 1, dec: 2, spread: '', ...k, alt: k.key.slice(2) }; if (had) Object.assign(had, { name: k.name, sym: k.sym, group: k.group, pal: k.pal }); else MARKETS.push(row); }
  MORE.length = 0; MORE.push(...MARKETS.filter((k) => !CORE.includes(k.key)), ...all.filter((k) => !keys.includes(k.key)));
  C.state.added = want.filter((k) => k.added).map((k) => k.key);
}
C.closeTrades = (ids, extra) => { post('/close', { ids }); C.setState(extra); };
C.session = (s) => HOURS.filter((h) => s.hours[h.key] && (h.key === 'any' || !C.weekend) && C.clock >= h.a - (h.prep || 0) && C.clock < h.b);
// ---- log in ----
const $ = (id) => document.getElementById(id), form = $('login');
let sent = null, change = false, sign = { n: 0, busy: false, error: '' };
try { const x = JSON.parse(localStorage.login || '{}'); form.number.value = x.number || ''; form.server.value = x.server || ''; } catch (e) {}
C.openLogin = () => { change = true; $('bad').hidden = true; show(live, ''); form.password.focus(); };
$('back').onclick = () => { change = false; show(live, ''); };
form.onsubmit = (e) => {
  e.preventDefault(); if (sent !== null) return;
  const d = Object.fromEntries(new FormData(form)); sent = sign.n; form.password.value = ''; $('bad').hidden = true; waiting();
  try { localStorage.login = JSON.stringify({ number: d.number, server: d.server }); } catch (x) {}
  post('/login', d);
};
function waiting() { const on = sent !== null; $('go').disabled = on; $('go').textContent = on ? 'Logging in, this can take a minute' : 'Log in'; }
function signed(x, ready) {
  sign = x || sign;
  if (sent === null || sign.busy || sign.n <= sent) return;
  sent = null; waiting(); $('bad').hidden = !sign.error; $('bad').textContent = sign.error;
  if (!sign.error && ready) change = false;
}
C.tryTrade = () => { C.setState({ trial: { busy: true } }); post('/try', {}); };
C.runBack = (from, to) => { asked = Date.now(); C.setState({ rp: null, wk: null, wkOpen: null, bt: { busy: true, done: 0 } }); post('/backtest', { from, to }); };
let asked = 0, shown = 0;
async function result(t) {
  C.londonDay = t.date;
  if (t.busy) { asked = 0; shown = -1; C.state.wk = null; C.state.bt = { busy: true, done: t.done, load: t.load }; return; }
  if (!t.n || t.n === shown) {
    if (asked && Date.now() - asked > 15000) { asked = 0; C.state.bt = { error: 'The bot did not start the backtest. Try again.' }; }
    return;
  }
  asked = 0; shown = t.n;
  C.state.wk = null;
  const r = t.error ? { error: t.error } : await (await fetch('/backtest')).json();
  if (r && r.week) { C.state.wk = r; C.state.bt = C.state.rp = null; return; }
  C.state.bt = r; if (r && !r.error) dayReady(r);
}
C.openDay = async (i) => {
  const w = C.state.wk; let q = null;
  try { const r = await fetch('/backtest/' + i); if (r.ok) q = await r.json(); } catch (e) {}
  if (C.state.wk !== w) return; // a new test was started meanwhile
  C.state.bt = q || { error: 'That day could not be opened. Test the week again.' }; if (q) { q.wkDay = i; dayReady(q); } C.setState({});
};
function dayReady(q) {
  // For watching the day again: the same day in the bot's own candles, where a thing shows once its candle has closed.
  const M = q.mins, at = (t) => Math.floor(t / M) * M, ev = q.events.map((e) => ({ ...e, t: at(e.t) })), charts = {};
  const f = (mk, n) => n.toLocaleString('en-US', { minimumFractionDigits: q.charts[mk].dec, maximumFractionDigits: q.charts[mk].dec });
  for (const k in q.charts) { const c = []; for (const b of q.charts[k].c) { const n = at(b[0]), y = c[c.length - 1]; if (y && y[0] === n) { y[2] = Math.max(y[2], b[2]); y[3] = Math.min(y[3], b[3]); y[4] = b[4]; } else c.push([n, b[1], b[2], b[3], b[4]]); } charts[k] = { ...q.charts[k], c }; }
  for (const x of q.trades) {
    ev.push({ t: at(x.t0), mk: x.mk, text: (x.dir > 0 ? 'Buy ' : 'Sell ') + x.lots.toFixed(2) + ' lots at ' + f(x.mk, x.entry), color: '#ffd21f', enter: true, big: true });
    if (!x.open) ev.push({ t: at(x.t1), mk: x.mk, text: x.why[0].toUpperCase() + x.why.slice(1) + ', ' + C.money(x.p, true), color: x.p > 0 ? '#3ddc6b' : x.p < 0 ? '#ff5a50' : '#fff', big: true });
  }
  ev.sort((a, b) => a.t - b.t || !!a.big - !!b.big);
  q.miss = q.news ? '' : 'News times for this day could not be checked, so it traded through news. ';
  q.rq = { ...q, charts, events: ev, until: at(q.until), hours: HOURS.filter((h) => C.state.hours[h.key]).map((h) => [h.a - (h.prep || 0), h.b]), trades: q.trades.map((x) => ({ ...x, t0: at(x.t0), t1: at(x.t1), stops: x.stops.map(([a, b]) => [at(a), b]) })), setups: q.setups.map((x) => ({ ...x, t0: at(x.t0), t1: at(x.t1) })) };
  if (Object.keys(charts).length) C.watch(); else C.state.rp = null;
}
let due = false, live = false;
const draw = () => { due = false; if (!live) return; const box = document.createElement('div'), v = C.renderVals(); for (const c of TPL.childNodes) make(c, v, box); patch(app, box); };
function soon() { if (!due) { due = true; requestAnimationFrame(draw); } }
function show(ok, why) { live = ok; const form = !ok || change; app.hidden = form; $('wait').hidden = !form; $('back').hidden = !ok; const say = ok ? 'The bot stops when you change account. Open trades on the old account keep their stop loss and target.' : why; if ($('why').textContent !== say) $('why').textContent = say; if (form) document.getElementById('algo').hidden = true; }
async function poll() {
  let d;
  try { d = await (await fetch('/state')).json(); } catch (e) { d = { ready: false, why: 'The bot is not running. Close this window and open Trading Bot again.' }; }
  signed(d.sign, d.ready);
  if (d.ready) { await lists(d).catch(() => {}); pairs(d); }
  if (!d.ready) show(false, d.why);
  else {
    for (const k of MARKETS) {
      const n = d.sims[k.key], m = C.sims[k.key] = C.sims[k.key] || { ...k }; Object.assign(m, { name: k.name, pal: k.pal });
      if (!n) { Object.assign(m, { off: true, i: -9, A: 1, c: [], gaps: [], sweeps: [], log: [], sweep: null, setup: null, note: null, price: 0 }); continue; }
      Object.assign(m, n, { off: false, tf: d.tf }); m.alt = n.sym; const core = MARKETS.find((x) => x.key === k.key); core.alt = n.sym; core.dec = n.dec;
      if (n.setup) { m.setup = { ...n.setup, g: m.gaps[n.setup.gi] }; for (const p of ['be', 'trail']) { const h = holdPerk[k.key + p]; if (h && h.until > Date.now()) m.setup[p] = h.v; } }
    }
    for (const h of HOURS) Object.assign(h, d.hoursAt[h.key]);
    C.clock = d.clock; C.weekend = d.weekend; C.cur = ({ USD: '$', GBP: '\\u00a3', EUR: '\\u20ac' })[d.account.currency] || d.account.currency + ' ';
    const s = C.state, now = Date.now();
    for (const k of SENT) if (!(hold[k] > now)) s[k] = d[k];
    C.found = d.found; Object.assign(s, { ai: !!d.ai, algo: d.algo, block: d.block, last: d.last, small: d.small, trial: d.trial, seen: d.seen, passed: d.passed, open: d.open.map((t) => { t = { ...t }; for (const p of ['be', 'trail']) { const h = holdPerk[t.id + p]; if (h && h.until > now) t[p] = h.v; } return t; }), closed: d.closed, today: d.today, lessons: d.lessons, clashes: d.clashes, newsBad: d.newsBad, symWait: !all.length, dayList: d.days.map((x) => ({ ...x })), account: d.account, money: d.real, ...(d.ask && now > asking ? { ask: d.ask } : {}), feed: 'MetaTrader 5 ' + (d.real ? 'real' : 'demo') + ' account ' + d.account.login });
    const pl = [...d.open, ...d.closed].reduce((a, t) => a + t.p, 0); if (s.dayList.length) s.dayList[s.dayList.length - 1].v = pl;
    NEWS.splice(0, NEWS.length, ...d.newsList); lastMsg = d.pairMsg; if (d.pairMsg !== said) { said = d.pairMsg; s.addMsg = d.pairMsg; }
    if (!C.sims[s.view] || C.sims[s.view].off) s.view = (MARKETS.find((k) => s.on[k.key] && !C.sims[k.key].off) || MARKETS.find((k) => !C.sims[k.key].off)).key;
    await result(d.test).catch(() => {});
    show(true, ''); $('algo').hidden = d.algo || change; if ($('algo').textContent !== d.block) $('algo').textContent = d.block; soon();
  }
  setTimeout(poll, 700);
}
// Closing the window stops the bot, so ask first while it is running.
addEventListener('beforeunload', (e) => { if (live && C.state.running) e.preventDefault(); });
addEventListener('pagehide', () => { fetch('/bye', { method: 'POST', keepalive: true, headers: { 'X-Bot': '1' }, body: '{}' }).catch(() => {}); });
// The chart fills the window, and a watched day plays by itself.
let beat = 0; addEventListener('resize', () => { if (live) C.size(); });
setInterval(() => { if (!live || change) return; if (++beat % 6 === 0) C.size(); C.replay(); }, 80);
poll();
</script></body></html>'''
open('../practice/dashboard.html','w').write(page)
