const MARKETS = [
  { key: 'gold', name: 'Gold', sym: 'XAU/USD', base: 4310, A: 0.6, val: 100, dec: 2, spread: '0.30', pal: 'sil' },
  { key: 'sil', name: 'Silver', sym: 'XAG/USD', base: 60, A: 0.014, val: 5000, dec: 3, spread: '0.020', pal: 'gold', lead: 'gold', lag: 1 },
  { key: 'nas', name: 'Nasdaq', sym: 'USTEC', base: 26600, A: 8, val: 1, dec: 2, spread: '0.90', pal: 'spx' },
  { key: 'spx', name: 'S&P 500', sym: 'US500', base: 6950, A: 1.6, val: 1, dec: 2, spread: '0.40', pal: 'nas', lead: 'nas', lag: 1 },
  { key: 'dow', name: 'Dow Jones', sym: 'US30', base: 48200, A: 12, val: 1, dec: 2, spread: '1.80', pal: 'nas', lead: 'nas', lag: 2 },
  { key: 'eur', name: 'Euro', sym: 'EUR/USD', base: 1.175, A: 0.00022, val: 100000, dec: 5, spread: '0.00008', pal: 'gbp' },
  { key: 'gbp', name: 'Pound', sym: 'GBP/USD', base: 1.345, A: 0.00027, val: 100000, dec: 5, spread: '0.00010', pal: 'eur', lead: 'eur', lag: 1 }
];
// More to pick from. Each needs a partner that moves with it, so the bot can compare the two. Prices are made up.
const MORE = [
  { key: 'plat', group: 'Metals', name: 'Platinum', sym: 'XPT/USD', base: 1650, A: 0.42, val: 100, dec: 2, spread: '1.20', pal: 'gold', lead: 'gold', lag: 1 },
  { key: 'pall', group: 'Metals', name: 'Palladium', sym: 'XPD/USD', base: 1480, A: 0.5, val: 100, dec: 2, spread: '2.50', pal: 'gold', lead: 'gold', lag: 2 },
  { key: 'aud', group: 'Currencies', name: 'AUD/USD', sym: 'Australian dollar', base: 0.665, A: 0.00015, val: 100000, dec: 5, spread: '0.00009', pal: 'eur', lead: 'eur', lag: 1 },
  { key: 'nzd', group: 'Currencies', name: 'NZD/USD', sym: 'New Zealand dollar', base: 0.582, A: 0.00014, val: 100000, dec: 5, spread: '0.00012', pal: 'eur', lead: 'eur', lag: 1 },
  { key: 'jpy', group: 'Currencies', name: 'USD/JPY', sym: 'Japanese yen', base: 156.2, A: 0.03, val: 640, dec: 3, spread: '0.010', pal: 'chf', lead: 'chf', lag: 1 },
  { key: 'chf', group: 'Currencies', name: 'USD/CHF', sym: 'Swiss franc', base: 0.794, A: 0.00016, val: 125000, dec: 5, spread: '0.00011', pal: 'jpy' },
  { key: 'cad', group: 'Currencies', name: 'USD/CAD', sym: 'Canadian dollar', base: 1.372, A: 0.0002, val: 73000, dec: 5, spread: '0.00012', pal: 'chf', lead: 'chf', lag: 1 },
  { key: 'eurjpy', group: 'Currencies', name: 'EUR/JPY', sym: 'Euro and yen', base: 183.5, A: 0.035, val: 640, dec: 3, spread: '0.014', pal: 'eur', lead: 'eur', lag: 1 },
  { key: 'gbpjpy', group: 'Currencies', name: 'GBP/JPY', sym: 'Pound and yen', base: 210.1, A: 0.045, val: 640, dec: 3, spread: '0.020', pal: 'gbp', lead: 'gbp', lag: 1 },
  { key: 'ger', group: 'Indices', name: 'Germany 40', sym: 'DE40', base: 24300, A: 6, val: 1, dec: 2, spread: '1.20', pal: 'spx', lead: 'spx', lag: 1 },
  { key: 'uk', group: 'Indices', name: 'UK 100', sym: 'UK100', base: 9800, A: 2.4, val: 1, dec: 2, spread: '1.00', pal: 'spx', lead: 'spx', lag: 1 },
  { key: 'wti', group: 'Energy and crypto', name: 'US oil', sym: 'WTI', base: 58.4, A: 0.022, val: 1000, dec: 2, spread: '0.03', pal: 'brent' },
  { key: 'brent', group: 'Energy and crypto', name: 'Brent oil', sym: 'BRENT', base: 62.1, A: 0.023, val: 1000, dec: 2, spread: '0.03', pal: 'wti', lead: 'wti', lag: 1 },
  { key: 'btc', group: 'Energy and crypto', name: 'Bitcoin', sym: 'BTC/USD', base: 88000, A: 30, val: 1, dec: 2, spread: '18.00', pal: 'eth' },
  { key: 'eth', group: 'Energy and crypto', name: 'Ethereum', sym: 'ETH/USD', base: 2950, A: 1.1, val: 10, dec: 2, spread: '1.40', pal: 'btc', lead: 'btc', lag: 1 }
];
const CORE = MARKETS.map((k) => k.key);
// Every currency cross, worked out from what one unit is worth in dollars. Listed first = named first, so EUR/USD, never USD/EUR.
const WORTH = { EUR: 1.175, GBP: 1.345, AUD: 0.665, NZD: 0.582, USD: 1, CAD: 0.729, CHF: 1.259, SGD: 0.777, NOK: 0.099, SEK: 0.108, DKK: 0.157, PLN: 0.277, TRY: 0.0233, ZAR: 0.059, MXN: 0.055, HKD: 0.1285, CNH: 0.142, CZK: 0.048, HUF: 0.003, JPY: 0.0064 };
const COIN = { EUR: 'Euro', GBP: 'Pound', AUD: 'Australian dollar', NZD: 'New Zealand dollar', USD: 'US dollar', CAD: 'Canadian dollar', CHF: 'Swiss franc', SGD: 'Singapore dollar', NOK: 'Norwegian krone', SEK: 'Swedish krona', DKK: 'Danish krone', PLN: 'Polish zloty', TRY: 'Turkish lira', ZAR: 'South African rand', MXN: 'Mexican peso', HKD: 'Hong Kong dollar', CNH: 'Chinese yuan', CZK: 'Czech koruna', HUF: 'Hungarian forint', JPY: 'Japanese yen' };
const plain = (t) => t.toUpperCase().replace(/[^A-Z0-9]/g, '');
const fxPair = (text) => {
  const t = plain(text), order = Object.keys(WORTH); let a = t.slice(0, 3), b = t.slice(3); if (t.length !== 6 || a === b || !WORTH[a] || !WORTH[b]) return null;
  if (order.indexOf(a) > order.indexOf(b)) [a, b] = [b, a];
  const base = WORTH[a] / WORTH[b], dec = base > 20 ? 3 : 5; return { key: (a + b).toLowerCase(), group: 'Currencies', name: a + '/' + b, sym: (COIN[a] + ', ' + COIN[b]), base: +base.toFixed(dec), A: base * 0.00019, val: 100000 * WORTH[b], dec, spread: (base * 0.0001).toFixed(dec), pal: null };
};
const same = (k, t) => plain(k.name) === t || plain(k.sym) === t || (!!k.alt && plain(k.alt) === t);
{
  const big = ['EUR', 'GBP', 'AUD', 'NZD', 'USD', 'CAD', 'CHF', 'JPY'], add = (k) => { if (k && ![...MARKETS, ...MORE].some((x) => same(x, plain(k.name)))) MORE.push(k); };
  for (const a of big) for (const b of big) add(fxPair(a + b));
  for (const b of Object.keys(WORTH)) { add(fxPair('USD' + b)); add(fxPair('EUR' + b)); }
  const tail = (group, pal, val, list) => { for (const [key, name, sym, base, lag] of list) add({ key, group, name, sym, base, A: base * 0.0003, val, dec: base < 5 ? 4 : 2, spread: (base * 0.0003).toFixed(base < 5 ? 4 : 2), pal, ...(pal ? { lead: pal, lag: lag || 1 } : {}) }); };
  tail('Metals', null, 1000, [['copper', 'Copper', 'XCU/USD', 5.6]]);
  tail('Indices', 'spx', 1, [['fra', 'France 40', 'FRA40', 8150], ['eu50', 'Euro 50', 'EU50', 5750], ['rus', 'Russell 2000', 'US2000', 2510], ['jap', 'Japan 225', 'JP225', 50300], ['hk', 'Hong Kong 50', 'HK50', 25800], ['aus', 'Australia 200', 'AUS200', 8700]]);
  tail('Energy and crypto', null, 1000, [['gas', 'Natural gas', 'NGAS', 3.9]]);
  tail('Energy and crypto', 'btc', 10, [['sol', 'Solana', 'SOL/USD', 125], ['xrp', 'XRP', 'XRP/USD', 1.9], ['ltc', 'Litecoin', 'LTC/USD', 78], ['doge', 'Dogecoin', 'DOGE/USD', 0.13]]);
  tail('Shares', 'nas', 10, [['aapl', 'Apple', 'AAPL', 273], ['nvda', 'Nvidia', 'NVDA', 188], ['tsla', 'Tesla', 'TSLA', 455], ['msft', 'Microsoft', 'MSFT', 487], ['amzn', 'Amazon', 'AMZN', 232], ['goog', 'Google', 'GOOGL', 313], ['meta', 'Meta', 'META', 660]]);
}
const GROUPS = ['Metals', 'Currencies', 'Indices', 'Energy and crypto', 'Shares', 'Your own symbols'];
// London time, in minutes. The live bot should follow each city's own clock.
const HOURS = [
  { key: 'lo', name: 'London open', a: 480, b: 600 }, { key: 'no', name: 'New York open', a: 870, b: 990, prep: 10 },
  { key: 'lc', name: 'London close', a: 900, b: 1020 }, { key: 'nc', name: 'New York close', a: 1200, b: 1260 },
  { key: 'any', name: 'Any time', a: 0, b: 1440 }
];
const hhmm = (t) => String(Math.floor(t / 60) % 24).padStart(2, '0') + ':' + String(t % 60).padStart(2, '0');
const BIG = { '1m': [15, '15m'], '5m': [12, '1h'], '15m': [16, '4h'], '1h': [24, 'daily'] };
const PAST = [
  { day: '29 Dec', sym: 'USTEC', side: 'Sell', lots: '2.10', p: 97, why: 'target hit', at1: '15:22' },
  { day: '28 Dec', sym: 'XAU/USD', side: 'Buy', lots: '0.42', p: 122, why: 'target hit', at1: '14:58' }, { day: '28 Dec', sym: 'XAG/USD', side: 'Buy', lots: '0.09', p: -100, why: 'stop loss hit', at1: '09:12' },
  { day: '24 Dec', sym: 'XAU/USD', side: 'Sell', lots: '0.38', p: 0, why: 'stopped at entry', at1: '15:40' }, { day: '24 Dec', sym: 'GBP/USD', side: 'Buy', lots: '0.55', p: -35, why: 'closed by you', at1: '08:51' },
  { day: '23 Dec', sym: 'USTEC', side: 'Buy', lots: '1.80', p: 240, why: 'target hit', at1: '16:05' }, { day: '23 Dec', sym: 'XAU/USD', side: 'Buy', lots: '0.40', p: -100, why: 'stop loss hit', at1: '08:33' },
  { day: '22 Dec', sym: 'XAU/USD', side: 'Sell', lots: '0.44', p: 164, why: 'target hit', at1: '15:17' }, { day: '22 Dec', sym: 'EUR/USD', side: 'Sell', lots: '0.70', p: -100, why: 'stop loss hit', at1: '09:44' },
  { day: '21 Dec', sym: 'USTEC', side: 'Buy', lots: '2.00', p: -100, why: 'stop loss hit', at1: '15:03' }, { day: '21 Dec', sym: 'XAU/USD', side: 'Buy', lots: '0.36', p: -20, why: 'closed by you', at1: '09:20' },
  { day: '18 Dec', sym: 'XAG/USD', side: 'Sell', lots: '0.10', p: 115, why: 'target hit', at1: '15:51' }, { day: '18 Dec', sym: 'USTEC', side: 'Sell', lots: '1.90', p: -100, why: 'stop loss hit', at1: '14:46' },
  { day: '17 Dec', sym: 'XAU/USD', side: 'Buy', lots: '0.41', p: 188, why: 'target hit', at1: '16:12' }, { day: '17 Dec', sym: 'XAU/USD', side: 'Sell', lots: '0.39', p: -100, why: 'stop loss hit', at1: '08:27' },
  { day: '16 Dec', sym: 'USTEC', side: 'Sell', lots: '2.20', p: 58, why: 'target hit', at1: '15:35' }, { day: '16 Dec', sym: 'GBP/USD', side: 'Sell', lots: '0.60', p: -100, why: 'stop loss hit', at1: '09:06' }
]; // made-up trades that add up to the days in the chart
const ACC = '51204471', REAL = '88310526', startOf = (s) => s && s.account ? s.account.balance : s && s.money ? 5000 : 100000; // made-up accounts and balances for the preview
// Made-up times for the preview, London time. US news moves every market here.
const NEWS = [
  { t: 420, name: 'UK inflation', on: ['gbp', 'gbpjpy'] }, { t: 510, name: 'Eurozone business survey', on: ['eur', 'eurjpy'] }, { t: 810, name: 'US jobs report' },
  { t: 900, name: 'US consumer confidence' }, { t: 1140, name: 'US interest rates' }
];
const KINDS = { ob: 'Order blocks', brk: 'Breakers', bpr: 'Overlapping gaps', flip: 'Flipped gaps', gap: 'Plain gaps', rb: 'Rejection blocks' }, ENOUGH = 20;
// Made-up scores so the preview has something to show: trades, wins, total result in times the risk.
// Made-up trades for the Trade study page, three months of them, each with its result per 1 risked. The page works its findings out from these.
const STUDY_BY = [['kind', 'Setup', KINDS], ['mk', 'Market', { gold: 'Gold', sil: 'Silver', nas: 'Nasdaq', spx: 'S&P 500', eur: 'Euro', gbp: 'Pound' }], ['at', 'Time of day', { lo: 'London open', no: 'New York open', lc: 'London close', nc: 'New York close' }], ['gap', 'Spread', { low: 'Low spread', mid: 'Normal spread', high: 'High spread' }], ['dir', 'Buy or sell', { buy: 'Buys', sell: 'Sells' }]];
const STUDY = (() => {
  let q = 4242; const R = () => (q = q * 16807 % 2147483647) / 2147483647, one = (o) => { let x = R(); for (const [k, w] of o) if ((x -= w) < 0) return k; return o[0][0]; };
  const lift = { bpr: 0.16, gap: -0.12, no: 0.08, nc: -0.14, high: -0.16, gold: 0.05 };
  return Array.from({ length: 460 }, () => {
    const t = { kind: one([['gap', .3], ['ob', .22], ['bpr', .2], ['flip', .14], ['brk', .1], ['rb', .04]]), mk: one([['gold', .28], ['nas', .28], ['spx', .16], ['eur', .12], ['gbp', .1], ['sil', .06]]), at: one([['lo', .3], ['no', .35], ['lc', .2], ['nc', .15]]), gap: one([['low', .35], ['mid', .43], ['high', .22]]), dir: one([['buy', .5], ['sell', .5]]) };
    const win = R() < 0.29 + Object.values(t).reduce((a, k) => a + (lift[k] || 0), 0); return { ...t, r: win ? 2 + R() * 1.6 : R() < 0.15 ? 0 : -1 };
  });
})();
const LESSONS = { ob: { n: 26, w: 10, r: 7.5 }, gap: { n: 24, w: 5, r: -6 }, bpr: { n: 12, w: 4, r: 1 }, gold: { n: 31, w: 12, r: 6 }, nas: { n: 28, w: 7, r: -4.5 } };
// Small pictures: each step of a trade, and the menu.
const STEPS = [
  { name: 'Sweep', say: 'Price grabs a high or low', dash: 'M2 29h52', solid: 'M6 8h6v14H6z M18 12h6v12h-6z M30 14h6v10h-6z M42 6h6v14h-6z', path: 'M9 4v22 M21 9v18 M33 10v28 M45 2v22' },
  { name: 'Find gap', say: 'Looks for a gap to enter', dash: 'M14 15h40v7H14z', solid: 'M4 25h7v10H4z M16 9h7v20h-7z M28 3h7v9h-7z', path: 'M7.5 22v16 M19.5 5v28 M31.5 1v14' },
  { name: 'Hold setup', say: 'Price must come back', dash: 'M3 27h50v9H3z', solid: '', path: 'M4 22 L14 8 L23 14 L31 5 L43 22 M43 14v8h-8' },
  { name: 'In trade', say: 'Rides it to target or stop', dash: 'M2 5h52 M2 34h52', solid: 'M4 26a4 4 0 1 0 8 0a4 4 0 1 0-8 0', path: 'M8 26 L20 18 L27 23 L46 8 M38 7h9v9' }
];
const ICONS = {
  home: 'M4 20V10l8-6 8 6v10z', charts: 'M7 3v4M7 15v5M4.5 7h5v8h-5zM17 4v3M17 17v4M14.5 7h5v10h-5z', plan: 'M6 4h12v16H6zM9 9h6M9 13h6', perks: 'M4 7h10M18 7h2M16 5v4M4 17h2M10 17h10M8 15v4',
  study: 'M4 20h16M7 20v-7M12 20V6M17 20v-10', past: 'M4 12a8 8 0 1 0 16 0a8 8 0 1 0-16 0M12 8v4l3 2', back: 'M4 12a8 8 0 1 0 3-6M4 4v5h5', set: 'M9 12a3 3 0 1 0 6 0a3 3 0 1 0-6 0M12 3v3M12 18v3M3 12h3M18 12h3M5.6 5.6l2 2M16.4 16.4l2 2M18.4 5.6l-2 2M7.6 16.4l-2 2'
};
class Component extends DCLogic {
  constructor(p) {
    super(p);
    this.state = { tab: 'home', view: 'nas', hours: { lo: true, no: true, lc: true, nc: true }, on: { gold: true, nas: true }, running: true, money: false, ask: 'each', sure: false, confirm: false, tf: '1m', zoom: 46, stretch: 1, back: 0, hover: null, limit: 200, risk: 1, max: 3, be: true, beAt: 200, trail: false, trailAt: 200, trailGap: 100, draft: {}, learn: false, lessons: LESSONS, news: true, newsPre: 15, newsPost: 15, proj: true, added: [], addOpen: false, addText: '', addMsg: '', full: false, logTab: 'log', playing: true, fast: false, n: 0, bank: 0, bt: null, btPick: null, btMk: null, ...this.fresh('1m', 70) };
  }
  // The chart takes exactly the height the window has left.
  size() {
    const was = this.state.H || 400;
    const H = window.innerWidth <= 900 ? 210 : Math.max(170, Math.min(240, Math.round(window.innerHeight * 0.25)));
    // Anything above the app, such as a viewer's toolbar, is taken off its height.
    const app = document.querySelector('.app'), top = app ? Math.max(0, Math.min(120, Math.round(app.getBoundingClientRect().top + window.scrollY))) : 0;
    if (Math.abs(H - was) > 1 || top !== (this.state.top || 0)) this.setState({ H, top });
  }
  componentDidMount() {
    this.mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    this.onMq = () => this.setState({ playing: !this.mq.matches });
    if (this.mq.matches) this.onMq();
    this.mq.addEventListener('change', this.onMq);
    this.size = this.size.bind(this);
    this.size(); window.addEventListener('resize', this.size);
    this.beat = 0;
    this.timer = setInterval(() => { this.beat++; if (this.beat % 6 === 0) this.size(); this.replay(); if (this.state.playing && (this.state.fast || this.beat % 3 === 0)) this.tick(); }, 80);
  }
  componentWillUnmount() { window.removeEventListener('resize', this.size); clearInterval(this.timer); if (this.mq) this.mq.removeEventListener('change', this.onMq); }

  // ---- simulated market ----
  rnd() { const m = this.sim; m.seed = (m.seed * 16807) % 2147483647; return m.seed / 2147483647; }
  fresh(tf, seed) {
    this.sims = {};
    const open = [], closed = [{ sym: 'XAU/USD', side: 'Buy', lots: '0.05', p: 71, why: 'target hit', at1: '14:12' }, { sym: 'GBP/USD', side: 'Buy', lots: '0.10', p: -29, why: 'stop loss hit', at1: '09:38' }];
    MARKETS.forEach((k, n) => {
    this.sim = this.sims[k.key] = { ...this.blank(k, tf, (seed + n * 101) * 7919 + 13) };
    while (this.sim.i < 240 || this.sim.path.length) { const m = this.sim; this.clock = (((871 - (241 - m.i) * m.mins) % 1440) + 1440) % 1440; this.step(open, closed, false); }
    });
    for (const k of MARKETS) { const m = this.sim = this.sims[k.key]; if (m.setup && this.against(m.setup.dir, true)) this.cancel(this.against(m.setup.dir, true)); }
    return { open, closed };
  }
  // Fair made-up prices: every step is a coin flip, so the preview does not lean for or against the bot.
  // Quiet and busy spells take turns, and paired markets share most of their moves, one a candle later.
  blank(k, tf, seed) { return { ...k, tf, seed, A: k.A * { '1m': 1, '5m': 2, '15m': 3.4, '1h': 6.7 }[tf], mins: { '1m': 1, '5m': 5, '15m': 15, '1h': 60 }[tf], price: k.base, i: -1, c: [], gaps: [], setup: null, sweep: null, log: [], note: null, dir: 1, kind: 'drift', left: 3, path: [], dom: null }; }
  // A pair added while running gets the same amount of history, and ends on the same candle as the others.
  addPair(key) {
    if (this.live) return this.askPair('add', key);
    const s = this.state, k = MORE.find((x) => x.key === key), was = this.sim, clock = this.clock, g = this.sims.gold;
    if (!k || (s.added || []).includes(key)) return;
    for (const x of [k, MORE.find((x) => x.key === k.pal)].sort((a, b) => !!(a && a.lead) - !!(b && b.lead))) {
      if (!x || this.sims[x.key]) continue; // the partner is only there to compare with, so it stays off
      const m = this.sims[x.key] = this.sim = this.blank(x, s.tf, (Math.floor(clock) + MARKETS.length * 101) * 7919 + 13), done = 9 - g.path.length; m.i = g.i - 241; MARKETS.push(x);
      while (m.i < g.i - 1 || m.path.length) { this.clock = (((clock - (g.i - m.i) * m.mins) % 1440) + 1440) % 1440; this.step([], [], false); }
      this.clock = clock; for (let n = 0; n < done; n++) this.step([], [], false);
      if (m.setup) { m.setup.g.used = true; m.setup = null; }
    }
    this.sim = was;
    this.setState({ added: [...(s.added || []), key], on: { ...s.on, [key]: true }, addOpen: false, addText: '', addMsg: k.name + ' added under ' + this.groupOf(k) + ' and switched on.' + (k.pal ? '' : ' It has no partner market, so the bot skips that check for it.') });
  }
  // What the typed text finds. Anything not on the list can still be added as it was typed.
  findPairs(s) {
    const text = (s.addText || '').trim(), t = plain(text), left = MORE.filter((k) => !s.added.includes(k.key)), fx = fxPair(text), core = t && [...MARKETS.filter((k) => CORE.includes(k.key)), ...MORE.filter((k) => s.added.includes(k.key))].find((k) => same(k, t) || (fx && same(k, plain(fx.name))));
    if (!t) return { list: left, own: null, note: '' };
    const rank = (k) => same(k, t) ? 2 : plain(k.name).startsWith(t) || plain(k.sym).startsWith(t) ? 1 : 0;
    const hit = left.filter((k) => plain(k.name).includes(t) || plain(k.sym).includes(t) || (fx && same(k, plain(fx.name)))).sort((a, b) => rank(b) - rank(a)), exact = hit.some((k) => same(k, t) || (fx && same(k, plain(fx.name))));
    if (core) return { list: hit, own: null, note: core.name + ' is already in your charts.' };
    if (exact) return { list: hit, own: null, note: '' };
    if (this.live) return { list: hit, own: null, note: hit.length ? '' : s.symWait ? 'Loading the list from MetaTrader 5.' : 'Your broker has nothing called "' + text + '".' };
    if (t.length < 2 || text.length > 20) return { list: hit, own: null, note: hit.length ? '' : t.length < 2 ? 'Type at least 2 letters or numbers.' : 'That is too long for a symbol.' };
    return { list: hit, note: '', own: fx || { key: 'own' + t.toLowerCase(), group: 'Your own symbols', name: text, sym: 'made-up price', base: 100, A: 0.03, val: 100, dec: 2, spread: '0.03', pal: null } };
  }
  addOwn(k) { if (!MORE.some((x) => x.key === k.key)) MORE.push(k); this.addPair(k.key); }
  dropPair(key) {
    if (this.live) return this.askPair('drop', key);
    const s = this.state, k = MORE.find((x) => x.key === key), on = { ...s.on };
    if (s.open.some((t) => t.mk === key)) { this.setState({ addMsg: 'Close the open ' + k.name + ' trade first, then remove it.' }); return; }
    delete on[key]; this.setState({ on, added: s.added.filter((x) => x !== key), view: s.view === key ? 'gold' : s.view, addMsg: k.name + ' removed.' });
  }
  groupOf(k) { return k.group || (['gold', 'sil'].includes(k.key) ? 'Metals' : ['nas', 'spx', 'dow'].includes(k.key) ? 'Indices' : 'Currencies'); }
  // ---- projection: ten candles drawn from the last candles' size and the way the bot leans. A guess for the eye only: no trade ever uses it. ----
  project(m, s, lean) {
    const past = m.c.slice(-21, -1), avg = (f) => past.reduce((a, c) => a + f(c), 0) / past.length, body = avg((c) => Math.abs(c.c - c.o)), wick = Math.max(0, avg((c) => c.h - c.l) - body) / 2, t = s.open.find((x) => x.mk === m.key), u = m.setup;
    const dir = t ? t.dir : u ? u.dir : lean || 0, goal = t ? t.targetN : u ? u.target : null, dice = (n) => { const x = Math.sin((m.i + 1) * 12.9898 + n * 78.233 + m.base) * 43758.5453; return (x - Math.floor(x)) * 2 - 1; }, out = [];
    let p = m.price, back = !!u && !t;
    for (let n = 0; n < 10; n++) {
      const way = back ? Math.sign(u.entry - p) : dir, o = p; let c = o + way * body * 0.45 + dice(n) * body * 0.9;
      if (back && (c - u.entry) * u.dir <= 0) { c = u.entry; back = false; }
      if (goal != null && dir && (c - goal) * dir > 0) c = goal;
      out.push({ o, c, h: Math.max(o, c) + wick * (0.6 + 0.4 * dice(n + 20)), l: Math.min(o, c) - wick * (0.6 + 0.4 * dice(n + 40)) }); p = c;
    }
    return { list: out, dir };
  }
  planCandle() {
    const m = this.sim, r = () => this.rnd(), A = m.A, bell = () => (r() + r() + r() + r() - 2) * 1.73;
    if (m.left-- <= 0) { m.busy = !m.busy; m.left = m.busy ? 1 + Math.floor(r() * 4) : 4 + Math.floor(r() * 8); }
    const o = m.price, x = m.lead && this.sims[m.lead], q = x && x.c.find((d) => d.i === m.i + 1 - m.lag);
    const share = q ? (q.c - q.o) * A / x.A * 0.8 / 9 : 0, size = A * (m.busy ? 0.44 : 0.22) * (q ? 0.6 : 1);
    m.path = [];
    for (let n = 0, p = o; n < 9; n++) m.path.push(p += share + bell() * size);
    m.i++; m.c.push({ i: m.i, o, c: o, h: o, l: o }); if (m.c.length > 420) m.c.shift();
  }

  // ---- the strategy ----
  bias(x) { const m = x || this.sim, w = m.sweep; return w && m.i - w.i < 45 ? w.dir : 0; }
  // Paired market: which way was it last swept, did it skip our sweep (SMT), and who moves first?
  pair() {
    const m = this.sim, x = this.sims[m.pal];
    if (!x || Math.abs(x.i - m.i) > 1) return { x, dir: 0, smt: false };
    const w = m.sweep, smt = !!w && m.i - w.i > 3 && m.i - w.i < 45 && !(x.sweeps || []).some((v) => v.dir === w.dir && Math.abs(v.i - w.i) <= 3);
    return { x, dir: this.bias(x), smt };
  }
  lag() {
    if (!this.sims[this.sim.pal]) return { k: 0, v: -2 };
    const m = this.sim, x = this.sims[m.pal], mv = (s) => new Map(s.c.slice(-90, -1).map((d) => [d.i, d.c - d.o])), a = mv(m), b = mv(x);
    let best = { k: 0, v: -2 };
    for (let k = -3; k <= 3; k++) {
      let xy = 0, xx = 0, yy = 0;
      for (const [i, p] of a) { const q = b.get(i - k); if (q != null) { xy += p * q; xx += p * p; yy += q * q; } }
      const v = xy / (Math.sqrt(xx * yy) || 1); if (v > best.v) best = { k, v };
    }
    return best;
  }
  // Bigger timeframe: build its candles from the small ones and read their direction.
  big() {
    const m = this.sim, f = BIG[m.tf][0], g = [];
    for (const d of m.c) {
      const n = Math.floor(d.i / f), t = g[g.length - 1];
      if (t && t.n === n) { t.h = Math.max(t.h, d.h); t.l = Math.min(t.l, d.l); t.c = d.c; } else g.push({ n, o: d.o, h: d.h, l: d.l, c: d.c });
    }
    const done = g.slice(0, -1), z = done[done.length - 1], y = done[done.length - 4], move = z && y ? z.c - y.c : 0;
    let inv = 0, at = -1;
    for (let k = 1; k < done.length - 1; k++) {
      const a = done[k - 1], b = done[k + 1], d = b.l > a.h ? 1 : b.h < a.l ? -1 : 0;
      if (!d) continue;
      for (let j = k + 2; j < done.length; j++) if (d > 0 ? done[j].c < a.h : done[j].c > a.l) { if (j >= at) { at = j; inv = -d; } break; }
    }
    return { g, inv, dir: inv || (Math.abs(move) < m.A * 3.5 ? 0 : move > 0 ? 1 : -1) };
  }
  // Power of 3: a tight range (accumulation), then the push that swept it (manipulation).
  po3(d, level) {
    const m = this.sim, c = m.c, e = c.length - 1, lim = m.A * 5;
    for (let leg = 1; leg <= 10; leg++) {
      let hi = -Infinity, lo = Infinity, n = 0;
      for (let k = e - leg; k >= 0 && n < 40; k--, n++) { const h = Math.max(hi, c[k].h), l = Math.min(lo, c[k].l); if (h - l > lim) break; hi = h; lo = l; }
      if (n >= 10 && (d > 0 ? level < lo : level > hi)) return { a: c[e - leg - n + 1].i, b: c[e - leg].i, hi, lo };
    }
    return null;
  }
  // Change in state of delivery: the opening price of the push into the sweep. Closing back past it confirms the turn.
  turn(d) {
    const c = this.sim.c, opp = (x) => (x.c - x.o) * d < 0; let e = c.length - 1;
    while (e > c.length - 4 && !opp(c[e])) e--;
    if (!opp(c[e])) return c[c.length - 1].o;
    while (e > 0 && opp(c[e - 1])) e--;
    return c[e].o;
  }
  // Low resistance liquidity: three or more stacked lows (or highs) that one sweep runs through.
  stacked(d, p) {
    const c = this.sim.c, v = c.map((x) => (d > 0 ? x.l : -x.h)), q = d > 0 ? p : -p; let n = 0, last = Infinity;
    for (let k = c.length - 3; k > Math.max(0, c.length - 42); k--) if (v[k] < v[k - 1] && v[k] <= v[k + 1]) { if (v[k] >= last || v[k] <= q) break; last = v[k]; n++; }
    return n >= 3;
  }
  // Turtle soup: were two or more nearly equal lows (or highs) swept? If so, the far side of the range is the target.
  equal(d, p) {
    const m = this.sim, c = m.c.slice(-61, -1), v = c.map((x) => (d > 0 ? x.l : -x.h)), q = d > 0 ? p : -p, low = Math.min(...v); let n = 0, last = -9;
    for (let k = 1; k < v.length - 1; k++) if (v[k] <= v[k - 1] && v[k] <= v[k + 1] && v[k] >= q && v[k] - low <= m.A * 0.4 && k - last > 3) { n++; last = k; }
    return n < 2 ? null : d > 0 ? Math.max(...c.map((x) => x.h)) : Math.min(...c.map((x) => x.l));
  }
  // Did the swept price reach a gap or an old high or low on the bigger timeframe?
  level(d, p) {
    const m = this.sim, g = this.big().g.slice(0, -1), near = m.A; let early = '';
    for (let k = g.length - 2; k >= 1; k--) {
      const x = g[k - 1], y = g[k], z = g[k + 1];
      // Dug into the gap but short of halfway: engineered liquidity, so it does not count yet.
      if (d > 0 ? z.l > x.h && p <= z.l && p >= x.h - near : z.h < x.l && p >= z.h && p <= x.l + near) {
        if (d > 0 ? p <= (z.l + x.h) / 2 : p >= (z.h + x.l) / 2) return 'gap';
        early = 'early';
      }
      if (d > 0 ? y.l < x.l && y.l < z.l && Math.abs(p - y.l) <= near * 2 : y.h > x.h && y.h > z.h && Math.abs(p - y.h) <= near * 2) return d > 0 ? 'old low' : 'old high';
    }
    return early;
  }
  // Once a setup is held, the paired market must confirm its turn (CSD) to count.
  against(d, held) {
    const m = this.sim, p = this.pair();
    if (p.dir && p.dir !== d && (!held || p.x.sweep.csd)) return p.x.name + ' points the other way';
    if (this.big().dir === -d) return 'the ' + BIG[m.tf][1] + ' points the other way';
    return '';
  }
  // Two things got in each other's way: kept for every chart, not only the one on screen.
  clash(text) {
    this.say('Collision: ' + text, '#ff5a50');
    this.state.clashes = [{ time: hhmm(this.clock), name: this.sim.name, text }, ...(this.state.clashes || [])].slice(0, 20);
  }
  say(text, color) { const m = this.sim; m.log.unshift({ time: hhmm(this.clock), text, color: color || '#fff' }); m.log.length = Math.min(m.log.length, 12); }
  word(d) { return d > 0 ? 'buy' : 'sell'; }
  session(s) { return HOURS.filter((h) => s.hours[h.key] && this.clock >= h.a - (h.prep || 0) && this.clock < h.b); }
  // Before the open the bot only finds and holds setups.
  waiting(s) { const x = this.session(s); return x.length > 0 && x.every((h) => this.clock < h.a); }
  nextCandle(s) {
    const t = (this.clock + this.sim.mins) % 1440, live = HOURS.filter((h) => s.hours[h.key]);
    this.clock = t;
    if (!live.length || this.session(s).length) return;
    const next = live.map((h) => ({ h, wait: (h.a - (h.prep || 0) - t + 1440) % 1440 })).sort((x, y) => x.wait - y.wait)[0].h;
    for (const k of MARKETS) { this.sim = this.sims[k.key]; if (this.sim.setup) this.cancel('the session ended'); }
    this.clock = next.a - (next.prep || 0);
    for (const k of MARKETS) { this.sim = this.sims[k.key]; if (s.on[k.key]) this.say(next.prep ? 'Getting ready for ' + next.name : next.name + ', trading hours started', '#fff'); }
  }
  rank(g) { return g.kind === 'ob' ? 0 : g.kind === 'rb' ? 4 : g.bpr ? 1 : g.flip ? 2 : 3; }
  zone(g) { return g.kind === 'rb' ? 'rejection block' : g.kind === 'ob' ? (g.flip ? 'breaker' : 'order block') : 'gap'; }
  // Last run of opposite candles before the turn, confirmed by a body close past its opening price.
  orderBlock() {
    const m = this.sim, d = this.bias(), w = m.sweep, c = m.c, z = c[c.length - 1];
    if (!d || m.i - w.i > 14) return;
    const opp = (x) => (x.c - x.o) * d < 0;
    let e = c.length - 1; if (opp(z)) return;
    while (e >= 0 && !opp(c[e]) && m.i - c[e].i < 10) e--;
    if (e < 1 || !opp(c[e])) return;
    let b = e; while (b > 0 && opp(c[b - 1]) && e - b < 5) b--;
    const run = c.slice(b, e + 1), first = run[0], end = run[run.length - 1];
    if (end.i < w.i - 2 || m.ob === first.i || (z.c - first.o) * d <= 0) return;
    if (!m.gaps.some((g) => !g.kind && g.dir === d && !g.flip && g.i >= end.i)) return;
    const far = d > 0 ? Math.min(...run.map((x) => x.l)) : Math.max(...run.map((x) => x.h));
    m.ob = first.i;
    m.gaps.push({ kind: 'ob', dir: d, lo: Math.min(far, first.o), hi: Math.max(far, first.o), edge: far, i: first.i + 1, mark: m.i });
    this.say('Order block confirmed at ' + this.f2(first.o), '#ffd21f');
  }
  // Price rejects a gap past halfway, then the next candle our way leaves a wick: that wick is the block.
  rejection() {
    const m = this.sim, d = this.bias(), z = m.c[m.c.length - 1], wick = d > 0 ? z.o - z.l : z.h - z.o;
    if (!d || (z.c - z.o) * d <= 0 || wick < m.A * 0.3) return;
    const g = m.gaps.find((x) => !x.kind && x.dir === d && x.half != null && !x.rb && x.shut == null && m.i > x.half && m.i - x.half <= 6 && (d > 0 ? z.c > x.lo : z.c < x.hi));
    if (!g) return;
    const far = d > 0 ? z.l : z.h; g.rb = true;
    m.gaps.push({ kind: 'rb', dir: d, lo: Math.min(far, z.o), hi: Math.max(far, z.o), edge: far, i: m.i, mark: m.i });
    this.say('Rejection block formed at ' + this.f2(z.o), '#ffd21f');
  }
  // Untouched swing highs or lows, where stops are likely resting.
  pool(d, entry, risk) {
    const c = this.sim.c, far = [], e = this.sim.sweep.eq, r = e == null ? 0 : (e - entry) * d;
    if (r >= risk * 2 && r <= risk * 8) return e;
    let best = null;
    for (let i = c.length - 1; i >= 3; i--) {
      const v = d > 0 ? c[i].h : -c[i].l;
      if (best != null && v <= best) continue;
      best = v;
      if (i < c.length - 3 && [1, 2, 3].every((k) => (d > 0 ? c[i - k].h : -c[i - k].l) < v)) far.push(d > 0 ? c[i].h : c[i].l);
    }
    for (const k of this.sim.keys || []) if (k.d === d && !k.taken && !c.some((x) => (d > 0 ? x.h > k.p : x.l < k.p))) far.push(k.p);
    const ok = far.filter((p) => (p - entry) * d >= risk * 2 && (p - entry) * d <= risk * 8);
    return ok.length ? ok.reduce((a, b) => ((a - b) * d > 0 ? b : a)) : undefined;
  }
  hold(g) {
    const m = this.sim, entry = g.kind !== 'ob' ? (g.hi + g.lo) / 2 : g.dir > 0 ? g.hi : g.lo, w = m.sweep.level, safe = g.kind !== 'rb' && (entry - w) * g.dir > 0 && Math.abs(entry - w) < m.A * 7 ? w : g.edge, stop = safe - g.dir * m.A * 0.2, risk = Math.abs(entry - stop), liq = this.pool(g.dir, entry, risk), target = liq ?? entry + g.dir * 4 * risk;
    m.setup = { g, sweep: m.sweep, at: m.i, dir: g.dir, entry, stop, target, liq: liq != null }; m.note = null;
    this.say('Holding a ' + this.word(g.dir) + ' setup at the ' + this.zone(g) + ', ' + this.f2(entry), '#ffd21f');
  }
  cancel(why) { const m = this.sim; this.say('Cancelled the ' + this.word(m.setup.dir) + ' setup: ' + why, '#ff5a50'); m.setup.g.used = true; m.note = { text: why, until: m.i + 4 }; m.setup = null; }
  f2(n) { const d = this.sim.dec; return n.toLocaleString('en-US', { minimumFractionDigits: d, maximumFractionDigits: d }); }
  onClose(gold, on, live) {
    const m = this.sim, k = m.c.length, z = m.c[k - 1];
    for (const g of m.gaps) {
      if (g.shut != null || g.i === m.i || g.flip) continue;
      if (g.dir > 0 ? z.c < g.lo : z.c > g.hi) {
        if (g.kind === 'rb') { g.filled = true; continue; }
        g.half = null; g.rb = false;
        g.dir = -g.dir; g.edge = g.dir > 0 ? g.lo : g.hi; g.flip = true; g.filled = false; g.used = false; g.touched = false; g.mark = m.i;
        if (on) this.say(g.kind === 'ob' ? 'Closed through an order block, now a ' + this.word(g.dir) + ' breaker' : 'Closed through a gap, box flips to a ' + this.word(g.dir) + ' gap', g.dir > 0 ? '#3ddc6b' : '#ff5a50');
      }
    }
    for (const g of m.gaps) if (g.filled && g.shut == null) { g.shut = m.i; if (on) this.say(g.kind ? (g.kind === 'ob' ? 'Order' : 'Rejection') + ' block used up, box off' : 'Gap filled, box off', '#b5b5b5'); }
    if (k > 14) {
      const old = m.c.slice(-13, -1), lo = Math.min(...old.map((d) => d.l)), hi = Math.max(...old.map((d) => d.h));
      const d = z.l < lo && z.c > lo ? 1 : z.h > hi && z.c < hi ? -1 : 0;
      if (d) {
        { const p = d > 0 ? z.l : z.h; m.sweep = { i: m.i, dir: d, level: p, hit: this.level(d, p), po3: this.po3(d, p), turn: this.turn(d), lrl: this.stacked(d, p), eq: this.equal(d, p), took: (m.keys || []).filter((k) => k.d === -d && (k.p - p) * d >= 0 && (k.p - p) * d <= m.A * 4).map((k) => k.name)[0] || '' }; } m.sweeps = [...(m.sweeps || []), m.sweep].slice(-12);
        if (on) this.say(d > 0 ? 'Low swept, now looking for buys' : 'High swept, now looking for sells', '#fff');
      }
    }
    if (m.sweep && !m.sweep.csd && (z.c - m.sweep.turn) * m.sweep.dir > 0) m.sweep.csd = true;
    if (m.setup && m.sweep.csd && m.setup.dir !== m.sweep.dir) this.cancel(m.sweep.dir > 0 ? 'price turned up' : 'price turned down');
    if (!on) return;
    if (k >= 3) {
      const a = m.c[k - 3], min = m.A * 0.3;
      let g = null;
      if (z.l - a.h > min) g = { dir: 1, lo: a.h, hi: z.l, edge: a.l };
      else if (a.l - z.h > min) g = { dir: -1, lo: z.h, hi: a.l, edge: a.h };
      if (g) {
        // Two opposite gaps overlapping: a balanced price range, the strongest kind.
        const x = m.gaps.find((x) => !x.kind && x.shut == null && (x.flip ? x.dir === g.dir : x.dir !== g.dir) && Math.min(x.hi, g.hi) - Math.max(x.lo, g.lo) > m.A * 0.15);
        if (x) { g.lo = Math.max(x.lo, g.lo); g.hi = Math.min(x.hi, g.hi); g.bpr = true; }
        g.i = g.mark = m.i; m.gaps.push(g);
        this.say('Found a ' + this.word(g.dir) + (g.bpr ? ' overlap (BPR), ' : ' gap, ') + this.f2(g.lo) + ' to ' + this.f2(g.hi), g.dir > 0 ? '#3ddc6b' : '#ff5a50');
      }
    }
    this.orderBlock(); this.rejection();
    if (m.setup) { const no = this.against(m.setup.dir, true); if (no) this.cancel(no); }
    if (!gold || live) {
      const t = this.bias(), g = t && [...m.gaps].sort((a, b) => this.rank(a) - this.rank(b) || b.mark - a.mark).find((x) => x.dir === t && !x.used && !x.touched && x.shut == null && x.mark >= m.sweep.i - 1 && (t > 0 ? z.c > x.hi : z.c < x.lo));
      const last = [...m.gaps].sort((a, b) => b.mark - a.mark)[0];
      const u = m.setup;
      if (g && last.dir === t && !(u && (u.dir !== t || (this.rank(g) >= this.rank(u.g) && u.sweep === m.sweep)))) {
        const no = this.against(t) || (!m.sweep.hit ? 'the sweep did not reach a higher timeframe level' : m.sweep.hit === 'early' ? 'engineered liquidity, the ' + BIG[m.tf][1] + ' gap was not reached halfway' : !g.kind && !m.sweep.csd ? 'price has not closed back past the push yet (CSD)' : '');
        if (gold) {
          if (!no && m.met !== gold.id + t) { m.met = gold.id + t; this.clash('new ' + this.word(t) + ' setup while already in a ' + this.word(gold.dir) + ' trade. Kept the trade, left the setup.'); }
        } else if (!no) this.hold(g);
        else if (!gold && m.skip !== g.mark) { m.skip = g.mark; this.say('Skipped a ' + this.word(t) + ' ' + this.zone(g) + ': ' + no, '#b5b5b5'); }
      }
    }
  }
  // ---- bot perks: learn from wins, and news ----
  kindOf(g) { return g.kind === 'rb' ? 'rb' : g.kind === 'ob' ? (g.flip ? 'brk' : 'ob') : g.bpr ? 'bpr' : g.flip ? 'flip' : 'gap'; }
  // Judged only after enough trades. It can only cut size on losers, never go above the risk setting.
  // ---- trade study (preview only so far): which groups of trades win or lose. Learned on the older trades, then checked on the newest 30%. ----
  study() {
    if (this.found || this.live) return this.found;
    const T = STUDY, cut = Math.floor(T.length * 0.7), old = T.slice(0, cut), late = T.slice(cut);
    const sum = (list) => { const n = list.length, avg = n ? list.reduce((a, t) => a + t.r, 0) / n : 0, sd = n > 1 ? Math.sqrt(list.reduce((a, t) => a + (t.r - avg) ** 2, 0) / (n - 1)) : 0; return { n, avg, won: list.filter((t) => t.r > 0).length, err: n > 1 ? sd / Math.sqrt(n) : 9 }; };
    const base = sum(old), rows = STUDY_BY.flatMap(([by, , names]) => Object.entries(names).map(([key, name]) => {
      const mine = (l) => l.filter((t) => t[by] === key), a = sum(mine(old)), b = sum(mine(late)), all = sum(mine(T)), sure = a.n >= 30 && Math.abs(a.avg) > 1.6 * a.err && (a.avg < 0 || a.avg - base.avg > a.err), // a winner must also beat the average trade
        side = sure ? Math.sign(a.avg) : 0;
      return { by, key, name, all, old: a, late: b, side, held: !!side && b.n >= 10 && Math.sign(b.avg) === side };
    }));
    const weak = rows.filter((r) => r.side < 0), kept = late.filter((t) => !weak.some((r) => t[r.by] === r.key));
    return this.found = { rows, all: sum(T), old: old.length, late: sum(late), kept: sum(kept) };
  }
  // Why the study would hold back this setup right now, or nothing.
  studyWeak(g) {
    const m = this.sim, now = { kind: this.kindOf(g), mk: m.key, dir: g.dir > 0 ? 'buy' : 'sell', at: (HOURS.find((h) => h.key !== 'any' && this.clock >= h.a && this.clock < h.b) || {}).key };
    return this.study().rows.filter((r) => r.side < 0 && r.held && now[r.by] === r.key).map((r) => r.name);
  }
  studyView(s) {
    if (s.tab !== 'study' || this.live && !s.ai) return { isStudy: false };
    const f = this.study(), by = s.stBy || 'kind', act = s.study || 'show', per = (x) => this.money(x * 100, true), tone = (x) => x > 0 ? '#3ddc6b' : '#ff5a50', top = Math.max(...f.rows.map((r) => Math.abs(r.all.avg)), 0.1);
    const say = (r) => r.held ? (r.side > 0 ? 'Wins' : 'Loses') : r.side ? 'Did not repeat' : r.old.n < 30 ? 'Not enough trades' : 'Too close to call', pick = (side) => f.rows.filter((r) => r.held && r.side === side).sort((a, b) => side * (b.all.avg - a.all.avg)).map((r) => ({ name: r.name, sub: STUDY_BY.find((x) => x[0] === r.by)[1] + ', ' + r.all.n + ' trades', v: per(r.all.avg) }));
    const btn = (on) => ({ on, bg: on ? '#ffd21f' : '#262626', fg: on ? '#0d0d0d' : '#fff' }), good = pick(1), bad = pick(-1);
    return { isStudy: true, stFrom: this.live ? 'What wins and what loses, from ' + f.mine + (f.mine === 1 ? ' trade' : ' trades') + ' the bot made and ' + f.tests + ' from your backtests.' : 'What wins and what loses, from ' + f.all.n + ' made-up trades.', stEmpty: !f.all.n, stAny: !!f.all.n, stReady: f.old >= 30 && f.late.n >= 10, stSmall: !(f.old >= 30 && f.late.n >= 10), stBack: () => this.setState({ tab: 'back' }), stGood: good, stBad: bad, stNoGood: !good.length, stNoBad: !bad.length,
      stTabs: STUDY_BY.map(([k, name]) => ({ name, ...btn(by === k), go: () => this.setState({ stBy: k }) })),
      stRows: f.rows.filter((r) => r.by === by).sort((a, b) => b.all.avg - a.all.avg).map((r) => { const w = Math.min(50, Math.abs(r.all.avg) / top * 50); return { name: r.name, sub: r.all.won + ' of ' + r.all.n + ' won', v: per(r.all.avg), color: tone(r.all.avg), left: (r.all.avg > 0 ? 50 : 50 - w) + '%', w: w + '%', fade: r.held ? 1 : 0.4, say: say(r), sayFg: r.held ? tone(r.side) : '#a3a3a3' }; }),
      stActs: [['show', 'Only show me', 'Changes nothing in how the bot trades.'], ['half', 'Trade weak ones smaller', 'Setups in a losing group get half size.'], ['skip', 'Skip weak ones', 'Setups in a losing group are not traded.']].map(([k, name, text]) => ({ name, text, on: act === k, edge: act === k ? '#ffd21f' : '#4a4a4a', dot: act === k ? '#ffd21f' : 'transparent', go: () => this.setState({ study: k }) })),
      stTest: [['Every trade', f.late], ['Without the weak ones', f.kept]].map(([k, x]) => ({ k, n: x.n + ' trades', v: per(x.avg), color: tone(x.avg) })), stOld: f.old, stNew: f.late.n };
  }
  verdict(key) { const x = (this.state.lessons || {})[key]; return !x || x.n < ENOUGH ? 0 : x.r < 0 ? -1 : 1; }
  losing(g) { return [this.kindOf(g), this.sim.key].filter((k) => this.verdict(k) < 0).map((k) => KINDS[k] || this.sims[k].name); }
  learnFrom(t, p) {
    const risk = Math.abs(t.entryN - t.stop0) * t.size * this.sim.val, all = { ...this.state.lessons }; if (!risk || !t.kind) return;
    for (const k of [t.kind, t.mk]) { const x = all[k] || { n: 0, w: 0, r: 0 }; all[k] = { n: x.n + 1, w: x.w + (p > 0 ? 1 : 0), r: x.r + p / risk }; }
    this.state.lessons = all;
  }
  newsNow(mk, s) { return NEWS.find((n) => (!n.on || n.on.includes(mk)) && this.clock >= n.t - s.newsPre && this.clock < n.t + s.newsPost); }
  // ---- bot perks: break-even and trailing stop, in account money. The stop only ever moves in the trade's favour. ----
  perks(t, p, s) {
    const m = this.sim, risk = Math.abs(t.entryN - t.stop0), each = t.size * m.val, up = (p - t.entryN) * t.dir * each, better = (x) => (x - t.stopN) * t.dir > risk * 0.001;
    let to = null, how = '';
    if (t.be && up >= s.beAt && better(t.entryN)) { to = t.entryN; how = 'Break-even: stop moved to entry'; }
    if (t.trail && up >= s.trailAt) { const x = p - t.dir * s.trailGap / each; if (better(x) && (to == null || (x - to) * t.dir > 0)) { to = x; how = t.trailed ? '' : 'Trailing stop started'; } }
    if (to == null) return t;
    if (how) this.say(how + ' at ' + this.f2(to), '#3ddc6b');
    return this.stopTo(t, to, m, how.startsWith('Break') ? t.trailed : true);
  }
  stopTo(t, x, m, trailed) { return { ...t, stopN: x, sl: this.f2(x), trailed: !!trailed, atStop: Math.round((x - t.entryN) * t.dir * t.size * m.val * 100) / 100 }; }
  stopWhy(t) { const d = (t.stopN - t.entryN) * t.dir; return t.stopN === t.stop0 ? 'stop loss hit' : d === 0 ? 'stopped at entry' : 'trailing stop hit'; }
  step(open, closed, live, s) {
    const m = this.sim, on = !live || (s.running && !!s.on[m.key] && this.session(s).length > 0);
    if (!m.path.length) this.planCandle();
    const from = m.price, p = m.price = m.path.shift(), c = m.c[m.c.length - 1];
    c.c = p; c.h = Math.max(c.h, p); c.l = Math.min(c.l, p);
    let k = open.findIndex((t) => t.mk === m.key);
    if (k >= 0) {
      open[k] = this.perks(open[k], p, s || this.state);
      const t = open[k], stopped = (p - t.stopN) * t.dir <= 0, won = (p - t.targetN) * t.dir >= 0;
      const at = stopped ? t.stopN : won ? t.targetN : p;
      open[k] = { ...t, now: this.f2(at), p: Math.round((at - t.entryN) * t.dir * t.size * m.val * 100) / 100 };
      if (stopped || won) {
        if (live) this.learnFrom(t, open[k].p);
        closed.unshift({ ...open[k], exit: this.f2(at), at1: hhmm(this.clock), why: won ? 'target hit' : this.stopWhy(t) }); open.splice(k, 1);
        const w = won ? 'target hit' : this.stopWhy(t), g = (at - t.entryN) * t.dir; this.say(w[0].toUpperCase() + w.slice(1) + ', trade closed' + (g > 0 ? ' in profit' : ''), g > 0 ? '#3ddc6b' : g < 0 ? '#ff5a50' : '#fff');
      }
    }
    if (!on && m.setup) { m.setup.g.used = true; m.setup = null; this.say(s.running ? (s.on[m.key] ? 'Outside trading hours, setup dropped' : 'Chart switched off, setup dropped') : 'Bot stopped, setup dropped'); }
    const u = m.setup;
    if (u && (p - u.entry) * u.dir <= 0) {
      u.g.used = true;
      if (!live) m.setup = null;
      else {
        const dist = Math.abs(u.entry - u.stop), plan = startOf(s) * s.risk / 100, weak = [...(s.learn ? this.losing(u.g) : []), ...(s.study === 'half' ? this.studyWeak(u.g) : [])], cash = (plan > s.limit ? s.limit / 2 : plan) * (weak.length ? 0.5 : 1), size = Math.floor(cash / (dist * m.val) * 100) / 100, loss = Math.round(dist * size * m.val * 100) / 100;
        const day = closed.reduce((x, t) => x + t.p, 0) + open.reduce((x, t) => x + t.atStop, 0);
        const no = this.waiting(s) ? 'price got there before the open' : this.against(u.dir, true);
        const miss = (t) => { this.cancel(t); this.state.last = hhmm(this.clock) + ', ' + m.name + ': ' + t; };
        const nw = !s.news && this.newsNow(m.key, s);
        if (no) miss(no);
        else if (s.money && s.ask === 'each' && !u.ok) miss('price got there before you allowed it');
        else if (s.study === 'skip' && this.studyWeak(u.g).length) miss('Trade study says this loses: ' + this.studyWeak(u.g).join(', '));
        else if (nw) miss(nw.name + ' news at ' + hhmm(nw.t) + ', and Trade on news is off');
        else if (day - loss < -s.limit) miss('it could break the daily loss limit');
        else if (open.length >= s.max) { this.clash('price hit the ' + this.word(u.dir) + ' setup, but ' + open.length + (open.length === 1 ? ' trade is' : ' trades are') + ' already open, your maximum. Setup dropped.'); miss('max open trades reached'); }
        else if (size < 0.01) miss('risk per trade is too small');
        else {
          const other = open.find((t) => t.mk === m.pal && t.dir !== u.dir);
          if (other) this.clash('opened a ' + this.word(u.dir) + ' while a ' + this.word(other.dir) + ' on ' + this.sims[m.pal].name + ' is still open. They usually move together.');
          open.unshift({ id: m.key + m.i, kind: this.kindOf(u.g), mk: m.key, at: m.i, sym: m.sym, side: u.dir > 0 ? 'Buy' : 'Sell', dir: u.dir, size, lots: size.toFixed(2), entryN: u.entry, stopN: u.stop, stop0: u.stop, be: u.be ?? s.be, trail: u.trail ?? s.trail, trailed: false, targetN: u.target, entry: this.f2(u.entry), now: this.f2(p), sl: this.f2(u.stop), tp: this.f2(u.target), p: Math.round((p - u.entry) * u.dir * size * m.val * 100) / 100, atStop: -loss });
          this.say('Price hit the setup, entered a ' + this.word(u.dir) + (weak.length ? ' at half size. ' + weak.join(' and ') + (weak.length > 1 || KINDS[this.kindOf(u.g)] === weak[0] ? ' have' : ' has') + ' been losing' : ''), '#ffd21f'); m.setup = null; m.note = null;
        }
      }
    }
    for (const g of m.gaps) {
      if (g.mark === m.i) continue;
      if (g.dir > 0 ? p <= g.hi : p >= g.lo) g.touched = true;
      if (g.half == null && (g.dir > 0 ? p <= (g.lo + g.hi) / 2 : p >= (g.lo + g.hi) / 2)) g.half = m.i;
      if (g.dir > 0 ? p <= g.lo : p >= g.hi) g.filled = true;
    }
    m.gaps = m.gaps.filter((g) => (g.shut == null || m.i - g.shut < 2) && (m.i - g.mark < 42 || (m.setup && g === m.setup.g)));
    if (m.setup && (p - m.setup.target) * m.setup.dir >= 0) this.cancel('price reached the target without coming back');
    if (!m.path.length) this.onClose(open.find((t) => t.mk === m.key), on, live);
  }
  date() { const d = new Date(2026, 11, 30 + (this.day || 0)); return d.getDate() + ' ' + d.toLocaleString('en-GB', { month: 'short' }); }
  tick() {
    const s = this.state; this.setState((() => { const open = [...s.open], closed = [...s.closed]; let bank = s.bank, past = s.past || PAST; if (!this.sims.gold.path.length) { const was = this.clock; this.sim = this.sims.gold; this.nextCandle(s); if (this.clock < was) { past = [...closed.map((t) => ({ ...t, day: this.date() })), ...past].slice(0, 300); this.state.clashes = []; this.day = (this.day || 0) + 1; bank += closed.reduce((x, t) => x + t.p, 0); closed.length = 0; } } for (const k of MARKETS) { this.sim = this.sims[k.key]; this.step(open, closed, true, s); } return { open, closed, bank, past, n: s.n + 1 }; })());
  }

  // ---- zoom, stretch and scroll ----
  view(v) {
    const lim = (x, a, b) => Math.min(b, Math.max(a, x));
    this.setState((s) => ({ hover: null, zoom: Math.round(lim(v.zoom ?? s.zoom, 12, 160)), stretch: lim(v.stretch ?? s.stretch, 0.4, 8), back: Math.round(lim(v.back ?? s.back, 0, 220)) }));
  }
  press(e, kind) {
    try { e.currentTarget.setPointerCapture(e.pointerId); } catch (x) {}
    this.fingers = this.fingers || new Map(); this.fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    this.grab = { kind, width: e.currentTarget.getBoundingClientRect().width, x: e.clientX, y: e.clientY, gap: this.spread(), zoom: this.state.zoom, stretch: this.state.stretch, back: this.state.back };
  }
  spread() { const f = [...this.fingers.values()]; return f.length > 1 ? Math.max(20, Math.hypot(f[0].x - f[1].x, f[0].y - f[1].y)) : 0; }
  drag(e) {
    if (!this.fingers || !this.fingers.has(e.pointerId)) return;
    this.fingers.set(e.pointerId, { x: e.clientX, y: e.clientY });
    const g = this.grab, d = this.spread();
    if (g.kind === 'axis') this.view({ stretch: g.stretch * Math.exp((g.y - e.clientY) / 150) });
    else if (d && g.gap) this.view({ zoom: g.zoom * g.gap / d });
  }

  // ---- why is it trading, or not? ----
  // Preview only: the app replaces this with a real demo order.
  tryTrade() {
    this.setState({ trial: { busy: true } });
    setTimeout(() => this.setState({ trial: { ok: true, text: 'Preview only, nothing was sent. In the app, this opens the smallest demo trade and closes it straight away, then says if it worked.' } }), 900);
  }
  // Each perk has a main switch for everything, then its own switch on every held setup and open trade.
  perkView(s) {
    const was = this.sim;
    const sw = (on, label, flip) => ({ on, label: label + (on ? ', on' : ', off'), text: on ? 'On' : 'Off', bg: on ? '#ffd21f' : '#262626', fg: on ? '#0d0d0d' : '#fff', flip });
    const all = (key) => { for (const k of MARKETS) { const u = this.sims[k.key].setup; if (u) delete u[key]; } this.setState((q) => ({ [key]: !q[key], open: q.open.map((t) => ({ ...t, [key]: !q[key] })) })); if (this.live) this.perk({ all: key }); };
    // An amount counts only on Enter or Set: half-typed numbers must never move a live stop.
    const box = (name, key, min, cur = this.cur || '$', max = 1e6) => {
      const d = s.draft[key], n = d == null ? s[key] : Number(d.replace(/[^\d.-]/g, '') || NaN), bad = d != null && !(n >= min && n <= max), set = () => { if (d != null && !bad) this.setState((q) => ({ [key]: Math.round(n * 100) / 100, draft: { ...q.draft, [key]: null } })); };
      return { name, cur, label: name + (cur ? ', in ' + cur : ''), value: d == null ? '' + s[key] : d, type: (e) => { const v = e.target.value; this.setState((q) => ({ draft: { ...q.draft, [key]: v } })); }, key: (e) => { if (e.key === 'Enter') set(); if (e.key === 'Escape') this.setState((q) => ({ draft: { ...q.draft, [key]: null } })); },
        set, setLabel: 'Set: ' + name, wait: d != null && !bad && n !== s[key], bad, note: !bad ? '' : max < 1e6 ? 'Type a number from ' + min + ' to ' + max + '.' : 'Type an amount of ' + cur + min + ' or more.', edge: bad ? '#ff5a50' : d != null && n !== s[key] ? '#ffd21f' : '#7a7a7a' }; };
    const plan = (s.account ? s.account.balance : startOf(s)) * s.risk / 100, about = plan > s.limit ? s.limit / 2 : plan;
    const held = MARKETS.filter((k) => s.on[k.key] && this.sims[k.key].setup);
    const cards = [
      { name: 'Break-even stop', text: 'Moves the stop loss to your entry price once the trade is far enough in profit. After that, the trade should close at entry or better.', sw: sw(s.be, 'Break-even stop for all trades', () => all('be')), sets: [box('Move to entry when profit reaches', 'beAt', 1)] },
      { name: 'Trailing stop', text: 'The stop loss follows price as the trade goes your way, and locks in profit. It never moves back.', sw: sw(s.trail, 'Trailing stop for all trades', () => all('trail')), sets: [box('Start when profit reaches', 'trailAt', 0), box('Stay behind price by', 'trailGap', 1)] },
      { name: 'Learn from wins', text: 'The bot keeps score of every trade. Winning setups and charts keep their full size. Losing ones get half size. It never risks more than your setting. Changes new trades only.', sw: sw(s.learn, 'Learn from wins', () => this.setState({ learn: !s.learn })), sets: [],
        head: 'What it has learned so far', facts: Object.entries(s.lessons).map(([k, x]) => { const v = this.verdict(k); return { name: KINDS[k] || x.name || this.sims[k].name, sub: x.w + ' of ' + x.n + ' won', v: v > 0 ? 'Winning, full size' : v < 0 ? 'Losing, half size' : 'Learning, ' + x.n + ' of ' + ENOUGH + ' trades', color: v > 0 ? '#3ddc6b' : v < 0 ? '#ff5a50' : '#fff' }; }), none: Object.keys(s.lessons).length ? '' : 'Nothing yet. It needs ' + ENOUGH + ' closed trades of a kind before it judges it.', act: Object.keys(s.lessons).length ? 'Forget and start again' : '', go: () => { if (this.live) this.forget(); this.setState({ lessons: {} }); } },
      { name: 'Trade on news', text: 'On: the bot trades through big news as normal. Off: it opens no new trades around big news. Open trades keep running with their stop loss.', sw: sw(s.news, 'Trade on news', () => this.setState({ news: !s.news })), sets: [box('When off, stop this many minutes before', 'newsPre', 0, '', 240), box('Start again this many minutes after', 'newsPost', 0, '', 240)],
        none: s.newsBad || (NEWS.length ? '' : 'No big news today.'), head: s.account ? 'Big news today, London time' : 'Big news today, London time (made-up)', facts: NEWS.map((n) => ({ name: hhmm(n.t) + ' ' + n.name, sub: n.on ? n.on.filter((k) => this.sims[k] && (CORE.includes(k) || s.added.includes(k))).map((k) => this.sims[k].name).join(', ') : 'All charts', v: this.clock >= n.t + s.newsPost ? 'Passed' : this.clock < n.t - s.newsPre ? 'Coming up' : s.news ? 'Now, still trading' : 'Now, paused', color: this.clock >= n.t + s.newsPost ? '#b5b5b5' : this.clock < n.t - s.newsPre ? '#fff' : '#ffd21f' })) }].map((c) => ({ head: '', facts: [], none: '', act: '', go: () => {}, ...c }));
    const rows = [
      ...s.open.map((t) => { const m = this.sims[t.mk], can = t.p > 0 && (t.entryN - t.stopN) * t.dir > 0, set = (key) => () => { if (this.live) this.perk({ id: t.id, key, on: !t[key] }); this.setState((q) => ({ open: q.open.map((o) => o.id === t.id ? { ...o, [key]: !o[key] } : o) })); };
        return { name: m.name + ' ' + t.side.toLowerCase(), state: 'In a trade', line: 'Profit ' + this.money(t.p, true) + ', stop loss at ' + t.sl + ((t.stopN - t.entryN) * t.dir > 0 ? ', profit locked in' : t.stopN === t.entryN ? ', at entry' : ''), be: sw(!!t.be, 'Break-even on this ' + m.name + ' trade', set('be')), trail: sw(!!t.trail, 'Trailing stop on this ' + m.name + ' trade', set('trail')),
          can, now: () => this.live ? this.perk({ id: t.id, now: true }) : this.setState((q) => ({ open: q.open.map((o) => { if (o.id !== t.id || o.p <= 0 || (o.entryN - o.stopN) * o.dir <= 0) return o; const w = this.sim; this.sim = m; this.say('You moved the stop to entry', '#3ddc6b'); const n = this.stopTo(o, o.entryN, m, o.trailed); this.sim = w; return n; }) })) }; }),
      ...held.map((k) => { const m = this.sims[k.key], u = m.setup, set = (key) => () => { u[key] = !(u[key] ?? s[key]); if (this.live) this.perk({ mk: k.key, key, on: u[key] }); this.setState({}); };
        this.sim = m; return { name: m.name + ' ' + this.word(u.dir), state: 'Waiting to enter', line: 'Enters at ' + this.f2(u.entry) + ', stop loss at ' + this.f2(u.stop), be: sw(u.be ?? s.be, 'Break-even on the ' + m.name + ' setup', set('be')), trail: sw(u.trail ?? s.trail, 'Trailing stop on the ' + m.name + ' setup', set('trail')), can: false }; })];
    this.sim = was;
    return { isPerks: s.tab === 'perks', pkCards: cards, pkRows: rows, pkNone: !rows.length, pkRisk: this.money(about) };
  }
  // ---- trade history: every closed trade of this account, newest first, grouped by day. The app sends its own list. ----
  pastView(s, paint) {
    const span = s.hSpan || 'all', kind = s.hKind || 'all', today = this.live ? s.today : this.date(), every = this.live ? s.hist : [...s.closed.map((t) => ({ ...t, day: today })), ...(s.past || PAST)], all = every.filter((t) => span === 'all' || t.day === today);
    const names = this.live ? s.dayList.map((d) => d.d) : [...new Set([today, ...every.map((t) => t.day)])].slice(0, 10).reverse(), sums = this.live ? s.dayList.map((d) => d.v) : names.map((d) => every.reduce((a, t) => a + (t.day === d ? t.p : 0), 0)), top = Math.max(1, ...sums.map(Math.abs));
    const list = all.filter((t) => kind === 'all' || (kind === 'won' ? t.p > 0 : t.p < 0)), won = list.filter((t) => t.p > 0).length, net = list.reduce((a, t) => a + t.p, 0), color = (n) => n < 0 ? '#ff5a50' : n > 0 ? '#3ddc6b' : '#fff', groups = [];
    for (const t of list.slice(0, 300)) { let g = groups[groups.length - 1]; if (!g || g.key !== t.day) groups.push(g = { key: t.day, name: t.day === today ? 'Today, ' + t.day : t.day, sum: 0, rows: [] }); g.rows.push({ ...paint(t), line: [t.at1, t.entry && t.exit ? 'in at ' + t.entry + ', out at ' + t.exit : ''].filter(Boolean).join(', ') }); }
    for (const g of groups) g.sum = list.reduce((a, t) => a + (t.day === g.key ? t.p : 0), 0);
    const pick = (key, now, opts) => opts.map(([k, name]) => ({ name, on: k === now, bg: k === now ? '#ffd21f' : '#262626', fg: k === now ? '#0d0d0d' : '#fff', go: () => this.setState({ [key]: k }) }));
    return { hFrom: names[0], hTo: 'Today, ' + today, hMore: list.length > 300 ? 'Showing the newest 300 trades.' : '',
      hDays: sums.map((v, i) => { const b = Math.max(2, Math.abs(v) / top * 78), neg = v < 0; return { v: (neg ? '−' : '') + Math.abs(Math.round(v)), tip: names[i] + ': ' + this.money(v, true), top: (neg ? 96 : 96 - b) + 'px', h: b + 'px', ly: (neg ? 98 + b : 78 - b) + 'px', color: neg ? '#ff3b30' : '#3ddc6b', r: neg ? '0 0 4px 4px' : '4px 4px 0 0' }; }),
      isPast: s.tab === 'past', hSpans: pick('hSpan', span, [['all', 'All days'], ['today', 'Today']]), hKinds: pick('hKind', kind, [['all', 'All trades'], ['won', 'Won'], ['lost', 'Lost']]),
      hNet: this.money(net, true), hNetColor: color(net), hCount: '' + list.length, hWon: won + ' of ' + list.length, hNone: !list.length, hGroups: groups.map((g) => ({ ...g, total: this.money(g.sum, true), color: color(g.sum) })) };
  }
  // ---- real money: only with your permission, asked again after every stop ----
  // The demo and the real account each keep their own trades.
  useMoney(on, more) {
    const q = this.state; if (q.money === on) return this.setState(more);
    const got = this.other || { open: [], closed: [], past: [], bank: 0 }; this.other = { open: q.open, closed: q.closed, past: q.past, bank: q.bank };
    for (const x of Object.values(this.sims)) x.setup = null;
    this.setState({ money: on, last: '', clashes: [], ...got, ...more });
  }
  realView(s) {
    const own = s.account ? startOf(s) : startOf({ money: true }), plan = own * s.risk / 100, each = plan > s.limit ? s.limit / 2 : plan, ask = (k, name, text) => ({ name, text, on: s.ask === k, edge: s.ask === k ? '#ffd21f' : '#4a4a4a', dot: s.ask === k ? '#ffd21f' : 'transparent', go: () => this.setState({ ask: k }) });
    const wait = s.money && s.running && s.ask === 'each' ? MARKETS.filter((k) => s.on[k.key] && this.sims[k.key].setup && !this.sims[k.key].setup.ok) : [];
    const high = [s.be && s.beAt > each * 3 && 'break-even starts at ' + this.money(s.beAt), s.trail && s.trailAt > each * 3 && 'trailing starts at ' + this.money(s.trailAt)].filter(Boolean);
    return { isReal: s.tab === 'real' && (!this.live || s.money), mNo: s.tab === 'real' && !!this.live && !s.money, mLogin: () => this.openLogin(), money: s.money, showReal: () => this.setState({ tab: 'real', sure: false }), hideReal: () => { const go = s.tab === 'real' ? { tab: 'home' } : {}; if (s.money) this.useMoney(false, { running: false, ...go }); else this.setState(go); },
      mPraBg: s.money ? 'transparent' : '#333', mPraFg: s.money ? '#c4c4c4' : '#fff', mRealBg: s.money ? '#d3160f' : 'transparent', mRealFg: s.money ? '#fff' : '#c4c4c4', mPra: !s.money, mLock: !s.money,
      mFacts: [['Account', (s.account ? 'Real account ' + s.account.login + ' at ' + s.account.server : 'Real account ' + REAL) + ', ' + this.money(own)], ['Each trade risks', 'About ' + this.money(each)], ['Stops for the day', 'Before losing more than ' + this.money(s.limit)], ['Open at once', s.max + (s.max === 1 ? ' trade' : ' trades') + ' at most']].map(([k, v]) => ({ k, v })),
      mHigh: high.length ? 'Your Bot perks may be too high for this account: ' + high.join(' and ') + '. Each trade only risks about ' + this.money(each) + '.' : '',
      mAsks: [ask('each', 'Before every trade', 'You see each setup first and press Allow. If price gets there before you do, it is dropped.'), ask('once', 'Only when I start the bot', 'After that, it opens trades by itself until you stop it.')],
      sure: s.sure, sureBg: s.sure ? '#ffd21f' : 'transparent', sureTick: s.sure ? '✓' : '', flipSure: () => this.setState({ sure: !s.sure }),
      mGoBg: s.sure ? '#d3160f' : '#262626', mGoFg: s.sure ? '#fff' : '#a3a3a3', mOff: !s.sure, mGo: () => { if (this.state.sure) this.useMoney(true, { running: true, sure: false, tab: 'home' }); },
      mOn: s.money && s.running && s.tab !== 'real', mSay: s.ask === 'each' ? 'Real money is on. The bot asks you before every trade.' : 'Real money is on. The bot opens trades by itself.',
      mWait: s.tab === 'real' ? [] : wait.slice(0, 1).map((k) => { const m = this.sims[k.key], u = m.setup; this.sim = m; return { name: 'Allow this ' + m.name + ' ' + this.word(u.dir) + '?', line: 'Enters at ' + this.f2(u.entry) + ', stop loss ' + this.f2(u.stop) + ', target ' + this.f2(u.target) + '. Risks about ' + this.money(each) + '.' + (wait.length > 1 ? ' ' + (wait.length - 1) + ' more waiting.' : ''), yes: () => { u.ok = true; if (this.live) this.answer(k.key, u, true); this.setState({}); }, no: () => { if (this.live) return this.answer(k.key, u, false); this.sim = m; if (m.setup === u) this.cancel('you said no'); this.setState({}); }, yesLabel: 'Allow the ' + m.name + ' trade', noLabel: 'Skip the ' + m.name + ' trade' }; }) };
  }
  // The dashboard's headline: one sentence on what the bot is doing, and why if it is not trading.
  nowView(s, total, worst) {
    const was = this.sim, rd = this.readyView(s), bad = rd.rdRows.filter((r) => r.mark === '!').map((r) => r.text), ses = this.session(s), mine = MARKETS.filter((k) => s.on[k.key] && !this.sims[k.key].off), held = mine.map((k) => this.sims[k.key]).filter((m) => m.setup && !s.open.some((t) => t.mk === m.key)), t = s.open[0], h = held.find((m) => m.key === s.view) || held[0];
    let title = 'Looking for a trade', dot = '#ffd21f';
    if (s.open.length) { title = s.open.length > 1 ? 'In ' + s.open.length + ' trades' : 'In a ' + this.sims[t.mk].name + ' ' + t.side.toLowerCase() + ' trade'; dot = '#3ddc6b'; }
    else if (!s.running) { title = 'Bot is stopped'; dot = '#ff5a50'; }
    else if (bad.length) { title = 'Not trading right now'; dot = '#ff5a50'; }
    else if (h) { this.sim = h; title = 'Waiting to ' + this.word(h.setup.dir) + ' ' + h.name + ' at ' + this.f2(h.setup.entry); }
    this.sim = was;
    const c = s.clashes || [], tab = (k, name) => ({ name, on: s.logTab === k, fg: s.logTab === k ? '#fff' : '#a3a3a3', line: s.logTab === k ? '#ffd21f' : 'transparent', go: () => this.setState({ logTab: k }) }), clash = s.logTab === 'clash';
    return { stTitle: title, stDot: dot, stColor: bad.length ? '#ff7a72' : '#a3a3a3', stText: bad.length ? bad.join(' ') : 'Watching ' + mine.map((k) => k.name).join(', ') + '. ' + (ses.map((x) => x.name).join(' and ') || 'Outside trading hours') + '.',
      dayColor: total > 0 ? '#3ddc6b' : total < 0 ? '#ff5a50' : '#fff', room: this.money(Math.max(0, s.limit + Math.min(worst, s.limit * 9))),
      logTabs: [tab('log', 'Bot log'), tab('clash', 'Collisions' + (c.length ? ' (' + c.length + ')' : ''))], logRows: clash ? c.map((x) => ({ time: x.time, text: x.name + ': ' + x.text, color: '#fff' })) : was.log, logNone: clash ? (c.length ? '' : 'None today. They show here for every chart.') : was.log.length ? '' : 'Nothing yet.' };
  }
  readyView(s) {
    const up = '#3ddc6b', bad = '#ff5a50', ses = this.session(s), mine = MARKETS.filter((k) => s.on[k.key] && !this.sims[k.key].off), names = mine.map((k) => k.name).join(', '), still = mine.filter((k) => this.sims[k.key].moving === false).map((k) => k.name);
    const next = HOURS.filter((h) => s.hours[h.key] && h.key !== 'any').map((h) => ({ h, wait: (h.a - (h.prep || 0) - this.clock + 1440) % 1440 })).sort((a, b) => a.wait - b.wait)[0];
    const rows = [
      s.algo === false ? { no: s.block } : { yes: 'Algo Trading is on' },
      s.running ? { yes: 'Bot is started' } : { no: 'The bot is stopped. Press Start bot.' },
      !mine.length ? { no: 'No charts are switched on. Pick them in Charts.' } : still.length ? { no: 'Price is not moving on ' + still.join(', ') + '. That market may be closed.' } : { yes: 'Watching ' + names },
      ses.length ? { yes: this.waiting(s) ? 'Getting ready for ' + ses[0].name : ses.map((h) => h.key === 'any' ? 'Trading at any time' : h.name).join(', ') } : { no: this.weekend ? 'The market is closed at the weekend.' : 'Outside your trading hours.' + (next ? ' Next is ' + next.h.name + ' at ' + hhmm(next.h.a) + ' London time.' : ' None are switched on.'), any: true }
    ];
    const plan = s.account ? s.account.balance * s.risk / 100 : startOf(s) * s.risk / 100, tiny = mine.filter((k) => (s.small || []).includes(k.key)).map((k) => k.name);
    if (tiny.length) rows.push({ no: 'Your balance is probably too small for ' + tiny.join(' and ') + ' at this risk. Even the smallest trade would risk more than ' + s.risk + '%.' });
    const lost = [...s.closed.map((t) => t.p), ...s.open.map((t) => Math.min(t.atStop, t.p))].reduce((a, b) => a + b, 0), next1 = plan > s.limit ? s.limit / 2 : plan;
    if (lost < 0 && lost - next1 * 0.9 < -s.limit) rows.push({ no: 'One more loss could break your ' + this.money(s.limit) + ' daily loss limit, so no new trades until tomorrow. You can raise the limit in Settings.' });
    const hit = s.news ? [] : mine.filter((k) => this.newsNow(k.key, s)), nw = hit.length && this.newsNow(hit[0].key, s);
    if (!s.news && s.newsBad) rows.push({ no: s.newsBad + ' No new trades until they load. To trade anyway, switch Trade on news on in Bot perks.' });
    if (nw) rows.push(hit.length === mine.length ? { no: nw.name + ' news at ' + hhmm(nw.t) + '. No new trades until ' + hhmm(nw.t + s.newsPost) + '.' } : { yes: 'Paused for news: ' + hit.map((k) => k.name).join(', ') });
    const no = rows.filter((r) => r.no).length, n = s.seen || {}, c = (k, one, many) => (n[k] || 0) + ' ' + (n[k] === 1 ? one : many), why = (s.passed || [])[0];
    return { rdTitle: no ? 'Not trading right now' : s.open.length ? 'In a trade' : 'Ready, waiting for a good setup', rdColor: no ? bad : up,
      rdRows: rows.map((r) => ({ text: r.no || r.yes, dot: r.no ? bad : up, mark: r.no ? '!' : '✓' })), rdAny: rows.some((r) => r.any) && !this.weekend, rdGo: () => this.setState((q) => ({ hours: { ...q.hours, any: true } })),
      rdSize: plan > s.limit ? 'Your ' + s.risk + '% risk is ' + this.money(plan) + ' a trade, more than your ' + this.money(s.limit) + ' daily loss limit. So each trade risks ' + this.money(s.limit / 2) + ' instead.' : '',
      rdLast: s.last ? 'Last missed trade: ' + s.last + '.' : '', canTry: !s.money, tryIt: () => { if (!(s.trial && s.trial.busy)) this.tryTrade(); }, tryLabel: s.trial && s.trial.busy ? 'Testing' : 'Send a test trade', tryText: s.trial && s.trial.text || '', tryColor: s.trial && s.trial.ok ? up : bad,
      rdSeen: s.seen ? 'Today while trading: ' + c('sweeps', 'sweep', 'sweeps') + ', ' + c('held', 'setup held', 'setups held') + ', ' + c('entered', 'trade', 'trades') + '.' + (why ? ' Most setups were passed because ' + why[0] + ' (' + why[1] + (why[1] === 1 ? ' time).' : ' times).') : '') : '' };
  }
  // ---- backtest: past days through the same rules ----
  // Days are 'YYYY-MM-DD'. The last 3 months of trading days, oldest first.
  testDays() {
    const today = this.londonDay || new Date().toLocaleDateString('en-CA', { timeZone: 'Europe/London' }), out = [];
    for (const d = new Date(this.monthsAgo(today, 3) + 'T12:00:00Z'); d.toISOString().slice(0, 10) <= today; d.setUTCDate(d.getUTCDate() + 1)) if (d.getUTCDay() % 6) out.push(d.toISOString().slice(0, 10));
    return { today, all: out };
  }
  monthsAgo(day, n) { // 31 May, 3 months ago, is 28 February
    const [y, m, d] = day.split('-').map(Number), end = new Date(Date.UTC(y, m - n, 0)).getUTCDate();
    return new Date(Date.UTC(y, m - 1 - n, Math.min(d, end))).toISOString().slice(0, 10);
  }
  dayName(d, short) { return new Date(d + 'T12:00:00Z').toLocaleDateString('en-GB', { weekday: short ? 'short' : 'long', day: 'numeric', month: short ? 'short' : 'long', timeZone: 'UTC' }).replace(',', ''); }
  picked(s) {
    const { today, all } = this.testDays(), ok = all.includes(s.btFrom) && all.includes(s.btTo), a = ok ? s.btFrom : all[Math.max(0, all.length - 5)], b = ok ? s.btTo : all[all.length - 1];
    return { today, all, a, b, n: all.filter((d) => d >= a && d <= b).length };
  }
  runBack(a, b) {
    const { all, today } = this.testDays(), dates = all.filter((d) => d >= a && d <= b), data = [];
    this.setState({ rp: null, wk: null, wkOpen: null, bt: { busy: true, done: 0 } });
    const next = () => this.runDay(dates[data.length], dates[data.length] === today, data.length, dates.length, (q) => {
      data.push(q); if (data.length < dates.length) return next();
      if (dates.length === 1) { this.setState({ rp: null, bt: q }); return this.watch(); }
      this.setState({ rp: null, bt: null, wk: { week: true, data, tf: q.tf, risk: q.risk, short: '', trades: data.flatMap((x, i) => x.trades.map((t) => ({ mk: t.mk, name: t.name, p: t.p, t: i * 1440 + t.t1 }))).sort((x, y) => x.t - y.t),
        days: data.map((x, i) => { const shut = x.trades.filter((t) => !t.open); return { day: x.day, date: dates[i], today: x.today, until: x.until, p: x.trades.reduce((m, t) => m + t.p, 0), n: x.trades.length, shut: shut.length, won: shut.filter((t) => t.p > 0).length, held: x.seen.held, sweeps: x.seen.sweeps, news: true, left: [] }; }) } });
    });
    next();
  }
  openDay(i) { this.setState((s) => ({ bt: { ...s.wk.data[i], wkDay: i } })); this.watch(); }
  runDay(date, isToday, nth, of, got) {
    clearTimeout(this.job);
    const s = this.state, b = Object.create(this), made = [], bars = {}, seen = { sweeps: 0, held: 0, entered: 0 }, why = {}, events = [], setups = [], stops = {}, hold = {};
    b.state = { ...s, running: true, ask: 'once' }; // a past day never waits for your OK
    b.setState = (u) => Object.assign(b.state, u);
    b.fresh(s.tf, 1 + Math.floor(Math.random() * 99999)); b.setState({ open: [], closed: [], bank: 0 });
    b.say = (t, color) => {
      if (!s.on[b.sim.key]) return;
      if (/swept, now|^Holding a|^Skipped|^Cancelled/.test(t)) events.push({ t: b.clock, mk: b.sim.key, text: t, color: color || '#fff', sweep: /swept, now/.test(t) });
      if (/swept, now/.test(t)) seen.sweeps++; else if (/^Holding a/.test(t)) seen.held++; else if (/entered a/.test(t)) seen.entered++;
      const x = /^(?:Skipped|Cancelled) .*?: (.*)/.exec(t); if (x) why[x[1]] = (why[x[1]] || 0) + 1;
    };
    const mins = b.sims.gold.mins, n = Math.floor((isToday ? 1160 : 1440) / mins), at0 = b.sims.gold.i + 1; let k = 0;
    const work = () => {
      const t = Date.now();
      while (k < n && Date.now() - t < 30) {
        b.clock = k * mins;
        for (const x of MARKETS) b.sims[x.key].path.length || (b.sim = b.sims[x.key], b.planCandle());
        for (let q = 0; q < 9; q++) {
          const open = [...b.state.open], closed = [...b.state.closed], had = closed.length;
          for (const x of MARKETS) { b.sim = b.sims[x.key]; b.step(open, closed, true, b.state); }
          for (const x of closed.slice(0, closed.length - had)) made.push({ ...x, t1: k * mins, open: false });
          b.state.open = open; b.state.closed = closed;
          for (const x of open) { const l = stops[x.id] = stops[x.id] || []; if (!l.length || l[l.length - 1][1] !== x.stopN) l.push([k * mins, x.stopN]); }
        }
        for (const x of MARKETS) {
          const u = b.sims[x.key].setup, h = hold[x.key];
          if (h && h.ref !== u) { h.t1 = k * mins; hold[x.key] = null; }
          if (u && s.on[x.key] && !(h && h.ref === u)) setups.push(hold[x.key] = { ref: u, mk: x.key, dir: u.dir, entry: u.entry, stop: u.stop, target: u.target, t0: k * mins, t1: 1e9 });
        }
        for (const x of MARKETS) { const c = b.sims[x.key].c, d = c[c.length - 1]; if (s.on[x.key]) (bars[x.key] = bars[x.key] || []).push([k * mins, d.o, d.h, d.l, d.c]); }
        k++;
      }
      if (k < n) { this.setState({ bt: { busy: true, done: Math.round((k / n + nth) / of * 100) } }); this.job = setTimeout(work, 10); return; }
      const end = (k - 1) * mins, trades = [...made, ...b.state.open.map((x) => ({ ...x, t1: end, open: true, why: 'still open' }))].map((x) => {
        const m = b.sims[x.mk];
        return { stops: stops[x.id] || [], mk: x.mk, name: m.name, dir: x.dir, lots: x.size, t0: (x.at - at0) * mins, t1: x.t1, entry: x.entryN, stop: x.stop0, target: x.targetN, exit: x.open ? m.price : x.why === 'target hit' ? x.targetN : x.stopN, p: x.p, why: x.why, open: x.open };
      }).sort((x, y) => x.t0 - y.t0);
      const charts = {}; for (const x of MARKETS) if (bars[x.key]) charts[x.key] = { dec: x.dec, val: x.val, sym: x.sym, c: bars[x.key] };
      for (const u of setups) delete u.ref;
      const fx = (mk, n) => n.toLocaleString('en-US', { minimumFractionDigits: charts[mk].dec, maximumFractionDigits: charts[mk].dec });
      for (const x of trades) { events.push({ t: x.t0, mk: x.mk, text: (x.dir > 0 ? 'Buy ' : 'Sell ') + x.lots.toFixed(2) + ' lots at ' + fx(x.mk, x.entry), color: '#ffd21f', enter: true, big: true }); if (!x.open) events.push({ t: x.t1, mk: x.mk, text: x.why[0].toUpperCase() + x.why.slice(1) + ', ' + this.money(x.p, true), color: x.p > 0 ? '#3ddc6b' : x.p < 0 ? '#ff5a50' : '#fff', big: true }); }
      events.sort((x, y) => x.t - y.t || !!x.big - !!y.big);
      const hours = HOURS.filter((h) => s.hours[h.key]).map((h) => [h.a - (h.prep || 0), h.b]);
      got({ events, setups, hours, mins, busy: false, day: this.dayName(date), today: isToday, until: end, tf: s.tf, risk: s.risk, start: startOf(s), trades, charts, seen, why: Object.entries(why).sort((x, y) => y[1] - x[1]).slice(0, 4) });
    };
    this.job = setTimeout(work, nth ? 0 : 30);
  }
  // ---- replay: the tested day again, candle by candle. Nothing later than the replay's clock is ever shown. ----
  // rp.q counts quarter candles, so each candle opens, stretches and closes like a live one.
  watch(from, mk) {
    const q = this.state.bt.rq || this.state.bt, first = Math.min(...q.hours.map((h) => h[0]), ...q.events.map((e) => e.t), q.until), t = Math.min(q.until, Math.max(20 * q.mins, from ?? first - 20 * q.mins)), next = q.events.find((e) => e.big && e.t >= t);
    this.band = null; this.setState((s) => ({ btPick: null, rp: { q: Math.floor(t / q.mins) * 4, play: true, speed: s.rp ? s.rp.speed : s.btSpeed || 1, mk: mk || (next || {}).mk || Object.keys(q.charts)[0], auto: true, hold: 0 } }));
  }
  replay() {
    const s = this.state, r = s.rp, q = s.bt && s.bt.rq || s.bt; if (!r || !r.play || !q || q.busy || s.tab !== 'back') return;
    if (r.hold > 0) { this.setState({ rp: { ...r, hold: r.hold - 1 } }); return; }
    const end = (q.until / q.mins + 1) * 4, t = Math.floor(r.q / 4) * q.mins, busy = q.hours.some(([a, b]) => t >= a - 10 * q.mins && t < b) || q.trades.some((x) => t >= x.t0 && t <= x.t1 && !(x.open && t > x.t0 + 1e6)) || q.setups.some((u) => t >= u.t0 && t <= u.t1);
    let n = r.q, stop = null; const steps = [1, 4, 16][r.speed] * (busy ? 1 : 12);
    for (let i = 0; i < steps && n < end && !stop; i++) { n++; if (n % 4 === 3) stop = q.events.find((e) => e.big && e.t === (n - 3) / 4 * q.mins && (r.auto || e.mk === r.mk)); }
    this.setState({ rp: n >= end ? null : { ...r, q: n, hold: stop ? [14, 12, 6][r.speed] : 0, mk: stop && r.auto ? stop.mk : r.mk }, btSpeed: r.speed });
  }
  replayView(s) {
    const r = s.rp, q = s.bt && s.bt.rq || s.bt, off = { rpOn: false, rpCandles: [], rpTags: [], rpMarks: [], rpBoxes: [], rpLog: [], rpSteps: [], rpKeys: [], rpSpeeds: [], rpTimes: [], rpNext: false };
    if (!r || !q || q.busy || !q.charts) return off;
    const H = 330, G = 88, N = 80, up = '#3ddc6b', down = '#ff3b30', yellow = '#ffd21f', tint = (n) => n > 0 ? up : n < 0 ? '#ff5a50' : '#fff', set = (u) => this.setState({ rp: { ...this.state.rp, ...u } });
    const t = Math.floor(r.q / 4) * q.mins, ph = r.q % 4, seen = ph === 3 ? t : t - q.mins, mk = q.charts[r.mk] ? r.mk : Object.keys(q.charts)[0], ch = q.charts[mk], name = (k) => MARKETS.find((m) => m.key === k).name, f = (n) => n.toLocaleString('en-US', { minimumFractionDigits: ch.dec, maximumFractionDigits: ch.dec });
    // The candle being made: it runs to one end, then the other, then closes.
    const grow = (c) => { if (c[0] < t || ph === 3) return c; const rise = c[4] >= c[1], a = rise ? c[3] : c[2], b = rise ? c[2] : c[3]; return ph === 0 ? [c[0], c[1], c[1], c[1], c[1]] : ph === 1 ? [c[0], c[1], Math.max(c[1], a), Math.min(c[1], a), a] : [c[0], c[1], c[2], c[3], b]; };
    const upto = (k) => { const l = q.charts[k].c; let i = l.length; while (i && l[i - 1][0] > t) i--; return i; }, n = upto(mk), cs = ch.c.slice(Math.max(0, n - N), n).map(grow), last = cs[cs.length - 1], price = last ? last[4] : 0, now = (k) => { const i = upto(k); return i ? grow(q.charts[k].c[i - 1])[4] : 0; };
    const begun = q.trades.filter((x) => x.t0 <= seen), openT = begun.filter((x) => x.open || x.t1 > seen), shut = begun.filter((x) => !x.open && x.t1 <= seen), run = (x) => Math.round((now(x.mk) - x.entry) * x.dir * x.lots * q.charts[x.mk].val * 100) / 100, stopAt = (x) => { let p = x.stop; for (const [a, b] of x.stops) if (a <= seen) p = b; return p; };
    const mine = openT.find((x) => x.mk === mk), u = mine ? null : q.setups.find((x) => x.mk === mk && x.t0 <= seen && x.t1 > seen), plan = mine ? { ...mine, stop: stopAt(mine) } : u, total = shut.reduce((a, x) => a + x.p, 0) + openT.reduce((a, x) => a + run(x), 0), won = shut.filter((x) => x.p > 0).length;
    // Height of the chart follows price smoothly while it plays.
    let hi = Math.max(...cs.map((c) => c[2]), ...(plan ? [plan.stop, plan.target] : [])), lo = Math.min(...cs.map((c) => c[3]), ...(plan ? [plan.stop, plan.target] : [])); const pad = (hi - lo || 1) * 0.08; hi += pad; lo -= pad;
    const old = this.band; if (old && old.mk === mk && r.play) { hi = Math.max(old.hi + (hi - old.hi) * 0.35, price); lo = Math.min(old.lo + (lo - old.lo) * 0.35, price); } this.band = { mk, hi, lo };
    const y = (p) => Math.max(-20, Math.min(H + 20, 12 + (hi - p) / (hi - lo || 1) * (H - 24))), W = 600 / (N + 6), first = cs.length ? cs[0][0] : 0, at = (time) => { const i = cs.findIndex((c) => c[0] >= time); return i < 0 ? cs.length - 1 : i; }, pc = (i) => (i + 0.5) * W / 6;
    const boxes = []; if (plan) { const l = Math.max(0, at(plan.t0) * W), box = (a, b, color) => ({ x: l, w: 600 - l, y: Math.min(y(a), y(b)), h: Math.abs(y(a) - y(b)), color, op: mine ? 0.26 : 0.13 }); boxes.push(box(plan.entry, plan.target, up)); if ((plan.entry - plan.stop) * plan.dir > 0) boxes.push(box(plan.entry, plan.stop, down)); }
    const tags = [...(plan ? [{ k: 'Target', p: plan.target }, { k: 'Entry', p: plan.entry }, { k: 'Stop loss', p: plan.stop }] : []), { k: 'Now', p: price, now: true }].map((g) => ({ ...g, v: f(g.p), line: y(g.p) + 'px', y: y(g.p) - 17, bg: g.now ? yellow : '#0d0d0d', fg: g.now ? '#0d0d0d' : '#fff', dash: g.now ? 'solid' : 'dashed', edge: g.now ? '#fff' : '#8a8a8a' })).sort((a, b) => a.y - b.y);
    tags.forEach((g, i) => { g.y = Math.max(0, g.y, i ? tags[i - 1].y + 35 : 0); }); for (let i = tags.length - 1, cap = H - 34; i >= 0; i--, cap -= 35) { tags[i].y = Math.min(tags[i].y, cap); cap = tags[i].y; } tags.forEach((g) => { g.top = g.y + 'px'; });
    const marks = []; for (const x of begun) { if (x.mk !== mk) continue; const place = (time, p, text, bg, below) => { if (time >= first) marks.push({ text, bg, left: pc(at(time)) + '%', top: Math.max(0, Math.min(H - 24, y(p) + (below ? 10 : -34))) + 'px' }); }; const long = x.dir > 0; place(x.t0, x.entry, long ? '▲ Buy' : '▼ Sell', yellow, long); if (!x.open && x.t1 <= seen) place(x.t1, x.exit, this.money(x.p, true), x.p > 0 ? up : x.p < 0 ? '#ff7a72' : '#fff', !long); }
    const ev = q.events.filter((e) => e.t <= seen), here = ev.filter((e) => e.mk === mk), swept = [...here].reverse().find((e) => e.sweep || e.big), stage = mine ? 3 : u ? 2 : swept && swept.sweep ? 1 : 0, just = r.hold ? [...ev].reverse().find((e) => e.big && e.t === seen) : null, live = q.hours.some(([a, b]) => t >= a && t < b), next = q.trades.find((x) => x.t0 > t);
    const title = just ? name(just.mk) + ': ' + just.text : mine ? 'In a ' + name(mk) + ' ' + this.word(mine.dir) + ' trade' : u ? 'Waiting to ' + this.word(u.dir) + ' ' + name(mk) + ' at ' + f(u.entry) : !live && !openT.length ? 'Outside trading hours, skipping ahead' : 'Looking for a trade on ' + name(mk);
    return { rpOn: true, rpDay: q.day, rpClock: hhmm(t), rpTitle: title, rpColor: just ? just.color : '#fff', rpPrice: f(price),
      rpFacts: [{ k: 'Profit so far', v: this.money(total, true), c: tint(total) }, { k: 'Trades won', v: shut.length ? won + ' of ' + shut.length : 'None yet', c: '#fff' }, { k: 'Open now', v: openT.length ? openT.length + ', ' + this.money(openT.reduce((a, x) => a + run(x), 0), true) : 'None', c: openT.length ? tint(openT.reduce((a, x) => a + run(x), 0)) : '#fff' }],
      rpSteps: STEPS.map((p, i) => ({ ...p, now: i === stage ? 'step' : 'false', bg: i === stage ? yellow : '#1a1a1a', fg: i === stage ? '#0d0d0d' : i < stage ? '#fff' : '#a3a3a3', accent: i === stage ? '#0d0d0d' : i < stage ? up : '#7a7a7a' })),
      rpCandles: cs.map((c, i) => ({ cx: (i + 0.5) * W, x: (i + 0.16) * W, w: W * 0.68, y1: y(c[2]), y2: y(c[3]), y: y(Math.max(c[1], c[4])), h: Math.max(1.5, Math.abs(y(c[1]) - y(c[4]))), color: c[4] >= c[1] ? up : down })), rpBoxes: boxes, rpTags: tags, rpMarks: marks,
      rpTimes: cs.length ? [0, 0.33, 0.66, 1].map((p) => ({ text: hhmm(cs[Math.round(p * (cs.length - 1))][0]) })) : [],
      rpKeys: Object.keys(q.charts).map((k) => ({ name: name(k), on: k === mk, bg: k === mk ? yellow : '#262626', fg: k === mk ? '#0d0d0d' : '#fff', go: () => set({ mk: k, auto: false }) })), rpAuto: r.auto, rpManual: !r.auto && Object.keys(q.charts).length > 1, rpFollow: () => { const o = openT[0]; set({ auto: true, ...(o ? { mk: o.mk } : {}) }); },
      rpLog: ev.slice(-60).reverse().map((e) => ({ time: hhmm(e.t), text: name(e.mk) + ': ' + e.text, color: e.color, w: e.big ? 700 : 400 })), rpQuiet: !ev.length,
      rpPlay: r.play ? 'Pause' : 'Play', rpFlip: () => set({ play: !r.play, hold: 0 }), rpSpeeds: ['Slow', 'Normal', 'Fast'].map((x, i) => ({ name: x, on: i === r.speed, bg: i === r.speed ? '#fff' : '#262626', fg: i === r.speed ? '#0d0d0d' : '#fff', go: () => set({ speed: i }) })),
      rpNext: !!next, rpJump: () => { if (next) { this.band = null; set({ q: Math.max(0, Math.floor(next.t0 / q.mins) - 8) * 4, mk: next.mk, auto: true, play: true, hold: 0 }); } }, rpSkip: () => this.setState({ rp: null }),
      rpMax: q.until / q.mins, rpAt: Math.floor(r.q / 4), rpSeek: (e) => { this.band = null; set({ q: Number(e.target.value) * 4 + 3, hold: 0 }); } };
  }
  // Pick any days from the past 3 months: a quick button, or tap a first and a last day.
  pickView(s, ready) {
    const { all, today, a, b, n } = this.picked(s), last = all.length - 1, prev = all[last] === today ? last - 1 : last, y = '#ffd21f', set = (from, to, half) => this.setState({ btFrom: from, btTo: to, btHalf: !!half });
    const quick = [...(all[last] === today ? [['Today', last, last]] : []), ['Day before', prev, prev], ...[1, 2].map((w) => [w + (w === 1 ? ' week' : ' weeks'), Math.max(0, last + 1 - w * 5), last]), ...[1, 2, 3].map((m) => [m + (m === 1 ? ' month' : ' months'), all.findIndex((d) => d >= this.monthsAgo(today, m)), last])];
    // One month at a time, Monday to Friday.
    const months = [...new Set(all.map((d) => d.slice(0, 7)))], month = months.includes(s.btMonth) ? s.btMonth : b.slice(0, 7), at = months.indexOf(month), cells = [], turn = (n) => { if (months[at + n]) this.setState({ btMonth: months[at + n] }); };
    for (const d = new Date(month + '-01T12:00:00Z'); d.toISOString().slice(0, 7) === month; d.setUTCDate(d.getUTCDate() + 1)) { const w = d.getUTCDay(); if (!(w % 6)) continue; if (!cells.length) cells.push(...Array(w - 1).fill(null)); cells.push(d.toISOString().slice(0, 10)); }
    const cell = (d) => { if (!d || !all.includes(d)) return { text: d ? String(+d.slice(8)) : '', label: d ? this.dayName(d) + ', cannot be tested' : '', hide: d ? 'visible' : 'hidden', off: 'true', on: false, go: () => {}, bg: 'transparent', fg: '#7a7a7a', edge: 'transparent' }; const end = d === a || d === b, mid = d > a && d < b; return { off: 'false', text: String(+d.slice(8)), label: this.dayName(d), hide: 'visible', on: end || mid, bg: end ? y : mid ? '#4a4012' : '#1c1c1c', fg: end ? '#0d0d0d' : '#fff', edge: d === today && !end ? y : 'transparent', go: () => { this.setState({ btMonth: month }); s.btHalf ? set(d < a ? d : a, d < a ? a : d) : set(d, d, true); } }; };
    const show = ready && !s.rp && (!!s.btOpen || (!s.wk && (!s.bt || !!s.bt.error)));
    return { btPickOn: show, btOther: ready && !show, btReopen: () => this.setState({ btOpen: true, rp: null }), btHint: s.btHalf ? 'Now tap the last day, or start to test only this day.' : 'Tap a first day, then a last day. You can go back 3 months.',
      btWeekdays: ['Mon', 'Tue', 'Wed', 'Thu', 'Fri'].map((name) => ({ name })), btQuick: quick.map(([name, i, j]) => { const on = all[i] === a && all[j] === b; return { name, on, bg: on ? y : '#262626', fg: on ? '#0d0d0d' : '#fff', go: () => { set(all[i], all[j]); this.setState({ btMonth: null }); } }; }),
      btCells: cells.map(cell), btMonthName: new Date(month + '-15T12:00:00Z').toLocaleDateString('en-GB', { month: 'long', year: 'numeric', timeZone: 'UTC' }), btPrevOk: at > 0, btNextOk: at < months.length - 1, btPrevGo: () => turn(-1), btNextGo: () => turn(1), btPrevFg: at > 0 ? '#fff' : '#5c5c5c', btNextFg: at < months.length - 1 ? '#fff' : '#5c5c5c', btPrevOff: at > 0 ? 'false' : 'true', btNextOff: at < months.length - 1 ? 'false' : 'true', btSpan: n > 1 ? this.dayName(a) + ' to ' + this.dayName(b) : this.dayName(a), btCount: n + (n === 1 ? ' trading day' : ' trading days'), btRun: () => { this.setState({ btPick: null, btMk: null, btOpen: false, btHalf: false }); this.runBack(a, b); } };
  }
  // The whole test at a glance. Each day opens into its own replay and result.
  weekView(s) {
    const w = s.wk, q = s.bt, tint = (n) => n > 0 ? '#3ddc6b' : n < 0 ? '#ff5a50' : '#fff', v = { wkShow: !!w && !q, wkIn: !!w && !!q && q.wkDay != null, wkGroups: [], wkBack: () => this.setState({ bt: null, rp: null, btPick: null, btMk: null }), wkDays: [], wkFacts: [], wkBy: [] };
    if (!v.wkShow) return v;
    const add = (k) => w.days.reduce((a, d) => a + d[k], 0), total = add('p'), n = add('n'), shut = add('shut'), by = new Map(), blind = !s.news && w.days.some((d) => !d.news), monday = (d) => { const x = new Date(d + 'T12:00:00Z'); x.setUTCDate(x.getUTCDate() - (x.getUTCDay() + 6) % 7); return x.toISOString().slice(0, 10); };
    let bal = 0, high = 0, drop = 0; for (const t of w.trades) { bal += t.p; high = Math.max(high, bal); drop = Math.max(drop, high - bal); const x = by.get(t.mk) || { name: t.name, p: 0, n: 0 }; x.p += t.p; x.n++; by.set(t.mk, x); }
    const trades = (x) => x + (x === 1 ? ' trade' : ' trades'), big = Math.max(1, ...w.days.map((d) => Math.abs(d.p)));
    const days = w.days.map((d, i) => ({ week: monday(d.date), raw: d.p, n: d.n, name: d.day + (d.today ? ', so far' : ''), line: (d.n ? trades(d.n) + ', ' + d.won + ' won' : 'No trades') + (d.left.length ? '. Not enough candles for ' + d.left.join(', ') : ''), p: d.n ? this.money(d.p, true) : this.money(0), color: tint(d.p), w: Math.max(d.p ? 3 : 0, Math.abs(d.p) / big * 100) + '%', label: 'Watch ' + d.day, go: () => { this.setState({ btPick: null, btMk: null }); this.openDay(i); } }));
    const weeks = [...new Set(days.map((d) => d.week))];
    return { ...v, wkSpan: w.days[0].day + ' to ' + w.days[w.days.length - 1].day, wkColor: tint(total), wkTitle: !n ? 'No trades in these ' + w.days.length + ' days' : total > 0 ? 'The bot would have made ' + this.money(total) : total < 0 ? 'The bot would have lost ' + this.money(-total) : 'The bot would have broken even',
      wkNote: 'It held ' + add('held') + ' setups and entered ' + trades(n) + ' over ' + w.days.length + (w.days.length === 1 ? ' trading day.' : ' trading days.') + (w.short ? ' MetaTrader 5 only had enough candles from ' + w.short + '. Test again in a minute to see if more have loaded.' : ''),
      wkFacts: [{ k: 'Profit or loss', v: this.money(total, true), c: tint(total) }, { k: 'Trades won', v: shut ? add('won') + ' of ' + shut : 'None', c: '#fff' }, { k: 'Days in profit', v: w.days.filter((d) => d.p > 0).length + ' of ' + w.days.length, c: '#fff' }, { k: 'Biggest drop', v: this.money(drop), c: '#fff' }],
      wkDays: days, wkGroups: weeks.map((k) => { const l = days.filter((d) => d.week === k), p = l.reduce((a, d) => a + d.raw, 0), open = s.wkOpen && k in s.wkOpen ? s.wkOpen[k] : weeks.length < 5, t = l.reduce((a, d) => a + d.n, 0); return { name: 'Week of ' + this.dayName(k).split(' ').slice(1).join(' '), line: l.length + (l.length === 1 ? ' day, ' : ' days, ') + trades(t), p: this.money(p, true), color: tint(p), open, turn: open ? 'rotate(180deg)' : 'none', days: open ? l : [], go: () => this.setState((s) => ({ wkOpen: { ...s.wkOpen, [k]: !open } })) }; }),
      wkBy: [...by.values()].sort((a, b) => b.p - a.p).map((x) => ({ name: x.name, n: trades(x.n), p: this.money(x.p, true), color: tint(x.p) })), wkAny: by.size > 0,
      wkFair: (s.account ? 'Uses the 1 minute prices from MetaTrader 5, with the spread included. Commission and slow order fills are not included, so real trading usually does a bit worse. ' : 'This preview uses made-up prices. ') + (blind ? 'News times are only known for this week, so on earlier days it traded through news. ' : '') + 'Each day starts fresh with its own daily loss limit. ' + (w.days.length < 30 ? 'This is a short test, so a good result does not prove the strategy works.' : 'A good result here does not promise the same in the future.') };
  }
  backView(s) {
    const q = s.bt, up = '#3ddc6b', down = '#ff3b30', downText = '#ff5a50', yellow = '#ffd21f', tint = (n) => n > 0 ? up : n < 0 ? downText : '#fff';
    const any = MARKETS.some((k) => s.on[k.key]) && HOURS.some((h) => s.hours[h.key]), busy = !!(q && q.busy);
    const src = (n, at) => s.account ? 'Real prices from MetaTrader 5: ' + Number(n || 0).toLocaleString('en-US') + ' one minute candles, read at ' + at + '.' : 'Made-up prices. The app reads the real ones from MetaTrader 5.';
    const v = { rpOff: !s.rp, isBack: s.tab === 'back', btSay: busy && q.load ? 'Getting candles from MetaTrader 5, ' + q.load[0] + ' of ' + q.load[1] + ' charts' : 'Testing, ' + (busy ? q.done : 0) + '% done', btSrc: s.wk && !q ? src(s.wk.candles, s.wk.at) : q && q.charts ? src(q.candles, q.at || s.wk && s.wk.at) : '',
      ...this.pickView(s, any && !busy), btNeed: !any, btBusy: busy, btDone: (busy ? q.load ? Math.round(q.load[0] / Math.max(1, q.load[1]) * 100) : q.done : 0) + '%', btError: q && !q.busy && q.error || '', btShow: false, btAny: false, btNone: false, btWhyAny: false, btTrades: [], btCandles: [], btMarks: [], btLines: [], btKeys: [], btWhy: [], btTimes: [],
      ...this.weekView(s),
      btUses: 'Uses your settings: ' + s.tf + ' candles, ' + (MARKETS.filter((k) => s.on[k.key]).map((k) => k.name).join(', ') || 'no charts') + ', ' + (HOURS.filter((h) => s.hours[h.key]).map((h) => h.key === 'any' ? 'any time' : h.name).join(', ') || 'no trading hours') + ', ' + s.risk + '% risk per trade.' };
    Object.assign(v, this.replayView(s));
    if (!q || q.busy || q.error || !q.charts || v.rpOn) return v;
    const T = q.trades, total = T.reduce((a, t) => a + t.p, 0), shut = T.filter((t) => !t.open), won = shut.filter((t) => t.p > 0).length;
    let bal = 0, high = 0, drop = 0; for (const t of [...T].sort((a, b) => a.t1 - b.t1)) { bal += t.p; high = Math.max(high, bal); drop = Math.max(drop, high - bal); }
    const x = T[s.btPick], keys = Object.keys(q.charts), mk = x ? x.mk : q.charts[s.btMk] ? s.btMk : T.length ? T[0].mk : keys[0], ch = q.charts[mk], name = MARKETS.find((k) => k.key === mk).name;
    const f = (n) => n.toLocaleString('en-US', { minimumFractionDigits: ch.dec, maximumFractionDigits: ch.dec }), clock = (t) => hhmm((t + 1440) % 1440);
    // Whole day, or close up on one trade.
    const step0 = { '1m': 1, '5m': 5, '15m': 15, '1h': 60 }[q.tf], pad = Math.max(20, 20 * step0, x ? (x.t1 - x.t0) * 0.4 : 0), all = ch.c, endT = all.length ? all[all.length - 1][0] : 0;
    const a = x ? Math.max(0, x.t0 - pad) : 0, b = x ? Math.min(endT, x.t1 + pad / 2) : endT, size = [1, 5, 15, 30, 60].find((n) => n >= (x ? step0 : 1) && (b - a) / n <= 96) || 60, g = new Map();
    for (const c of all) { if (c[0] < a || c[0] > b) continue; const n = Math.floor(c[0] / size), y = g.get(n); if (y) { y.h = Math.max(y.h, c[2]); y.l = Math.min(y.l, c[3]); y.c = c[4]; } else g.set(n, { t: n * size, o: c[1], h: c[2], l: c[3], c: c[4] }); }
    const cs = [...g.values()], W = 600 / Math.max(1, cs.length), hi = Math.max(...cs.map((c) => c.h), ...(x ? [x.stop, x.target] : [])), lo = Math.min(...cs.map((c) => c.l), ...(x ? [x.stop, x.target] : [])), y = (p) => 26 + (hi - p) / ((hi - lo) || 1) * 268;
    const spot = (t) => { let i = cs.findIndex((c) => c.t + size > t); if (i < 0) i = cs.length - 1; return (i + 0.5) * W / 6; };
    const lines = x ? [['Target', x.target, up], ['Entry', x.entry, '#fff'], ['Stop loss', x.stop, downText]].map(([n, p, color]) => ({ text: n + ' ' + f(p), color, y: y(p), top: y(p) + 'px' })).sort((p, r) => p.y - r.y) : [];
    lines.forEach((l, i) => { l.ty = Math.max(l.y - 21, i ? lines[i - 1].ty + 20 : 0); }); lines.forEach((l) => { l.ttop = l.ty + 'px'; });
    const marks = (x ? [{ t: x.t0, p: x.entry, text: 'In', bg: yellow }, { t: x.t1, p: x.exit, text: x.open ? 'Now' : 'Out', bg: x.p > 0 ? up : x.p < 0 ? '#ff7a72' : '#fff' }] : T.map((t, i) => ({ t: t.t0, p: t.entry, text: (t.dir > 0 ? '▲' : '▼') + (i + 1), bg: t.p > 0 ? up : t.p < 0 ? '#ff7a72' : '#fff', mk: t.mk })).filter((t) => t.mk === mk)).map((m) => ({ text: m.text, bg: m.bg, left: 'clamp(12px, ' + spot(m.t) + '%, calc(100% - 12px))', top: y(m.p) - 11 + 'px' }));
    return { ...v, btShow: true, btAny: T.length > 0, btNone: !T.length, btDay: q.day + (q.today ? ', up to ' + clock(q.until) : ''), btTitle: !T.length ? 'No trades on this day' : total > 0 ? 'The bot would have made ' + this.money(total) : total < 0 ? 'The bot would have lost ' + this.money(-total) : 'The bot would have broken even', btColor: tint(total),
      btFacts: [{ k: 'Profit or loss', v: this.money(total, true), c: tint(total) }, { k: 'Trades won', v: shut.length ? won + ' of ' + shut.length : 'None', c: '#fff' }, { k: 'Biggest drop', v: this.money(drop), c: '#fff' }, { k: 'Setups held', v: String(q.seen.held), c: '#fff' }],
      btNote: 'It saw ' + q.seen.sweeps + ' sweeps, held ' + q.seen.held + (q.seen.held === 1 ? ' setup' : ' setups') + ' and entered ' + q.seen.entered + (q.seen.entered === 1 ? ' trade.' : ' trades.'),
      btChart: x ? 'Trade ' + (s.btPick + 1) + ', ' + name + ' ' + this.word(x.dir) : name + ', whole day', btSize: size + ' minute candles, London time', btZoomed: !!x, btAgain: () => x ? this.watch(Math.floor(x.t0 / q.mins) * q.mins - 15 * q.mins, x.mk) : this.watch(), btAgainLabel: x ? 'Watch this trade' : 'Watch the day again', btWhole: () => this.setState({ btPick: null, btMk: mk }),
      btKeys: keys.map((k) => ({ name: MARKETS.find((m) => m.key === k).name, on: k === mk, bg: k === mk ? yellow : '#262626', fg: k === mk ? '#0d0d0d' : '#fff', go: () => this.setState({ btMk: k, btPick: null }) })),
      btCandles: cs.map((c, i) => ({ cx: (i + 0.5) * W, x: (i + 0.16) * W, w: W * 0.68, y1: y(c.h), y2: y(c.l), y: y(Math.max(c.o, c.c)), h: Math.max(1.5, Math.abs(y(c.o) - y(c.c))), color: c.c >= c.o ? up : down })), btLines: lines, btMarks: marks,
      btTimes: cs.length ? [0, 0.25, 0.5, 0.75, 1].map((p) => ({ text: clock(cs[Math.round(p * (cs.length - 1))].t) })) : [],
      btTrades: T.map((t, i) => ({ n: i + 1, name: t.name, side: t.dir > 0 ? 'Buy' : 'Sell', when: clock(t.t0) + ' to ' + (t.open ? 'now' : clock(t.t1)), why: t.why[0].toUpperCase() + t.why.slice(1), p: this.money(t.p, true), color: tint(t.p), on: s.btPick === i, bg: s.btPick === i ? '#2b2b2b' : 'transparent', go: () => this.setState({ btPick: s.btPick === i ? null : i, btMk: t.mk }) })),
      btFair: (s.account ? 'Uses the 1 minute prices from MetaTrader 5, with the spread included. Commission and slow order fills are not included, so real trading usually does a bit worse. ' : 'This preview uses made-up prices. The practice bot tests the real candles from MetaTrader 5. ') + (q.miss || '') + 'One day is too short to show whether a strategy works.', btWhyAny: q.why.length > 0, btWhy: q.why.map(([t, n]) => ({ t: t[0].toUpperCase() + t.slice(1), n: n + (n === 1 ? ' time' : ' times') })) };
  }
  // ---- screen ----
  money(n, sign) { return (n < 0 ? '−' : sign && n > 0 ? '+' : '') + (this.cur || '$') + Math.abs(n).toLocaleString('en-US', { minimumFractionDigits: 2, maximumFractionDigits: 2 }); }
  closeTrades(ids, extra) {
    this.setState((s) => ({ ...extra, open: s.open.filter((t) => !ids.includes(t.id)), closed: [...s.open.filter((t) => ids.includes(t.id)).map((t) => ({ ...t, exit: t.now, at1: hhmm(this.clock), why: 'closed by you' })), ...s.closed] }));
  }
  renderVals() {
    const H = this.state.H || 400, s = this.state, m = this.sim = this.sims[s.view], sum = (a, k) => a.reduce((x, t) => x + t[k], 0);
    const up = '#3ddc6b', down = '#ff3b30', downText = '#ff5a50', yellow = '#ffd21f', f2 = (n) => this.f2(n);
    const openPL = sum(s.open, 'p'), closedPL = sum(s.closed, 'p'), worst = closedPL + sum(s.open, 'atStop'), total = openPL + closedPL;
    const paint = (t) => ({ ...t, pl: this.money(t.p, true), color: t.p < 0 ? downText : t.p > 0 ? up : '#fff' });
    const N = Math.min(s.zoom, m.c.length), endAt = m.c.length - Math.min(s.back, m.c.length - N), data = m.c.slice(endAt - N, endAt), first = data[0].i, W = 600 / (s.proj && !s.back ? N + 11 : N * 1.14), px = (i) => (i - first) * W, gold = s.open.find((t) => t.mk === m.key), u = m.setup, ses = this.session(s), active = s.running && !!s.on[m.key] && ses.length > 0;
    const plan = gold ? { entry: gold.entryN, stop: gold.stopN, target: gold.targetN } : u;
    const lv = [{ name: 'Now', p: m.price, stroke: '#fff', dash: '0', bg: yellow, fg: '#0d0d0d' }];
    if (plan) lv.push({ name: 'Target', p: plan.target }, { name: 'Entry', p: plan.entry }, { name: 'Stop loss', p: plan.stop });
    const guess = s.proj && !s.back ? this.project(m, s, this.bias()) : { list: [], dir: 0 };
    const hiT = Math.max(...data.map((d) => d.h), ...guess.list.map((d) => d.h), ...lv.map((l) => l.p)), loT = Math.min(...data.map((d) => d.l), ...guess.list.map((d) => d.l), ...lv.map((l) => l.p));
    if (!m.dom) m.dom = [hiT, loT];
    m.dom = [m.dom[0] + (hiT - m.dom[0]) * 0.25, m.dom[1] + (loT - m.dom[1]) * 0.25];
    const span = (m.dom[0] - m.dom[1]) / s.stretch, focus = s.back ? (data[data.length - 1].c + (m.dom[0] + m.dom[1]) / 2) / 2 : m.price, mid = s.stretch > 1 ? focus : (m.dom[0] + m.dom[1]) / 2, hi = mid + span / 2, lo = mid - span / 2, y = (v) => 24 + (hi - v) / (hi - lo) * (H - 48);
    const levels = lv.map((l) => ({ stroke: '#a0a0a0', dash: l.name === 'Entry' ? '2 4' : '6 5', bg: '#0d0d0d', fg: '#fff', ...l, y: y(l.p), t: y(l.p) - 17, price: f2(l.p) })).sort((a, b) => a.t - b.t);
    for (let i = 1; i < levels.length; i++) levels[i].t = Math.max(levels[i].t, levels[i - 1].t + 36);
    for (let i = levels.length - 1, cap = H - 34; i >= 0; i--, cap -= 36) { levels[i].t = Math.min(levels[i].t, cap); cap = Math.min(cap, levels[i].t); }
    levels.forEach((l) => { l.top = Math.max(0, l.t) + 'px'; });
    const boxes = [], tags = [], tr = this.bias();
    // Clean view: in a trade only the trade, with a setup only that setup, else the newest box and the nearest one the bot could use.
    const openGaps = m.gaps.filter((g) => g.shut == null && y(g.hi) < H - 4 && y(g.lo) > 4), far = (g) => Math.max(0, m.price - g.hi, g.lo - m.price), fresh = openGaps.filter((g) => m.i - g.mark < 3).sort((a, b) => b.mark - a.mark)[0];
    const shown = s.full ? m.gaps : gold ? [] : u ? m.gaps.filter((g) => g === u.g) : [...new Set([fresh, ...openGaps.filter((g) => !tr || g.dir === tr).sort((a, b) => far(a) - far(b))].filter(Boolean))].slice(0, 2);
    for (const g of shown) {
      const held = u && u.g === g, isNew = m.i - g.mark < 3 && g.shut == null, top = y(g.hi), h = Math.max(4, y(g.lo) - y(g.hi));
      boxes.push({ cls: g.shut != null ? 'off' : isNew ? 'flash' : '', left: Math.max(0, px(g.i - 1) / 6) + '%', top: top + 'px', h: h + 'px', bg: (g.dir > 0 ? 'rgba(61,220,107,' : 'rgba(255,59,48,') + (s.full ? '.25)' : '.2)'), border: held ? '2px solid ' + yellow : !s.full ? '1px solid ' + (g.dir > 0 ? 'rgba(61,220,107,.55)' : 'rgba(255,59,48,.65)') : (g.kind ? '2px dashed ' : '1px solid ') + (g.dir > 0 ? up : down) });
      if (held || (isNew && (s.full || g === fresh))) tags.push({ y: g.dir > 0 ? top + h + 3 : top - 23, text: !s.full ? (g.dir > 0 ? 'Buy' : 'Sell') + (held ? ' setup' : g.kind ? ' block' : ' gap') : held ? (g.dir > 0 ? 'Buy' : 'Sell') + (g.kind ? ' at the ' + this.zone(g) : ' setup') + ', waiting for price' : (g.kind ? (g.dir > 0 ? 'Buy ' : 'Sell ') + this.zone(g) : (g.flip ? 'Flipped to ' : 'New ') + this.word(g.dir) + (g.bpr ? ' overlap' : ' gap')), bg: held ? yellow : g.dir > 0 ? up : '#ff7a72' });
    }
    tags.sort((a, b) => a.y - b.y).forEach((t, i) => { if (i) t.y = Math.max(t.y, tags[i - 1].y + 22); t.top = Math.min(H - 22, Math.max(0, t.y)) + 'px'; });
    const stages = [], z3 = s.full && tr && m.sweep.po3, box = (name, a, b, hiP, loP, bg, fg) => {
      const l = Math.max(0, px(a)), e = Math.min(600, px(b + 1)), t = Math.max(0, y(hiP)), f = Math.min(H, y(loP));
      if (e > l && f > t) stages.push({ name: e - l > 75 ? name : '', left: l / 6 + '%', w: (e - l) / 6 + '%', top: t + 'px', h: f - t + 'px', bg, fg });
    };
    if (z3) {
      const w = m.sweep, after = m.c.filter((d) => d.i > w.i), leg = m.c.filter((d) => d.i > z3.b && d.i <= w.i);
      box('Accumulation', z3.a, z3.b, z3.hi, z3.lo, 'rgba(255,255,255,.13)', '#fff');
      box('Manipulation', z3.b + 1, w.i, Math.max(...leg.map((d) => d.h)), Math.min(...leg.map((d) => d.l)), 'rgba(255,59,48,.2)', '#fff');
      if (after.length) box('Distribution', w.i + 1, m.i, Math.max(...after.map((d) => d.h)), Math.min(...after.map((d) => d.l)), 'rgba(61,220,107,.13)', '#fff');
    }
    const keyLines = (m.keys || []).filter((k) => !k.taken).map((k) => ({ name: k.name, y: y(k.p) })).filter((k) => k.y > 8 && k.y < H - 8).sort((a, b) => a.y - b.y).filter((k, i, a) => !i || k.y - a[i - 1].y > 16).filter((k, i, a) => s.full || k === a.filter((q) => q.y < y(m.price)).pop() || k === a.find((q) => q.y >= y(m.price))).map((k) => ({ name: k.name, top: k.y + 'px' }));
    const zones = [];
    if (plan) {
      const left = Math.max(0, px(gold ? gold.at : m.i) / 6) + '%', z = (a, b, bg) => zones.push({ left, top: Math.min(y(a), y(b)) + 'px', h: Math.abs(y(a) - y(b)) + 'px', bg });
      z(plan.entry, plan.target, gold ? 'rgba(61,220,107,.2)' : 'rgba(61,220,107,.09)'); z(plan.entry, plan.stop, gold ? 'rgba(255,59,48,.28)' : 'rgba(255,59,48,.13)');
    }
    const marks = (gold && !s.full ? [] : m.sweeps || []).filter((w) => w.i >= first && w.i < first + N).reverse().reduce((a, w) => a.length < (s.full ? 4 : 1) && (!a.length || (a[a.length - 1].i - w.i) * W > 95) ? [...a, w] : a, []).map((w) => ({ left: 'max(42px, ' + (px(w.i) + W / 2) / 6 + '%)', top: Math.min(H - 20, Math.max(0, y(w.level) + (w.dir > 0 ? 3 : -21))) + 'px', text: w.dir > 0 ? 'Low swept' : 'High swept' }));
    const live = m.gaps.filter((g) => g.shut == null && !g.kind).length, note = m.note && m.i <= m.note.until ? m.note : null;
    const stage = !active ? -1 : gold ? 3 : u ? 2 : tr ? 1 : 0;
    const pr = this.pair(), bg = this.big(), bigName = BIG[s.tf][1], lg = this.lag(), way = (d) => d > 0 ? 'Up' : d < 0 ? 'Down' : 'No clear direction', wayC = (d) => d > 0 ? up : d < 0 ? downText : '#fff';
    const lone = !this.sims[m.pal], pal = this.sims[m.pal] || m, sa = m.c.slice(-50), sb = pal.c.slice(-50), na = sa.map((d) => (d.c - sa[0].c) / m.A), nb = sb.map((d) => (d.c - sb[0].c) / pal.A);
    const top2 = Math.max(...na, ...nb), low2 = Math.min(...na, ...nb), pts = (a) => a.map((v, i) => (i / 49 * 300).toFixed(1) + ',' + (8 + (top2 - v) / ((top2 - low2) || 1) * 124).toFixed(1)).join(' ');
    const bc = bg.g.slice(-16), bh = Math.max(...bc.map((d) => d.h)), bl = Math.min(...bc.map((d) => d.l)), by = (v) => 8 + (bh - v) / ((bh - bl) || 1) * 124;
    const lead = lg.v < 0.4 ? 'No clear leader right now.' : lg.k === 0 ? 'Moving at the same time.' : (lg.k > 0 ? pal.name : m.name) + ' is moving first, by about ' + Math.abs(lg.k) + (Math.abs(lg.k) === 1 ? ' candle.' : ' candles.');
    const ok = (name, v, color) => ({ name, v, color: color || up });
    let checkTitle, checks;
    if (u) { const sw = u.sweep || m.sweep, held = m.i - u.at; checkTitle = 'Is this ' + this.word(u.dir) + ' setup still good?'; checks = [ok('Held for', held < 1 ? 'Just found' : held + (held === 1 ? ' candle' : ' candles'), '#fff'), ok(u.dir > 0 ? 'A low was swept first' : 'A high was swept first', 'Yes'), ok('Higher timeframe level', sw.hit === 'early' || !sw.hit ? 'Not reached' : sw.hit === 'gap' ? bigName + ' gap, past halfway' : sw.hit[0].toUpperCase() + sw.hit.slice(1), sw.hit === 'early' || !sw.hit ? downText : up), ok('Turn confirmed (CSD)', sw.csd ? 'Yes' : 'No', sw.csd ? up : downText), ok('Swept stacked ' + (u.dir > 0 ? 'lows' : 'highs') + ' (LRL)', sw.lrl ? 'Yes' : 'No', sw.lrl ? up : '#fff'), ok('Liquidity taken', sw.took || (sw.eq != null && 'Equal ' + (u.dir > 0 ? 'lows' : 'highs')) || 'Recent ' + (u.dir > 0 ? 'low' : 'high'), '#fff'), ok('Power of 3', sw.po3 ? 'Yes' : 'Not clear', sw.po3 ? up : '#fff'), u.g.kind === 'ob' && !u.g.flip ? ok('Order block quality', (pr.smt ? '3' : '2') + ' of 3', pr.smt ? up : yellow) : ok('Gap is still open', 'Yes'), ok('Target', (u.liq ? 'Liquidity' : 'No liquidity near') + ', ' + (Math.abs(u.target - u.entry) / Math.abs(u.entry - u.stop)).toFixed(1) + 'x risk', '#fff'), (pr.x ? ok(pr.x.name + ' agrees', !pr.dir ? 'No clear read' : pr.dir === u.dir ? 'Yes' : 'No', !pr.dir ? '#fff' : pr.dir === u.dir ? up : downText) : ok('Partner market', 'None, check skipped', '#fff')), ok('The ' + bigName + ' agrees', !bg.dir ? 'Flat' : bg.dir === u.dir ? 'Yes' : 'No', !bg.dir ? '#fff' : bg.dir === u.dir ? up : downText), ok('Price to entry', f2(Math.abs(m.price - u.entry)) + ' away', '#fff')]; }
    else if (gold) { checkTitle = 'In a ' + this.word(gold.dir) + ' trade'; checks = [ok('Profit now', this.money(gold.p, true), gold.p < 0 ? downText : up), ok('To target', f2(Math.abs(gold.targetN - m.price)), '#fff'), ok('To stop loss', f2(Math.abs(gold.stopN - m.price)), '#fff'), ok('Open gaps on chart', '' + live, '#fff')]; }
    else { checkTitle = !s.running ? 'Bot is stopped' : !active ? ses.length ? 'Bot is not trading this chart' : 'Outside trading hours' : note ? 'Setup cancelled' : tr ? 'Looking for a ' + this.word(tr) + ' gap' : 'Waiting for a sweep'; checks = [ok('Looking for', tr > 0 ? 'Buys' : tr < 0 ? 'Sells' : 'A high or low to be swept', tr > 0 ? up : tr < 0 ? downText : '#fff'), ok('Open gaps on chart', '' + live, '#fff')]; if (note) checks.unshift(ok('Why', note.text[0].toUpperCase() + note.text.slice(1), downText)); }
    const h = s.hover == null || !data[s.hover] ? null : data[s.hover];
    const step = (name, key, d, min, max, fmt) => ({ name, value: fmt(s[key]), decLabel: 'Lower ' + name.toLowerCase(), incLabel: 'Raise ' + name.toLowerCase(),
      dec: () => this.setState({ [key]: Math.max(min, s[key] - d) }), inc: () => this.setState({ [key]: Math.min(max, s[key] + d) }) });
    const dv = s.dayList ? s.dayList.map((d) => d.v) : [-42, 88, 15, -120, 64, 140, -35, 22, 97, total], dn = s.dayList ? s.dayList.map((d) => d.d) : ['16', '17', '18', '21', '22', '23', '24', '28', '29', '30'], top = Math.max(s.dayList ? 1 : 140, ...dv.map(Math.abs));
    const used = Math.min(100, Math.max(0, -worst / s.limit * 100));
    const reset = (tf) => { if (this.live) { if (tf !== s.tf) this.setState({ tf, hover: null, confirm: false }); return; } if (tf === s.tf) this.day = 0; this.setState({ tf, hover: null, confirm: false, ...this.fresh(tf, tf === s.tf ? 1 + Math.floor(Math.random() * 9999) : 70), ...(tf === s.tf ? { bank: 0, past: s.money ? [] : PAST, clashes: [], last: '', lessons: LESSONS } : { closed: s.closed }) }); };
    return {
      ...this.realView(s),
      toggle: () => s.money && !s.running ? this.setState({ tab: 'real', sure: false }) : this.setState({ running: !s.running }), switchLabel: s.running ? 'Stop bot' : 'Start bot', switchBg: s.running ? '#d3160f' : yellow, switchFg: s.running ? '#fff' : '#0d0d0d',
      stateTitle: s.running ? 'Bot is running' : 'Bot is stopped', dotBg: s.running ? '#0d0d0d' : 'transparent',
      stateText: !s.running ? (s.open.length ? 'No new trades. Open trades keep their stop loss.' : 'No new trades will open.') : !ses.length ? 'Outside trading hours.' : !active ? 'Not trading ' + m.name + '.' : gold ? 'In a ' + m.name + ' ' + this.word(gold.dir) + ' trade.' : u ? 'Holding a ' + this.word(u.dir) + ' setup at ' + f2(u.entry) + '.' : tr ? 'Looking for a ' + this.word(tr) + ' gap.' : 'Waiting for a sweep.',
      marketTitle: m.name + ', ' + m.sym, spread: m.spread, chartTitle: active ? 'Bot looking for trades on ' + m.name : m.name + ', bot not trading',
      pickText: MARKETS.filter((k) => s.on[k.key]).length + ' of ' + (CORE.length + s.added.length) + ' switched on. The bot scans them all at the same time.',
      feed: s.feed || (s.money ? 'Real account ' + REAL : 'Demo account ' + ACC) + ', made-up prices',
      canSwitch: !!s.account, goLogin: () => this.openLogin(), isHome: s.tab === 'home', isCharts: s.tab === 'charts', ...this.perkView(s), ...this.studyView(s), ...this.pastView(s, paint), ...this.backView(s), ...this.readyView(s),
      hours: HOURS.map((h) => { const on = s.hours[h.key], now = ses.includes(h); return { name: h.name, time: h.key === 'any' ? 'Day and night, for testing' : hhmm(h.a) + ' to ' + hhmm(h.b) + (now ? (this.clock < h.a ? ', getting ready' : ', now') : h.prep ? ', setups from ' + hhmm(h.a - h.prep) : ''), color: now ? yellow : '#b5b5b5', on, label: (on ? 'Stop trading ' : 'Trade ') + h.name, swText: on ? 'On' : 'Off', swBg: on ? yellow : '#262626', swFg: on ? '#0d0d0d' : '#fff', flip: () => this.setState((q) => ({ hours: { ...q.hours, [h.key]: !q.hours[h.key] } })) }; }),
      menu: [['home', 'Dashboard'], ['charts', 'Charts'], ['plan', 'Strategy'], ['perks', 'Bot perks'], ['past', 'Trade history'], ...(this.live && !s.ai ? [] : [['study', 'Trade study']]), ['back', 'Backtest'], ['set', 'Settings']].map(([k, name]) => ({ name, on: s.tab === k, go: () => this.setState({ tab: k, hover: null }), fg: s.tab === k ? '#fff' : '#c4c4c4', back: s.tab === k ? '#2b2b2b' : 'transparent', d: ICONS[k] })),
      watch: MARKETS.filter((k) => !this.sims[k.key].off && (s.on[k.key] || k.key === s.view)).map((k) => ({ name: k.name, here: k.key === s.view, bg: k.key === s.view ? yellow : '#262626', fg: k.key === s.view ? '#0d0d0d' : '#fff', see: () => { this.sims[k.key].dom = null; this.setState({ view: k.key, hover: null, back: 0 }); } })),
      groups: ['Metals', 'Indices', ...GROUPS.filter((g) => g !== 'Metals' && g !== 'Indices')].map((name) => ({ name, isMetals: name === 'Metals', markets: [...MARKETS.filter((k) => CORE.includes(k.key)), ...s.added.map((q) => MORE.find((k) => k.key === q))].filter((k) => this.groupOf(k) === name).map((k) => {
        const x = this.sims[k.key], on = !!s.on[k.key], t = s.open.find((o) => o.mk === k.key), here = s.view === k.key;
        const status = x.off ? 'Not on this account' : t ? 'In a ' + this.word(t.dir) + ', ' + this.money(t.p, true) : !on ? 'Off' : !s.running ? 'Bot stopped' : x.setup ? 'Holding ' + this.word(x.setup.dir) : 'Scanning';
        return { extra: !CORE.includes(k.key), own: CORE.includes(k.key), drop: () => this.dropPair(k.key), dropLabel: 'Remove ' + k.name, name: k.name, sym: k.sym, status, here, price: x.off ? 'No price' : x.price.toLocaleString('en-US', { minimumFractionDigits: k.dec, maximumFractionDigits: k.dec }), color: t ? (t.p < 0 ? downText : up) : on && s.running && x.setup ? yellow : '#c4c4c4', dot: t ? (t.p < 0 ? downText : up) : !on || !s.running || x.off ? '#6a6a6a' : x.setup ? yellow : '#fff', edge: here ? yellow : 'transparent', border: here ? '2px solid ' + yellow : '2px solid #363636',
          on, label: (on ? 'Stop trading ' : 'Trade ') + k.name, swText: on ? 'On' : 'Off', swBg: on ? yellow : '#262626', swFg: on ? '#0d0d0d' : '#fff',
          see: () => { if (x.off) return; x.dom = null; this.setState({ view: k.key, tab: 'home', hover: null, back: 0 }); }, flip: () => this.setState((q) => ({ on: { ...q.on, [k.key]: !q.on[k.key] } })) };
      }) })).filter((g) => g.markets.length),
      price: f2(m.price), today: this.money(total, true), split: this.money(closedPL, true) + ' closed, ' + this.money(openPL, true) + ' open',
      equity: this.money(s.account ? s.account.equity : startOf(s) + s.bank + total), balance: this.money(s.account ? s.account.balance : startOf(s) + s.bank + closedPL),
      frames: ['1m', '5m', '15m', '1h'].map((k) => ({ label: k, on: k === s.tf, bg: k === s.tf ? yellow : '#262626', fg: k === s.tf ? '#0d0d0d' : '#fff', pick: () => reset(k) })),
      pause: () => this.setState({ playing: !s.playing }), pauseLabel: s.playing ? 'Pause' : 'Play', faster: () => this.setState({ fast: !s.fast }), speedLabel: s.fast ? 'Slow down' : 'Speed up', restart: () => reset(s.tf),
      H, appH: 'calc(100vh - ' + (s.top || 0) + 'px)', steps: STEPS.map((p, i) => ({ ...p, now: i === stage ? 'step' : 'false', bg: i === stage ? yellow : '#1a1a1a', fg: i === stage ? '#0d0d0d' : i < stage ? '#fff' : '#a3a3a3', accent: i === stage ? '#0d0d0d' : i < stage ? up : '#7a7a7a' })),
      readout: h ? 'Open ' + f2(h.o) + ', high ' + f2(h.h) + ', low ' + f2(h.l) + ', close ' + f2(h.c) : hhmm(this.clock) + ' London time' + (guess.list.length ? '. Dashed candles are only a guess.' : ''),
      proj: s.proj, projOn: guess.list.length > 0, projBg: s.proj ? yellow : '#1d1d1d', projFg: s.proj ? '#0d0d0d' : '#fff', projLabel: s.proj ? 'Projection on' : 'Projection off', flipProj: () => this.setState({ proj: !s.proj }), projX: N * W + W * 0.25,
      ghosts: guess.list.map((d, i) => ({ cx: (N + i + 1) * W, x: (N + i + 0.66) * W, w: W * 0.68, y1: y(d.h), y2: y(d.l), y: y(Math.max(d.o, d.c)), h: Math.max(1.5, Math.abs(y(d.o) - y(d.c))), color: d.c >= d.o ? up : down })),
      addOpen: s.addOpen, addArrow: s.addOpen ? 'M6 15l6-6 6 6' : 'M6 9l6 6 6-6', addFlip: () => this.setState({ addOpen: !s.addOpen, addText: '' }), addMsg: s.addMsg, addKey: (e) => { if (e.key === 'Escape') this.setState({ addOpen: false, addText: '' }); },
      ...(() => { if (!s.addOpen) return { addGroups: [], addOwn: false, addNote: '' }; const f = this.findPairs(s), row = (k) => ({ name: k.name, sym: k.sym, label: 'Add ' + k.name, go: () => this.addPair(k.key) });
        return { addGroups: (s.addText.trim() ? [{ name: 'Found', list: f.list.slice(0, 30).map(row) }] : GROUPS.map((g) => ({ name: g, list: f.list.filter((k) => k.group === g).slice(0, 60).map(row) }))).filter((g) => g.list.length), addOwn: !!f.own, ownName: f.own ? 'Add ' + f.own.name : '', ownSub: f.own && f.own.group === 'Currencies' ? f.own.sym : 'Exactly as you typed it', ownGo: () => f.own && this.addOwn(f.own), addNote: f.note }; })(),
      addText: s.addText, addType: (e) => { const v = e.target.value; this.setState({ addText: v }); }, addEnter: (e) => { if (e.key !== 'Enter') return; const f = this.findPairs(this.state); if (plain(this.state.addText).length < 2) return; if (f.own && !(f.list.length && plain(f.list[0].name).startsWith(plain(this.state.addText)))) this.addOwn(f.own); else if (f.list.length && !f.note) this.addPair(f.list[0].key); },
      leave: () => this.setState({ hover: null }),
      candles: data.map((d, i) => ({ cx: (i + 0.5) * W, x: (i + 0.16) * W, w: W * 0.68, hx: i * W, hw: W, y1: y(d.h), y2: y(d.l), y: y(Math.max(d.o, d.c)), h: Math.max(1.5, Math.abs(y(d.o) - y(d.c))), color: d.c >= d.o ? up : down, hover: s.hover === i ? '#333' : 'transparent', enter: () => this.setState({ hover: i }) })),
      wider: () => this.view({ zoom: s.zoom / 1.35 }), narrower: () => this.view({ zoom: s.zoom * 1.35 }), taller: () => this.view({ stretch: s.stretch * 1.35 }), shorter: () => this.view({ stretch: s.stretch / 1.35 }), fit: () => this.view({ zoom: 46, stretch: 1, back: 0 }),
      down: (e) => this.press(e, 'pan'), axisDown: (e) => this.press(e, 'axis'), move: (e) => this.drag(e), lift: (e) => { if (this.fingers) this.fingers.delete(e.pointerId); },
      mine: pts(na), theirs: pts(nb), myName: m.name, palName: pal.name, palTitle: lone ? m.name + ' on its own' : m.name + ' and ' + pal.name, hasPal: !lone, noPal: lone, palWay: lone ? '' : way(pr.dir), palColor: wayC(pr.dir), lead,
      smt: pr.smt ? (m.sweep.dir > 0 ? 'SMT: ' + m.name + ' swept its low, ' + pal.name + ' did not.' : 'SMT: ' + m.name + ' swept its high, ' + pal.name + ' did not.') : 'No SMT right now.',
      bigTitle: s.tf + ' and ' + bigName, bigWay: way(bg.dir), bigColor: wayC(bg.dir), bigText: (bg.inv ? 'A ' + bigName + ' gap was closed through (iFVG). ' : 'Direction over the last finished ' + bigName + ' candles. ') + (bg.dir ? 'The bot only takes ' + (bg.dir > 0 ? 'buys' : 'sells') + '.' : 'Both directions allowed.'),
      bigCandles: bc.map((d, i) => { const w = 300 / Math.max(10, bc.length); return { cx: (i + 0.5) * w, x: (i + 0.2) * w, w: w * 0.6, y1: by(d.h), y2: by(d.l), y: by(Math.max(d.o, d.c)), h: Math.max(1.5, Math.abs(by(d.o) - by(d.c))), color: d.c >= d.o ? up : down }; }),
      isPlan: s.tab === 'plan', isSet: s.tab === 'set', ...this.nowView(s, total, worst), full: s.full, fullLabel: s.full ? 'Show less' : 'Show all', flipFull: () => this.setState({ full: !s.full }), levels, boxes, tags, zones, stages, keyLines, marks, checkTitle, checks, log: m.log, clashes: s.clashes || [], noClash: !(s.clashes || []).length, clashTitle: 'Collisions today' + ((s.clashes || []).length ? ' (' + s.clashes.length + ')' : ''),
      open: s.open.map((t) => ({ ...paint(t), title: this.sims[t.mk].name + ' ' + t.side.toLowerCase(), closeLabel: 'Close ' + t.sym + ' trade', close: () => this.closeTrades([t.id], { confirm: false }) })),
      closed: s.closed.slice(0, 5).map(paint), moreClosed: s.closed.length > 5 ? 'And ' + (s.closed.length - 5) + ' earlier' : '', hasOpen: s.open.length > 0, noOpen: !s.open.length,
      canCloseAll: s.open.length > 0 && !s.confirm, confirming: s.confirm && s.open.length > 0,
      askClose: () => this.setState({ confirm: true }), cancelClose: () => this.setState({ confirm: false }),
      closeAll: () => this.closeTrades(s.open.map((t) => t.id), { confirm: false, running: false }),
      worst: this.money(worst, true), limitNeg: '−' + (this.cur || '$') + s.limit, used: used + '%', usedText: Math.round(used) + '% of today\'s loss limit at risk',
      limits: [step('Daily loss limit', 'limit', 50, 50, 1000, (v) => (this.cur || '$') + v), step('Risk per trade', 'risk', 0.25, 0.25, 3, (v) => v + '%'), step('Max open trades', 'max', 1, 1, 10, (v) => '' + v)],
      dayFrom: s.dayList ? dn[0] : '16 Dec', dayTo: s.dayList ? 'Today, ' + dn[dn.length - 1] : 'Today, 30 Dec', demo: !s.account,
      days: dv.map((v, i) => { const b = Math.max(2, Math.abs(v) / top * 78); return { v: (v < 0 ? '−' : '') + Math.abs(Math.round(v)), tip: dn[i] + (s.dayList ? ': ' : ' Dec: ') + this.money(v, true), top: (v < 0 ? 96 : 96 - b) + 'px', h: b + 'px', ly: (v < 0 ? 98 + b : 78 - b) + 'px', color: v < 0 ? down : up, r: v < 0 ? '0 0 4px 4px' : '4px 4px 0 0' }; })
    };
  }
}
