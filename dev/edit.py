import os, re
os.chdir(os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'dashboard-source'))
s=open('../dev/before.html').read()
def r(a,b):
    global s; assert s.count(a)==1,(s.count(a),a[:80]); s=s.replace(a,b)
r('.t{border-collapse','@keyframes fl{from{opacity:1}50%{opacity:.15}to{opacity:1}}\n.flash{animation:fl .5s linear 7}\n.off{opacity:0;transition:opacity 1s}\n@media(prefers-reduced-motion:reduce){.flash{animation:none}.off{transition:none}}\n.t{border-collapse')
r('>Sample data, not live prices<','>Simulated prices, not the real market<')
r('line-height: 1; letter-spacing: -0.03em; margin-top: 6px">4,326.80<','line-height: 1; letter-spacing: -0.03em; margin-top: 6px">{{ price }}<')
r('flex: 0 1 250px','flex: 0 1 250px; min-height: 72px')
r('>Gold, XAU/USD<','>{{ marketTitle }}<'); r('>Spread 0.30<','>Spread {{ spread }}<')
# chart section
i=s.index('<section>\n<div style="display: flex; flex-wrap: wrap; gap: 8px 20px; align-items: center; justify-content: space-between">\n<h2 style="margin: 0; font-size: 20px">Gold price')
j=s.index('</section>',i)+len('</section>')
btn='min-height: 44px; padding: 0 14px; border: 1px solid #7a7a7a; border-radius: 6px; background: #0d0d0d; color: #fff'
s=s[:i]+f'''<section>
<div style="display: flex; flex-wrap: wrap; gap: 8px 20px; align-items: center; justify-content: space-between">
<h2 style="margin: 0; font-size: 20px">{{{{ chartTitle }}}}</h2>
<div style="display: flex; flex-wrap: wrap; gap: 4px">
<sc-for list="{{{{ frames }}}}" as="f" hint-placeholder-count="3">
<button aria-pressed="{{{{ f.on }}}}" onClick="{{{{ f.pick }}}}" style="min-height: 44px; min-width: 52px; border: 0; border-radius: 6px; font-weight: 600; background: {{{{ f.bg }}}}; color: {{{{ f.fg }}}}">{{{{ f.label }}}}</button>
</sc-for>
<button onClick="{{{{ pause }}}}" style="{btn}; min-width: 76px">{{{{ pauseLabel }}}}</button>
<button onClick="{{{{ faster }}}}" style="{btn}">{{{{ speedLabel }}}}</button>
<button onClick="{{{{ restart }}}}" style="{btn}">Restart</button>
</div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 4px; margin-top: 12px">
<sc-for list="{{{{ watch }}}}" as="k" hint-placeholder-count="2"><button onClick="{{{{ k.see }}}}" aria-pressed="{{{{ k.here }}}}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; font-weight: 600; background: {{{{ k.bg }}}}; color: {{{{ k.fg }}}}">{{{{ k.name }}}}</button></sc-for>
</div>
<ol style="list-style: none; margin: 14px 0 0; padding: 0; display: grid; grid-template-columns: repeat(4, minmax(0, 1fr)); gap: 4px">
<sc-for list="{{{{ steps }}}}" as="p" hint-placeholder-count="3"><li style="padding: 9px 4px; font-size: 14px; font-weight: 600; text-align: center; background: {{{{ p.bg }}}}; color: {{{{ p.fg }}}}">{{{{ p.name }}}}</li></sc-for>
</ol>
<div style="font-size: 14px; color: #b5b5b5; min-height: 22px; margin-top: 10px">{{{{ readout }}}}</div>
<div style="display: flex; height: 400px" onMouseLeave="{{{{ leave }}}}">
<div onPointerDown="{{{{ down }}}}" onPointerMove="{{{{ move }}}}" onPointerUp="{{{{ lift }}}}" onPointerCancel="{{{{ lift }}}}" style="position: relative; flex: 1 1 0; min-width: 0; height: 400px; overflow: hidden; touch-action: pan-y; cursor: grab; user-select: none">
<svg viewBox="0 0 600 400" preserveAspectRatio="none" role="img" aria-label="Simulated candles with boxes on each fair value gap the bot has found" style="position: absolute; inset: 0; width: 100%; height: 400px; display: block">
<sc-for list="{{{{ levels }}}}" as="l" hint-placeholder-count="4"><line x1="0" x2="600" y1="{{{{ l.y }}}}" y2="{{{{ l.y }}}}" stroke="{{{{ l.stroke }}}}" stroke-width="1.5" stroke-dasharray="{{{{ l.dash }}}}" vector-effect="non-scaling-stroke"></line></sc-for>
<sc-for list="{{{{ candles }}}}" as="c" hint-placeholder-count="44"><g onMouseEnter="{{{{ c.enter }}}}"><rect x="{{{{ c.hx }}}}" y="0" width="{{{{ c.hw }}}}" height="400" fill="{{{{ c.hover }}}}"></rect><line x1="{{{{ c.cx }}}}" x2="{{{{ c.cx }}}}" y1="{{{{ c.y1 }}}}" y2="{{{{ c.y2 }}}}" stroke="{{{{ c.color }}}}" stroke-width="1.5" vector-effect="non-scaling-stroke"></line><rect x="{{{{ c.x }}}}" y="{{{{ c.y }}}}" width="{{{{ c.w }}}}" height="{{{{ c.h }}}}" fill="{{{{ c.color }}}}"></rect></g></sc-for>
</svg>
<sc-for list="{{{{ zones }}}}" as="z" hint-placeholder-count="2"><div style="position: absolute; pointer-events: none; right: 0; left: {{{{ z.left }}}}; top: {{{{ z.top }}}}; height: {{{{ z.h }}}}; background: {{{{ z.bg }}}}"></div></sc-for>
<sc-for list="{{{{ marks }}}}" as="w" hint-placeholder-count="1"><div style="position: absolute; pointer-events: none; left: {{{{ w.left }}}}; top: {{{{ w.top }}}}; transform: translateX(-50%); font-size: 13px; line-height: 18px; font-weight: 600; white-space: nowrap; color: #fff">{{{{ w.text }}}}</div></sc-for>
<sc-for list="{{{{ boxes }}}}" as="b" hint-placeholder-count="3"><div class="{{{{ b.cls }}}}" style="position: absolute; pointer-events: none; right: 0; left: {{{{ b.left }}}}; top: {{{{ b.top }}}}; height: {{{{ b.h }}}}; background: {{{{ b.bg }}}}; border: {{{{ b.border }}}}"></div></sc-for>
<sc-for list="{{{{ tags }}}}" as="g" hint-placeholder-count="1"><div style="position: absolute; pointer-events: none; right: 4px; top: {{{{ g.top }}}}; padding: 1px 6px; font-size: 13px; line-height: 18px; font-weight: 700; white-space: nowrap; background: {{{{ g.bg }}}}; color: #0d0d0d">{{{{ g.text }}}}</div></sc-for>
</div>
<div onPointerDown="{{{{ axisDown }}}}" onPointerMove="{{{{ move }}}}" onPointerUp="{{{{ lift }}}}" onPointerCancel="{{{{ lift }}}}" style="position: relative; flex: 0 0 84px; overflow: hidden; touch-action: none; cursor: ns-resize; user-select: none">
<sc-for list="{{{{ levels }}}}" as="l" hint-placeholder-count="4"><div style="position: absolute; left: 0; right: 0; top: {{{{ l.top }}}}; padding: 1px 0 1px 8px; font-size: 13px; line-height: 16px; font-weight: 600; background: {{{{ l.bg }}}}; color: {{{{ l.fg }}}}">{{{{ l.name }}}}<br>{{{{ l.price }}}}</div></sc-for>
</div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 4px; margin-top: 10px">
<button onClick="{{{{ wider }}}}" style="{btn}">Zoom in</button><button onClick="{{{{ narrower }}}}" style="{btn}">Zoom out</button><button onClick="{{{{ taller }}}}" style="{btn}">Longer candles</button><button onClick="{{{{ shorter }}}}" style="{btn}">Shorter candles</button><button onClick="{{{{ fit }}}}" style="{btn}">Reset view</button>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 4px 20px; font-size: 14px; color: #b5b5b5; margin-top: 12px">
<span style="display: flex; align-items: center; gap: 6px"><span style="width: 18px; height: 12px; background: rgba(61,220,107,.25); border: 1px solid #3ddc6b"></span>Buy gap</span>
<span style="display: flex; align-items: center; gap: 6px"><span style="width: 18px; height: 12px; background: rgba(255,59,48,.25); border: 1px solid #ff3b30"></span>Sell gap</span>
<span style="display: flex; align-items: center; gap: 6px"><span style="width: 18px; height: 12px; border: 2px solid #ffd21f"></span>Setup the bot is holding</span>
<span style="display: flex; align-items: center; gap: 6px"><span style="width: 18px; height: 12px; border: 2px dashed #b5b5b5"></span>Order or rejection block</span>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 24px 40px; margin-top: 24px">
<div style="flex: 1 1 280px; min-width: 0; background: #1d1d1d; border-radius: 8px; padding: 16px">
<div style="display: flex; gap: 12px; justify-content: space-between; align-items: baseline"><h3 style="margin: 0; font-size: 17px">{{{{ palTitle }}}}</h3><strong style="color: {{{{ palColor }}}}; text-align: right">{{{{ palWay }}}}</strong></div>
<svg width="300" height="140" viewBox="0 0 300 140" preserveAspectRatio="none" role="img" style="display: block; width: 100%; height: 140px; margin: 10px 0" aria-label="The two paired markets drawn over each other"><polyline points="{{{{ theirs }}}}" fill="none" stroke="#fff" stroke-width="2" vector-effect="non-scaling-stroke"></polyline><polyline points="{{{{ mine }}}}" fill="none" stroke="#ffd21f" stroke-width="2" vector-effect="non-scaling-stroke"></polyline></svg>
<div style="display: flex; flex-wrap: wrap; gap: 4px 16px; font-size: 14px; color: #b5b5b5"><span style="display: flex; align-items: center; gap: 6px"><span style="width: 16px; height: 3px; background: #ffd21f"></span>{{{{ myName }}}}</span><span style="display: flex; align-items: center; gap: 6px"><span style="width: 16px; height: 3px; background: #fff"></span>{{{{ palName }}}}</span><span>Moves scaled to match</span></div>
<div style="margin-top: 8px; font-size: 15px; min-height: 66px">{{{{ lead }}}}<br>{{{{ smt }}}}</div>
</div>
<div style="flex: 1 1 280px; min-width: 0; background: #1d1d1d; border-radius: 8px; padding: 16px">
<div style="display: flex; gap: 12px; justify-content: space-between; align-items: baseline"><h3 style="margin: 0; font-size: 17px">{{{{ bigTitle }}}}</h3><strong style="color: {{{{ bigColor }}}}; text-align: right">{{{{ bigWay }}}}</strong></div>
<svg width="300" height="140" viewBox="0 0 300 140" preserveAspectRatio="none" role="img" style="display: block; width: 100%; height: 140px; margin: 10px 0" aria-label="Candles on the bigger timeframe"><sc-for list="{{{{ bigCandles }}}}" as="c" hint-placeholder-count="12"><g><line x1="{{{{ c.cx }}}}" x2="{{{{ c.cx }}}}" y1="{{{{ c.y1 }}}}" y2="{{{{ c.y2 }}}}" stroke="{{{{ c.color }}}}" stroke-width="1.5" vector-effect="non-scaling-stroke"></line><rect x="{{{{ c.x }}}}" y="{{{{ c.y }}}}" width="{{{{ c.w }}}}" height="{{{{ c.h }}}}" fill="{{{{ c.color }}}}"></rect></g></sc-for></svg>
<div style="font-size: 15px">{{{{ bigText }}}}</div>
</div>
</div>
<div style="display: flex; flex-wrap: wrap; gap: 24px 40px; margin-top: 24px">
<div style="flex: 1 1 260px; min-height: 470px">
<h3 style="margin: 0 0 6px; font-size: 17px">{{{{ checkTitle }}}}</h3>
<sc-for list="{{{{ checks }}}}" as="k" hint-placeholder-count="4"><div style="display: flex; gap: 12px; justify-content: space-between; padding: 9px 0; border-top: 1px solid #363636"><span>{{{{ k.name }}}}</span><strong style="color: {{{{ k.color }}}}; text-align: right">{{{{ k.v }}}}</strong></div></sc-for>
</div>
<div style="flex: 1 1 300px; min-height: 226px">
<h3 style="margin: 0 0 6px; font-size: 17px">Bot log</h3>
<sc-for list="{{{{ log }}}}" as="k" hint-placeholder-count="5"><div style="display: flex; gap: 12px; padding: 7px 0; border-top: 1px solid #363636; font-size: 15px"><span style="color: #b5b5b5">{{{{ k.time }}}}</span><span style="color: {{{{ k.color }}}}">{{{{ k.text }}}}</span></div></sc-for>
</div>
</div>
</section>'''+s[j:]
r('</sc-for>\n</section>\n</div>\n\n<aside','</sc-for>\n<div style="font-size: 14px; color: #b5b5b5">{{ moreClosed }}</div>\n</section>\n</div>\n\n<aside')
i=s.index('<div style="display: flex; flex-direction: column; gap: 10px">\n<div><strong>Buy when'); j=s.index('</section>',i)
s=s[:i]+'''<div style="display: flex; flex-direction: column; gap: 10px">
<div><strong>First</strong><br>Wait for a high or low to be swept</div>
<div><strong>Then look for</strong><br>An order block confirmed by a body close past its opening price, with a fair value gap</div>
<div><strong>If there is none</strong><br>A fair value gap after price turns (CSD). Overlapping gaps first, then flipped gaps, then plain gaps, then rejection blocks</div>
<div><strong>Compare</strong><br>The paired market and the bigger timeframe must not point the other way</div>
<div><strong>Get in when</strong><br>Price comes back to the order block, or halfway into the gap or rejection block</div>
<div><strong>Cancel when</strong><br>The other side gets swept, a gap forms the other way, or a comparison turns against it</div>
<div><strong>Stop loss</strong><br>Just past the protected swing point</div>
<div><strong>Target</strong><br>The next liquidity: an old high or low, or the Asia, London, previous day, week, month or year high or low. At least 2 times the risk. If none is near, 4 times.</div>
</div>
'''+s[j:]
r('"height":1370','"height":2180')
r('and you connect your broker.','and you connect MetaTrader 5.')
r('At least 2 times the risk. If none is near, 4 times.</div>','At least 2 times the risk. If none is near, 4 times. Once a trade is up 2 times the risk, the stop moves to entry.</div>\n<div><strong>Platform</strong><br>MetaTrader 5, demo account only</div>')
r('<section>\n<h2 style="margin: 0; font-size: 20px">Last 10','<section>\n<h2 style="margin: 0; font-size: 20px">Trading hours</h2>\n<div style="font-size: 14px; color: #b5b5b5; margin: 4px 0 10px">London time. The demo skips the hours in between.</div>\n<sc-for list="{{ hours }}" as="h" hint-placeholder-count="4"><div style="display: flex; gap: 12px; align-items: center; justify-content: space-between; padding: 8px 0; border-top: 1px solid #363636"><span>{{ h.name }}<br><span style="font-size: 14px; color: {{ h.color }}">{{ h.time }}</span></span><button onClick="{{ h.flip }}" aria-pressed="{{ h.on }}" aria-label="{{ h.label }}" style="flex: none; width: 60px; min-height: 44px; border: 1px solid #7a7a7a; border-radius: 6px; font-weight: 700; background: {{ h.swBg }}; color: {{ h.swFg }}">{{ h.swText }}</button></div></sc-for>\n</section>\n\n<section>\n<h2 style="margin: 0; font-size: 20px">Last 10')
r('</header>','</header>\n<nav aria-label="Menu" style="display: flex; gap: 4px; padding: 0 clamp(16px, 3vw, 40px)"><sc-for list="{{ menu }}" as="t" hint-placeholder-count="2"><button onClick="{{ t.go }}" aria-pressed="{{ t.on }}" style="min-height: 48px; padding: 0 16px; border: 0; border-bottom: {{ t.line }}; background: transparent; font-weight: 700; color: {{ t.fg }}">{{ t.name }}</button></sc-for></nav>')
r('<main style','<sc-if value="{{ isHome }}" hint-placeholder-val="{{ true }}">\n<main style')
r('</main>',"""</main>
</sc-if>
<sc-if value="{{ isCharts }}" hint-placeholder-val="{{ false }}">
<main style="padding: 28px clamp(16px, 3vw, 40px) 48px; display: flex; flex-direction: column; gap: 32px">
<div><h2 style="margin: 0; font-size: 28px">Charts to trade</h2><p style="margin: 6px 0 0; color: #b5b5b5">{{ pickText }} Tap a name to watch that chart.</p></div>
<sc-for list="{{ groups }}" as="g" hint-placeholder-count="3"><section>
<h3 style="margin: 0 0 10px; font-size: 18px">{{ g.name }}</h3>
<div style="display: grid; grid-template-columns: repeat(auto-fill, minmax(min(100%, 300px), 1fr)); gap: 12px">
<sc-for list="{{ g.markets }}" as="k" hint-placeholder-count="2"><div style="display: flex; align-items: center; border: {{ k.border }}; border-radius: 6px">
<button onClick="{{ k.see }}" aria-pressed="{{ k.here }}" style="flex: 1 1 0; min-width: 0; min-height: 112px; padding: 14px 8px 14px 18px; border: 0; background: transparent; color: #fff; text-align: left; line-height: 1.35"><strong style="font-size: 18px">{{ k.name }}</strong> <span style="font-size: 14px; color: #b5b5b5">{{ k.sym }}</span><br><span style="font-size: 24px; font-weight: 700">{{ k.price }}</span><br><span style="font-size: 15px; color: {{ k.color }}">{{ k.status }}</span></button>
<button onClick="{{ k.flip }}" aria-pressed="{{ k.on }}" aria-label="{{ k.label }}" style="flex: none; width: 68px; min-height: 48px; margin-right: 16px; border: 1px solid #7a7a7a; border-radius: 6px; font-weight: 700; background: {{ k.swBg }}; color: {{ k.swFg }}">{{ k.swText }}</button>
</div></sc-for>
</div>
</section></sc-for>
</main>
</sc-if>""")
r('{{ t.why }}</span><strong style="color','{{ t.why }}</span><strong style="white-space: nowrap; color')
r('Simulated prices, not the real market','{{ feed }}')
r('<span>16 Dec</span><span>Today, 30 Dec</span>','<span>{{ dayFrom }}</span><span>{{ dayTo }}</span>')
r('Profit or loss per day, in dollars','Profit or loss per day')
a=s.index('<button onClick="{{ pause }}"'); b=s.index('</button>',s.index('{{ restart }}',a))+9
s=s[:a]+'<sc-if value="{{ demo }}" hint-placeholder-val="{{ true }}">'+s[a:b]+'</sc-if>'+s[b:]
a=s.index('<sc-for list="{{ zones }}"')
s=s[:a]+'<sc-for list="{{ stages }}" as="p" hint-placeholder-count="0"><div style="position: absolute; left: {{ p.left }}; width: {{ p.w }}; top: {{ p.top }}; height: {{ p.h }}; background: {{ p.bg }}; border: 1px solid rgba(255,255,255,.35); pointer-events: none; overflow: hidden"><span style="font-size: 12px; font-weight: 600; padding: 0 4px; color: {{ p.fg }}">{{ p.name }}</span></div></sc-for>\n'+s[a:]
r('<div><strong>First</strong><br>Wait for a high or low to be swept</div>','<div><strong>Power of 3</strong><br>A quiet range builds (accumulation), a high or low is swept (manipulation), then trade the move away (distribution)</div>\n<div><strong>Must reach</strong><br>A key level on a higher timeframe: halfway into a gap, or an old high or low. If not, no trade</div>')
r('London time. The demo skips the hours in between.','London time.')
a=s.index('<sc-for list="{{ zones }}"')
s=s[:a]+'<sc-for list="{{ keyLines }}" as="k" hint-placeholder-count="0"><div style="position: absolute; left: 0; right: 0; top: {{ k.top }}; border-top: 1px dotted #ffd21f; pointer-events: none"><span style="position: absolute; left: 0; top: -16px; font-size: 12px; line-height: 15px; color: #ffd21f">{{ k.name }}</span></div></sc-for>\n'+s[a:]
BACK="""
<sc-if value="{{ isBack }}" hint-placeholder-val="{{ false }}">
<main style="padding: 28px clamp(16px, 3vw, 40px) 48px; display: flex; flex-direction: column; gap: 28px">
<div style="display: flex; flex-wrap: wrap; gap: 20px 40px; align-items: flex-end; justify-content: space-between">
<div style="flex: 1 1 380px; max-width: 70ch"><h2 style="margin: 0; font-size: 28px">Backtest</h2><p style="margin: 6px 0 0; color: #b5b5b5">See what the bot would have done on a day that already happened. No orders are sent. {{ btUses }}</p></div>
<sc-if value="{{ btReady }}" hint-placeholder-val="{{ true }}"><div style="display: flex; flex-wrap: wrap; gap: 12px"><button onClick="{{ btToday }}" style="min-height: 48px; padding: 0 22px; border: 1px solid #ffd21f; border-radius: 6px; font-weight: 700; background: #ffd21f; color: #0d0d0d">Test today</button><button onClick="{{ btBefore }}" style="min-height: 48px; padding: 0 22px; border: 1px solid #ffd21f; border-radius: 6px; font-weight: 700; background: transparent; color: #ffd21f">Test the day before</button></div></sc-if>
</div>
<sc-if value="{{ btNeed }}" hint-placeholder-val="{{ false }}"><p style="margin: 0">Switch on at least one chart and one of the trading hours first.</p></sc-if>
<sc-if value="{{ btError }}" hint-placeholder-val="{{ false }}"><p role="alert" style="margin: 0; padding: 14px 18px; border: 1px solid #ff5a50; border-radius: 6px">{{ btError }}</p></sc-if>
<sc-if value="{{ btBusy }}" hint-placeholder-val="{{ false }}"><div role="status"><div style="margin-bottom: 8px">Testing, {{ btDone }} done</div><div style="height: 12px; background: #363636; border-radius: 4px; overflow: hidden"><div style="height: 12px; width: {{ btDone }}; background: #ffd21f"></div></div></div></sc-if>
<sc-if value="{{ btShow }}" hint-placeholder-val="{{ false }}">
<section>
<div style="color: #b5b5b5">{{ btDay }}</div>
<h3 style="margin: 2px 0 0; font-size: clamp(24px, 4vw, 36px); line-height: 1.15; color: {{ btColor }}">{{ btTitle }}</h3>
<p style="margin: 6px 0 0; color: #b5b5b5">{{ btNote }}</p>
<div style="display: grid; grid-template-columns: repeat(auto-fit, minmax(140px, 1fr)); gap: 16px 24px; margin-top: 20px"><sc-for list="{{ btFacts }}" as="t" hint-placeholder-count="4"><div style="border-top: 1px solid #363636; padding-top: 10px"><div style="font-size: 14px; color: #b5b5b5">{{ t.k }}</div><div style="font-size: 24px; font-weight: 700; color: {{ t.c }}">{{ t.v }}</div></div></sc-for></div>
</section>
<section>
<div style="display: flex; flex-wrap: wrap; gap: 12px 24px; align-items: center; justify-content: space-between"><div><h3 style="margin: 0; font-size: 20px">{{ btChart }}</h3><div style="font-size: 14px; color: #b5b5b5">{{ btSize }}</div></div>
<div style="display: flex; flex-wrap: wrap; gap: 8px"><sc-if value="{{ btZoomed }}" hint-placeholder-val="{{ false }}"><button onClick="{{ btWhole }}" style="min-height: 44px; padding: 0 16px; border: 1px solid #7a7a7a; border-radius: 6px; background: transparent; color: #fff">Show whole day</button></sc-if><sc-for list="{{ btKeys }}" as="k" hint-placeholder-count="2"><button onClick="{{ k.go }}" aria-pressed="{{ k.on }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; font-weight: 600; background: {{ k.bg }}; color: {{ k.fg }}">{{ k.name }}</button></sc-for></div></div>
<div style="position: relative; height: 320px; margin-top: 14px; overflow: hidden">
<svg width="600" height="320" viewBox="0 0 600 320" preserveAspectRatio="none" role="img" aria-label="Candles from the tested day with the trades marked" style="position: absolute; inset: 0; width: 100%; height: 320px; display: block"><sc-for list="{{ btCandles }}" as="c" hint-placeholder-count="40"><g><line x1="{{ c.cx }}" x2="{{ c.cx }}" y1="{{ c.y1 }}" y2="{{ c.y2 }}" stroke="{{ c.color }}" stroke-width="1.5" vector-effect="non-scaling-stroke"></line><rect x="{{ c.x }}" y="{{ c.y }}" width="{{ c.w }}" height="{{ c.h }}" fill="{{ c.color }}"></rect></g></sc-for></svg>
<sc-for list="{{ btLines }}" as="l" hint-placeholder-count="0"><div style="pointer-events: none"><div style="position: absolute; left: 0; right: 0; top: {{ l.top }}; border-top: 1px dashed {{ l.color }}"></div><span style="position: absolute; left: 0; top: {{ l.ttop }}; padding: 0 6px; font-size: 13px; line-height: 18px; background: #0d0d0d; color: {{ l.color }}">{{ l.text }}</span></div></sc-for>
<sc-for list="{{ btMarks }}" as="m" hint-placeholder-count="0"><span style="position: absolute; left: {{ m.left }}; top: {{ m.top }}; transform: translateX(-50%); min-width: 22px; padding: 0 5px; border: 2px solid #0d0d0d; border-radius: 12px; font-size: 13px; line-height: 18px; font-weight: 700; text-align: center; background: {{ m.bg }}; color: #0d0d0d; pointer-events: none">{{ m.text }}</span></sc-for>
</div>
<div style="display: flex; justify-content: space-between; margin-top: 6px; font-size: 13px; color: #b5b5b5"><sc-for list="{{ btTimes }}" as="t" hint-placeholder-count="5"><span>{{ t.text }}</span></sc-for></div>
</section>
<sc-if value="{{ btAny }}" hint-placeholder-val="{{ true }}"><section><h3 style="margin: 0 0 4px; font-size: 20px">Trades</h3><div style="font-size: 14px; color: #b5b5b5; margin-bottom: 10px">Tap a trade to see it on the chart.</div>
<sc-for list="{{ btTrades }}" as="t" hint-placeholder-count="3"><button onClick="{{ t.go }}" aria-pressed="{{ t.on }}" style="display: flex; flex-wrap: wrap; gap: 2px 20px; align-items: center; width: 100%; min-height: 56px; padding: 10px 8px; border: 0; border-top: 1px solid #363636; background: {{ t.bg }}; color: #fff; text-align: left"><span style="flex: 0 0 24px; color: #b5b5b5">{{ t.n }}</span><strong style="flex: 1 1 130px">{{ t.name }} {{ t.side }}</strong><span style="flex: 1 1 120px; color: #b5b5b5">{{ t.when }}</span><span style="flex: 1 1 130px">{{ t.why }}</span><strong style="flex: 0 0 110px; text-align: right; white-space: nowrap; color: {{ t.color }}">{{ t.p }}</strong></button></sc-for></section></sc-if>
<sc-if value="{{ btWhyAny }}" hint-placeholder-val="{{ true }}"><section style="max-width: 720px"><h3 style="margin: 0 0 10px; font-size: 20px">Why it passed on other setups</h3><sc-for list="{{ btWhy }}" as="w" hint-placeholder-count="4"><div style="display: flex; gap: 20px; justify-content: space-between; padding: 10px 0; border-top: 1px solid #363636"><span>{{ w.t }}</span><span style="white-space: nowrap; color: #b5b5b5">{{ w.n }}</span></div></sc-for></section></sc-if>
<p style="margin: 0; max-width: 70ch; font-size: 14px; color: #b5b5b5">{{ btFair }}</p>
</sc-if>
</main>
</sc-if>"""
r('<nav aria-label="Menu" style="display: flex; gap: 4px;','<nav aria-label="Menu" style="display: flex; flex-wrap: wrap; gap: 0 4px;')
k=s.rindex('</main>\n</sc-if>')+len('</main>\n</sc-if>'); PAST='\n<sc-if value="{{ isPast }}" hint-placeholder-val="{{ false }}">\n<main style="padding: 28px clamp(16px, 3vw, 40px) 48px; display: flex; flex-direction: column; gap: 24px">\n<div><h2 style="margin: 0; font-size: 28px">Trade history</h2><p style="margin: 6px 0 0; color: #b5b5b5">Every trade the bot has closed, newest first.</p></div>\n<div style="display: flex; flex-wrap: wrap; gap: 12px 28px"><div role="group" aria-label="Days" style="display: flex; gap: 6px"><sc-for list="{{ hSpans }}" as="k" hint-placeholder-count="2"><button onClick="{{ k.go }}" aria-pressed="{{ k.on }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; font-weight: 600; background: {{ k.bg }}; color: {{ k.fg }}">{{ k.name }}</button></sc-for></div><div role="group" aria-label="Result" style="display: flex; gap: 6px"><sc-for list="{{ hKinds }}" as="k" hint-placeholder-count="3"><button onClick="{{ k.go }}" aria-pressed="{{ k.on }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; font-weight: 600; background: {{ k.bg }}; color: {{ k.fg }}">{{ k.name }}</button></sc-for></div></div>\n<div style="display: flex; flex-wrap: wrap; gap: 16px 56px"><div>Profit or loss<div style="font-size: 34px; font-weight: 700; color: {{ hNetColor }}">{{ hNet }}</div></div><div>Trades<div style="font-size: 34px; font-weight: 700">{{ hCount }}</div></div><div>Won<div style="font-size: 34px; font-weight: 700">{{ hWon }}</div></div></div>\n<sc-if value="{{ hNone }}" hint-placeholder-val="{{ false }}"><p style="margin: 0">No trades here yet.</p></sc-if>\n<sc-for list="{{ hGroups }}" as="g" hint-placeholder-count="2"><section><div style="display: flex; justify-content: space-between; gap: 16px; padding-bottom: 8px"><h3 style="margin: 0; font-size: 17px">{{ g.name }}</h3><strong style="color: {{ g.color }}">{{ g.total }}</strong></div>\n<sc-for list="{{ g.rows }}" as="t" hint-placeholder-count="2"><div style="display: flex; gap: 16px; justify-content: space-between; padding: 11px 0; border-top: 1px solid #363636"><span><strong>{{ t.sym }}</strong> {{ t.side }} {{ t.lots }} lots, {{ t.why }}<br><span style="font-size: 14px; color: #b5b5b5">{{ t.line }}</span></span><strong style="white-space: nowrap; color: {{ t.color }}">{{ t.pl }}</strong></div></sc-for></section></sc-for>\n</main>\n</sc-if>'
PERKS='\n<sc-if value="{{ isPerks }}" hint-placeholder-val="{{ false }}">\n<main style="padding: 28px clamp(16px, 3vw, 40px) 48px; display: flex; flex-direction: column; gap: 32px">\n<div style="max-width: 70ch"><h2 style="margin: 0; font-size: 28px">Bot perks</h2><p style="margin: 6px 0 0; color: #b5b5b5">Switch these on or off at any time. Each trade risks about {{ pkRisk }} right now, so use that as a guide for your amounts.</p></div>\n<div style="display: flex; flex-wrap: wrap; gap: 20px"><sc-for list="{{ pkCards }}" as="c" hint-placeholder-count="2"><section style="flex: 1 1 440px; min-width: 0; padding: 20px; background: #1d1d1d; border-radius: 8px"><div style="display: flex; justify-content: space-between; align-items: center; gap: 16px"><h3 style="margin: 0; font-size: 20px">{{ c.name }}</h3><button onClick="{{ c.sw.flip }}" aria-pressed="{{ c.sw.on }}" aria-label="{{ c.sw.label }}" style="min-width: 64px; min-height: 44px; border: 1px solid #7a7a7a; border-radius: 6px; font-weight: 700; background: {{ c.sw.bg }}; color: {{ c.sw.fg }}">{{ c.sw.text }}</button></div><p style="margin: 10px 0 16px; color: #d0d0d0">{{ c.text }}</p>\n<sc-for list="{{ c.sets }}" as="l" hint-placeholder-count="1"><div style="padding: 10px 0; border-top: 1px solid #363636"><div style="display: flex; flex-wrap: wrap; gap: 6px 12px; align-items: center; justify-content: space-between"><span>{{ l.name }}</span><span style="display: flex; align-items: center; gap: 8px"><sc-if value="{{ l.wait }}" hint-placeholder-val="{{ false }}"><button onClick="{{ l.set }}" aria-label="{{ l.setLabel }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; background: #ffd21f; color: #0d0d0d; font-weight: 700">Set</button></sc-if><span style="display: flex; align-items: center; border: 1px solid {{ l.edge }}; border-radius: 6px; background: #0d0d0d; padding-left: 12px"><span style="color: #b5b5b5">{{ l.cur }}</span><input type="text" inputmode="decimal" autocomplete="off" aria-label="{{ l.label }}" value="{{ l.value }}" onChange="{{ l.type }}" onKeyDown="{{ l.key }}" style="width: 96px; height: 42px; border: 0; background: transparent; color: #fff; font: inherit; font-weight: 700; padding: 0 12px 0 6px"></span></span></div><sc-if value="{{ l.bad }}" hint-placeholder-val="{{ false }}"><p role="alert" style="margin: 6px 0 0; color: #ff5a50; font-size: 15px">{{ l.note }}</p></sc-if></div></sc-for><sc-if value="{{ c.head }}" hint-placeholder-val="{{ false }}"><h4 style="margin: 12px 0 8px; font-size: 16px">{{ c.head }}</h4></sc-if><sc-if value="{{ c.none }}" hint-placeholder-val="{{ false }}"><p style="margin: 0; color: #b5b5b5">{{ c.none }}</p></sc-if><sc-for list="{{ c.facts }}" as="f" hint-placeholder-count="0"><div style="display: flex; flex-wrap: wrap; gap: 0 16px; justify-content: space-between; padding: 8px 0; border-top: 1px solid #363636"><span>{{ f.name }} <span style="font-size: 14px; color: #b5b5b5">{{ f.sub }}</span></span><strong style="color: {{ f.color }}">{{ f.v }}</strong></div></sc-for><sc-if value="{{ c.act }}" hint-placeholder-val="{{ false }}"><button onClick="{{ c.go }}" style="min-height: 44px; margin-top: 12px; padding: 0 14px; border: 1px solid #7a7a7a; border-radius: 6px; background: transparent; color: #fff">{{ c.act }}</button></sc-if></section></sc-for></div>\n<section><h3 style="margin: 0; font-size: 20px">Trades and setups right now</h3><p style="margin: 6px 0 14px; color: #b5b5b5">The break-even and trailing switches above change everything here. Use these to change just one.</p>\n<sc-if value="{{ pkNone }}" hint-placeholder-val="{{ false }}"><p style="margin: 0; padding-top: 12px; border-top: 1px solid #363636">No open trades or held setups. The next trade uses the switches above.</p></sc-if>\n<sc-for list="{{ pkRows }}" as="t" hint-placeholder-count="2"><div style="display: flex; flex-wrap: wrap; gap: 12px 28px; align-items: center; justify-content: space-between; padding: 14px 0; border-top: 1px solid #363636"><div style="flex: 1 1 260px"><strong>{{ t.name }}</strong> <span style="color: #ffd21f">{{ t.state }}</span><br><span style="font-size: 15px; color: #b5b5b5">{{ t.line }}</span></div><div style="display: flex; flex-wrap: wrap; gap: 12px 20px; align-items: center"><sc-if value="{{ t.can }}" hint-placeholder-val="{{ false }}"><button onClick="{{ t.now }}" style="min-height: 44px; padding: 0 14px; border: 1px solid #ffd21f; border-radius: 6px; background: transparent; color: #ffd21f; font-weight: 600">Move stop to entry now</button></sc-if><span style="display: inline-flex; gap: 8px; align-items: center">Break-even <button onClick="{{ t.be.flip }}" aria-pressed="{{ t.be.on }}" aria-label="{{ t.be.label }}" style="min-width: 64px; min-height: 44px; border: 1px solid #7a7a7a; border-radius: 6px; font-weight: 700; background: {{ t.be.bg }}; color: {{ t.be.fg }}">{{ t.be.text }}</button></span><span style="display: inline-flex; gap: 8px; align-items: center">Trailing <button onClick="{{ t.trail.flip }}" aria-pressed="{{ t.trail.on }}" aria-label="{{ t.trail.label }}" style="min-width: 64px; min-height: 44px; border: 1px solid #7a7a7a; border-radius: 6px; font-weight: 700; background: {{ t.trail.bg }}; color: {{ t.trail.fg }}">{{ t.trail.text }}</button></span></div></div></sc-for></section>\n</main>\n</sc-if>'
s=s[:k]+PERKS+PAST+BACK+s[k:]
i=s.index('<section>\n<h2 style="margin: 0 0 8px; font-size: 20px">Closed today</h2>'); s=s[:i]+s[s.index('</section>',i)+11:]
r('<sc-if value="{{ isHome }}" hint-placeholder-val="{{ true }}">\n<main','<sc-if value="{{ isHome }}" hint-placeholder-val="{{ true }}">\n<section aria-label="Is the bot trading?" style="margin: 24px clamp(16px, 3vw, 40px) 0; padding: 16px 20px; border: 1px solid #363636; border-radius: 8px"><div style="display: flex; flex-wrap: wrap; gap: 8px 28px; align-items: center"><h2 style="margin: 0; font-size: 20px; color: {{ rdColor }}">{{ rdTitle }}</h2><sc-for list="{{ rdRows }}" as="t" hint-placeholder-count="4"><span style="display: inline-flex; gap: 8px; align-items: baseline"><strong aria-hidden="true" style="color: {{ t.dot }}">{{ t.mark }}</strong><span>{{ t.text }}</span></span></sc-for><sc-if value="{{ rdAny }}" hint-placeholder-val="{{ false }}"><button onClick="{{ rdGo }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; font-weight: 700; background: #ffd21f; color: #0d0d0d">Trade at any time</button></sc-if><sc-if value="{{ canTry }}" hint-placeholder-val="{{ false }}"><button onClick="{{ tryIt }}" title="Opens the smallest demo trade and closes it straight away" style="min-height: 44px; padding: 0 16px; border: 1px solid #7a7a7a; border-radius: 6px; font-weight: 700; background: transparent; color: #fff">{{ tryLabel }}</button></sc-if></div><sc-if value="{{ tryText }}" hint-placeholder-val="{{ false }}"><p role="status" style="margin: 10px 0 0; color: {{ tryColor }}">{{ tryText }}</p></sc-if><sc-if value="{{ rdLast }}" hint-placeholder-val="{{ false }}"><p style="margin: 10px 0 0; font-size: 15px">{{ rdLast }}</p></sc-if><sc-if value="{{ rdSize }}" hint-placeholder-val="{{ false }}"><p style="margin: 10px 0 0; font-size: 15px">{{ rdSize }}</p></sc-if><sc-if value="{{ rdSeen }}" hint-placeholder-val="{{ false }}"><p style="margin: 10px 0 0; font-size: 15px; color: #b5b5b5">{{ rdSeen }}</p></sc-if></section>\n<main')
i=s.index('</sc-for>',s.index('Bot log</h3>'))+9
s=s[:i]+"""<h4 style="margin: 14px 0 6px; font-size: 15px">{{ clashTitle }}</h4>
<sc-if value="{{ noClash }}" hint-placeholder-val="{{ true }}"><p style="margin: 0; font-size: 15px; color: #b5b5b5">None yet. They show here for every chart.</p></sc-if>
<div role="log" aria-label="Collisions" tabindex="0" style="max-height: 230px; overflow-y: auto"><sc-for list="{{ clashes }}" as="k" hint-placeholder-count="0"><div style="display: flex; gap: 12px; padding: 7px 0; border-top: 1px solid #363636; font-size: 15px"><span style="color: #b5b5b5">{{ k.time }}</span><span><strong>{{ k.name }}</strong>: {{ k.text }}</span></div></sc-for></div>
"""+s[i:]
r('{{ feed }}</span>','{{ feed }}</span><sc-if value="{{ canSwitch }}" hint-placeholder-val="{{ false }}"><button onClick="{{ goLogin }}" style="min-height: 44px; padding: 0 12px; border: 0; background: transparent; color: #ffd21f; font-size: 14px; text-decoration: underline">Change account</button></sc-if>')
r('The other side gets swept, a gap forms the other way, or a comparison turns against it','Price closes back and confirms a turn the other way (CSD), a comparison turns against it, or price reaches the target first. One quick poke at the other side does not cancel it')
import re
s,n=re.subn(r' Once a trade is up 2 times the risk, the stop moves to entry\.',' Break-even and trailing stops are set in Bot perks.',s); assert n==1
# cleaner chart: tints sit behind the candles, legend shows only what is drawn
i=s.index('<svg viewBox="0 0 600 400"'); j=s.index('</svg>',i)+7; svg=s[i:j]; s=s[:i]+s[j:]
k=s.index('<sc-for list="{{ marks }}"'); bx=s.index('<sc-for list="{{ boxes }}"'); be=s.index('</sc-for>',bx)+10; bl=s[bx:be]; s=s[:bx]+s[be:]
s=s[:k]+bl+svg+s[k:]
r('>Reset view</button>','>Reset view</button><button onClick="{{ flipFull }}" aria-pressed="{{ full }}" style="min-height: 44px; padding: 0 14px; border: 1px solid #7a7a7a; border-radius: 6px; background: #0d0d0d; color: #fff">{{ fullLabel }}</button>')
i=s.index('<span style="display: flex; align-items: center; gap: 6px"><span style="width: 18px; height: 12px; border: 2px dashed #b5b5b5">'); j=s.index('\n',i)
s=s[:i]+'<sc-if value="{{ full }}" hint-placeholder-val="{{ false }}">'+s[i:j]+'</sc-if>'+s[j:]
import sys; sys.path.insert(0,'../dev')
from redesign import redesign
s=redesign(s)
# real money page, the strip while it is on, and setups waiting for your OK
r('<button aria-pressed="true" onClick="{{ hideReal }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; background: #333; color: #fff;','<button aria-pressed="{{ mPra }}" onClick="{{ hideReal }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; background: {{ mPraBg }}; color: {{ mPraFg }};')
r('<button aria-pressed="false" onClick="{{ showReal }}" style="min-height: 44px; padding: 0 16px; border: 0; background: transparent; color: #c4c4c4;','<button aria-pressed="{{ money }}" onClick="{{ showReal }}" style="min-height: 44px; padding: 0 16px; border: 0; border-radius: 6px; background: {{ mRealBg }}; color: {{ mRealFg }};')
i=s.index('<svg width="14" height="16"'); j=s.index('</svg>',i)+6; s=s[:i]+'<sc-if value="{{ mLock }}" hint-placeholder-val="{{ true }}">'+s[i:j]+'</sc-if>'+s[j:]
i=s.index('<sc-if value="{{ real }}"'); j=s.index('</sc-if>',i)+8
B='min-height: 44px; padding: 0 20px; border-radius: 6px; font-weight: 700; '
s=s[:i]+"""<div style="position: sticky; top: 0; z-index: 5"><sc-if value="{{ mOn }}" hint-placeholder-val="{{ false }}"><div role="status" style="background: #b3130c; color: #fff; padding: 8px clamp(16px, 2vw, 24px); font-weight: 600">{{ mSay }}</div></sc-if>
<sc-for list="{{ mWait }}" as="w" hint-placeholder-count="0"><div role="alert" style="display: flex; flex-wrap: wrap; gap: 10px 24px; align-items: center; justify-content: space-between; padding: 14px clamp(16px, 2vw, 24px); background: #1d1d1d; border-bottom: 1px solid #ffd21f"><div style="flex: 1 1 260px; min-width: 0"><strong style="font-size: 18px">{{ w.name }}</strong><div style="color: #d0d0d0; font-size: 15px">{{ w.line }}</div></div><div style="display: flex; gap: 8px"><button onClick="{{ w.yes }}" aria-label="{{ w.yesLabel }}" style="B1border: 0; background: #ffd21f; color: #0d0d0d">Allow</button><button onClick="{{ w.no }}" aria-label="{{ w.noLabel }}" style="B1border: 1px solid #7a7a7a; background: transparent; color: #fff">Skip</button></div></div></sc-for></div>
<sc-if value="{{ isReal }}" hint-placeholder-val="{{ false }}">
<main style="padding: 28px clamp(16px, 3vw, 40px) 48px; display: flex; flex-direction: column; gap: 24px; max-width: 760px">
<div><h2 style="margin: 0; font-size: 28px">Trade with real money?</h2><p style="margin: 6px 0 0; color: #a3a3a3">The bot can only do this with your permission. It ends when you stop the bot, close the app or change account, and then it asks again.</p></div>
<dl style="margin: 0"><sc-for list="{{ mFacts }}" as="f" hint-placeholder-count="4"><div style="display: flex; flex-wrap: wrap; gap: 2px 24px; padding: 12px 0; border-top: 1px solid #2b2b2b"><dt style="flex: 0 0 160px; color: #a3a3a3">{{ f.k }}</dt><dd style="flex: 1 1 220px; margin: 0; font-weight: 600">{{ f.v }}</dd></div></sc-for></dl>
<sc-if value="{{ mHigh }}" hint-placeholder-val="{{ false }}"><p style="margin: 0; color: #ffd21f">{{ mHigh }}</p></sc-if>
<div role="radiogroup" aria-label="When the bot asks you"><h3 style="margin: 0 0 10px; font-size: 18px">When should it ask you?</h3><div style="display: flex; flex-wrap: wrap; gap: 12px"><sc-for list="{{ mAsks }}" as="a" hint-placeholder-count="2"><button role="radio" aria-checked="{{ a.on }}" onClick="{{ a.go }}" style="flex: 1 1 280px; min-width: 0; padding: 14px 16px; border: 2px solid {{ a.edge }}; border-radius: 8px; background: #1d1d1d; color: #fff; text-align: left; display: flex; gap: 12px; align-items: flex-start"><span aria-hidden="true" style="flex: none; width: 18px; height: 18px; margin-top: 3px; border: 2px solid #a3a3a3; border-radius: 50%; padding: 3px; background: {{ a.dot }}; background-clip: content-box"></span><span><strong style="display: block">{{ a.name }}</strong><span style="font-size: 15px; color: #c4c4c4">{{ a.text }}</span></span></button></sc-for></div></div>
<button role="checkbox" aria-checked="{{ sure }}" onClick="{{ flipSure }}" style="min-height: 44px; padding: 0; border: 0; background: transparent; color: #fff; text-align: left; display: flex; gap: 12px; align-items: center"><span aria-hidden="true" style="flex: none; width: 24px; height: 24px; border: 2px solid #a3a3a3; border-radius: 5px; background: {{ sureBg }}; color: #0d0d0d; font-weight: 700; line-height: 20px; text-align: center">{{ sureTick }}</span><span>I understand this is real money, and I can lose it.</span></button>
<div style="display: flex; flex-wrap: wrap; gap: 10px"><button onClick="{{ mGo }}" aria-disabled="{{ mOff }}" style="B1border: 0; background: {{ mGoBg }}; color: {{ mGoFg }}">Allow and start bot</button><button onClick="{{ hideReal }}" style="B1border: 1px solid #7a7a7a; background: transparent; color: #fff">Stay on practice</button></div>
</main>
</sc-if>""".replace('B1',B)+s[j:]
# logic
i=s.index('class Component'); j=s.index('</script>',i)
s=s[:i]+open('../dev/logic.js').read()+s[j:]
open('Main.dc.html','w').write(s)
c=open('canvas.json').read();open('canvas.json','w').write(c)
