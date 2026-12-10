#!/usr/bin/env python3
"""Builds the Fuel My Stove guide pages into public/<slug>/index.html.

Run from the repo root:  python3 tools/build_pages.py
Live prices are filled in on each page by public/fms.js from prices.json and energy.json,
so these pages only need rebuilding when their text changes.
"""
import html, json, os

SITE = "https://fuelmystove.co.uk"
ROOT = os.path.join(os.path.dirname(__file__), "..", "public")

LOGO = ('<svg viewBox="0 0 32 32" aria-hidden="true"><rect x="5" y="9" width="22" height="19" rx="2" fill="#3a2d23"/>'
        '<rect x="5" y="9" width="22" height="3" fill="#4d3c2f"/><rect x="13" y="2" width="6" height="8" fill="#3a2d23"/>'
        '<rect x="9" y="15" width="14" height="10" rx="1.5" fill="#0c0806"/>'
        '<path d="M16 24c-3.2 0-4.6-2.2-4.6-4 0-2.4 2.2-3.4 2.6-6 1.4 1 1.8 2.4 1.6 3.4 1-.6 1.6-1.8 1.6-3 2 1.4 3.4 3.4 3.4 5.6 0 2-1.4 4-4.6 4z" fill="#ff5a1f"/>'
        '<path d="M16 24c-1.4 0-2.2-1-2.2-2 0-1.2 1.1-1.8 1.4-3 .8.6 1.2 1.5 1 2.2.6-.3 1-.9 1-1.6 1 .8 1.6 1.6 1.6 2.6 0 1-.8 1.8-2.8 1.8z" fill="#ffc23d"/></svg>')

PAGES = []  # filled below; each: slug, title, h1, desc, lede, answer(bool), body, faq[(q,a)], script

def nav():
    return f'''<header class="nav"><div class="wrap">
  <a class="logo" href="/" aria-label="Fuel My Stove home">{LOGO}Fuel My Stove</a>
  <div class="navr"><nav aria-label="Main"><a href="/#prices">Prices</a><a href="/log-burner-vs-central-heating/">Stove vs gas</a><a href="/guides/">Guides</a><a href="/#faq">FAQ</a></nav><button type="button" class="themetog" id="themetog" aria-label="Switch to dark mode" aria-pressed="false"><svg class="moon" viewBox="0 0 24 24" aria-hidden="true"><path d="M20 14.5A8 8 0 0 1 9.5 4a8 8 0 1 0 10.5 10.5z" fill="currentColor"/></svg><svg class="sun" viewBox="0 0 24 24" aria-hidden="true"><circle cx="12" cy="12" r="4.5" fill="currentColor"/><g stroke="currentColor" stroke-width="2" stroke-linecap="round"><path d="M12 2v2.5M12 19.5V22M2 12h2.5M19.5 12H22M4.9 4.9l1.8 1.8M17.3 17.3l1.8 1.8M4.9 19.1l1.8-1.8M17.3 6.7l1.8-1.8"/></g></svg></button></div>
</div></header>'''

def aside(current):
    links = "".join(f'<li><a href="/{p["slug"]}/">{html.escape(p["short"])}</a></li>' for p in PAGES if p["slug"] not in (current, "guides"))
    return f'''<aside aria-label="More guides"><h2>More guides</h2><ul>{links}</ul>
<a class="cta" href="/#prices">See this week's prices</a></aside>'''

def footer():
    links = "".join(f'<li><a href="/{p["slug"]}/">{html.escape(p["short"])}</a></li>' for p in PAGES if p["slug"] != "guides")
    return f'''<footer class="foot band"><div class="wrap">
  <div><b>Fuel My Stove</b>An independent UK price comparison for log burner and multi-fuel stove fuel. We compare prices from retailers' own websites every week. fuelmystove.co.uk</div>
  <div><b>Guides</b><ul>{links}</ul></div>
  <div><b>About these prices</b>Prices and delivery terms come from retailers' websites on the date shown. Heat figures are typical estimates. Always check the retailer's site before ordering.</div>
</div></footer>'''

def faq_html(faq):
    if not faq: return ""
    items = "".join(f"<details><summary>{html.escape(q)}</summary><p>{a}</p></details>" for q, a in faq)
    return f'<section class="faq"><h2>Questions</h2>{items}</section>'

def ld(p):
    import re
    data = [{"@context": "https://schema.org", "@type": "Article", "headline": p["h1"], "description": p["desc"],
             "mainEntityOfPage": f'{SITE}/{p["slug"]}/', "publisher": {"@type": "Organization", "name": "Fuel My Stove"}}]
    if p.get("faq"):
        data.append({"@context": "https://schema.org", "@type": "FAQPage", "mainEntity": [
            {"@type": "Question", "name": q, "acceptedAnswer": {"@type": "Answer", "text": re.sub("<[^>]+>", "", a)}} for q, a in p["faq"]]})
    data.append({"@context": "https://schema.org", "@type": "BreadcrumbList", "itemListElement": [
        {"@type": "ListItem", "position": 1, "name": "Home", "item": SITE + "/"},
        {"@type": "ListItem", "position": 2, "name": p["short"], "item": f'{SITE}/{p["slug"]}/'}]})
    return "".join(f'<script type="application/ld+json">{json.dumps(d, ensure_ascii=False)}</script>' for d in data)

def page(p):
    url = f'{SITE}/{p["slug"]}/'
    answer = '<div class="answer" id="answer">Loading this week\'s figures…</div>' if p.get("answer") else ""
    search = p["desc"]
    return f'''<!DOCTYPE html>
<html lang="en-GB">
<head>
<meta charset="utf-8">
<script>try{{if(localStorage.getItem('fms-theme')==='dark')document.documentElement.dataset.theme='dark'}}catch(e){{}}</script>
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>{html.escape(p["title"])}</title>
<meta name="description" content="{html.escape(p["desc"])}">
<meta name="claude:search" content="{html.escape(search)} A guide page on the Fuel My Stove website, white and green with live price tables.">
<link rel="canonical" href="{url}">
<meta property="og:type" content="article"><meta property="og:title" content="{html.escape(p["title"])}"><meta property="og:description" content="{html.escape(p["desc"])}"><meta property="og:url" content="{url}"><meta property="og:site_name" content="Fuel My Stove">
<link rel="icon" href="/favicon.svg" type="image/svg+xml">
<link rel="preconnect" href="https://fonts.googleapis.com">
<link href="https://fonts.googleapis.com/css2?family=Barlow+Condensed:wght@600;700&family=Barlow:wght@400;500;600&display=swap" rel="stylesheet">
<link rel="stylesheet" href="/site.css">
{ld(p)}
</head>
<body>
{nav()}
<main class="g">
<section class="band" style="padding-bottom:12px"><div class="wrap">
  <div class="crumbs"><a href="/">Home</a> › <a href="/guides/">Guides</a> › {html.escape(p["short"])}</div>
  <h1>{html.escape(p["h1"])}</h1>
  <p class="lede">{p["lede"]}</p>
  <p class="updated" id="updated">Prices are checked every week.</p>
  {answer}
</div></section>
<section class="band" style="padding-top:20px"><div class="wrap body">
  <article>{p["body"]}{faq_html(p.get("faq"))}</article>
  {aside(p["slug"])}
</div></section>
</main>
{footer()}
<script src="/fms.js"></script>
<script>
{{
const upd=document.getElementById('updated'),ans=document.getElementById('answer');
FMS.load().then(({{checked,D,en}})=>{{
  upd.textContent='Prices last checked '+FMS.dateText(checked)+'. Gas and electricity: Ofgem price cap, '+en.period+'.';
  {p.get("script","")}
}}).catch(()=>{{if(ans)ans.textContent='This week\\'s figures could not load. Please refresh the page.'}});
}}
</script>
</body>
</html>
'''

# ---------------------------------------------------------------- pages

PAGES.append(dict(
 slug="log-burner-vs-central-heating", short="Log burner vs gas central heating",
 title="Is a log burner cheaper than gas central heating? 2027 costs | Fuel My Stove",
 h1="Is a log burner cheaper than gas central heating?",
 desc="The cost of heat from logs, heat logs and smokeless coal in a stove, compared with a gas boiler, electric heaters and a heat pump, using this week's fuel prices and the Ofgem price cap.",
 lede="It depends on the fuel and how you buy it. Here's the cost of each kilowatt-hour of heat that actually reaches your room, worked out from this week's fuel prices and the current energy price cap.",
 answer=True,
 body='''
<h2>Cost per kWh of heat in the room</h2>
<p>Every heater wastes some energy. A gas boiler loses a little up the flue, and a stove loses more. So we compare the cost of the heat you actually get, not the price of the fuel.</p>
<div id="chart"></div>
<div class="legend"><span><i style="background:#f2541b"></i>Stove fuels (cheapest this week)</span><span><i style="background:#8b8f94"></i>Home energy (price cap)</span></div>

<h2>An evening by the fire</h2>
<p>A typical 5 kW stove running for four hours puts about 20 kWh of heat into the room. Here's what that much heat costs from each source.</p>
<div id="evening"></div>

<h2>Heating a whole home for a year</h2>
<p>Ofgem's typical home uses about <span id="typ">9,500</span> kWh of gas a year for heating and hot water. If you could get the same heat from each source, a year would cost roughly this, before standing charges:</p>
<div id="year"></div>
<p><b>The big caveat:</b> a stove heats the room it's in, not the whole house, unless it has a back boiler connected to your radiators. Most people use a stove alongside central heating, turning the thermostat down while the stove heats the living room. That's where the savings come from.</p>

<h2>How we worked it out</h2>
<ul>
<li><b>Stove fuels:</b> the cheapest price per kWh this week from our <a href="/#prices">league table</a>, with delivery where the retailer includes it, divided by a typical modern stove efficiency of 75%.</li>
<li><b>Gas:</b> the Ofgem price cap unit rate, divided by about 90% for a modern condensing boiler.</li>
<li><b>Electric heaters:</b> the price cap unit rate. Plug-in heaters turn all their electricity into heat.</li>
<li><b>Heat pump:</b> the electricity rate divided by 3, because a typical air source heat pump gives about 3 kWh of heat for each kWh of electricity.</li>
</ul>
<p>Standing charges aren't included, because you pay them whether or not you use your heating. Price cap figures are Great Britain averages for Direct Debit, so your own tariff and region will differ a little.</p>

<h2>When a stove saves you money</h2>
<ul>
<li><b>You buy in bulk.</b> Crates and pallets cost far less per kWh than single bags or nets.</li>
<li><b>You buy out of season.</b> Log prices are usually lower in spring and summer.</li>
<li><b>You heat one room.</b> Keeping the living room warm with the stove while the rest of the house runs cooler saves the most.</li>
<li><b>You're off the gas grid.</b> Compared with electric heating or oil, a stove usually wins comfortably.</li>
</ul>
<h2>When it doesn't</h2>
<ul>
<li>Buying logs in small nets from a garage or supermarket can cost more per kWh than gas.</li>
<li>Burning wet wood wastes heat drying the wood. Always buy <a href="/ready-to-burn/">Ready to Burn</a> fuel.</li>
<li>An old or open fire is far less efficient than a modern stove, so the cost of heat roughly doubles.</li>
</ul>
''',
 faq=[
  ("Is it cheaper to run a log burner than central heating?", "Per unit of heat, smokeless coal in a modern stove is usually cheaper than gas, and kiln-dried logs bought in bulk come close. Logs bought in small nets usually cost more than gas. Every source here beats plug-in electric heaters. Our chart above uses this week's prices."),
  ("How much does it cost to run a log burner for an evening?", "A 5 kW stove running for four hours gives about 20 kWh of heat. Depending on the fuel and how you buy it, that's roughly £1.70 to £6. The table above shows this week's figures."),
  ("Does a log burner heat the whole house?", "Usually not. A stove heats the room it's in and some of the rooms nearby. To heat radiators you need a stove with a back boiler, plumbed into your heating system."),
  ("Is wood or smokeless coal cheaper?", "Per kWh of heat, smokeless coal is usually cheaper, because each kilo holds about twice the heat of a kilo of wood. But you can only burn it on a multi-fuel stove or an open fire, not a wood-only stove."),
 ],
 script='''
  const rows=FMS.heatRows(D,en);
  document.getElementById('chart').innerHTML=FMS.heatBars(rows);
  const gas=en.gas/en.eff.boiler, el=en.elec, sm=rows.find(r=>r.k.includes('smokeless')), lg=rows.find(r=>r.k.includes('kiln-dried'));
  ans.innerHTML='<b>Short answer:</b> smokeless coal in a modern stove costs about <b>'+FMS.p1(sm.v)+'</b> per kWh of heat this week, against <b>'+FMS.p1(gas)+'</b> from a gas boiler and <b>'+FMS.p1(el)+'</b> from electric heaters. The cheapest kiln-dried logs cost about <b>'+FMS.p1(lg.v)+'</b>, so '+(lg.v<gas?'they beat gas too.':'they cost more than gas, but much less than electric heating.');
  const tbl=(kwh)=>'<div class="scroll"><table><thead><tr><th>Heat source</th><th class="n">Cost per kWh of heat</th><th class="n">Cost</th></tr></thead><tbody>'+rows.map(r=>'<tr><td>'+FMS.esc(r.k)+'</td><td class="n">'+FMS.p1(r.v)+'</td><td class="n"><b>'+FMS.gbp(r.v*kwh/100)+'</b></td></tr>').join('')+'</tbody></table></div>';
  document.getElementById('evening').innerHTML=tbl(20);
  const heat=en.typicalGasKwh*en.eff.boiler;
  document.getElementById('typ').textContent=en.typicalGasKwh.toLocaleString('en-GB');
  document.getElementById('year').innerHTML=tbl(heat).replace('<th class="n">Cost</th>','<th class="n">Cost for '+Math.round(heat).toLocaleString('en-GB')+' kWh of heat</th>');
'''))

PAGES.append(dict(
 slug="cheapest-smokeless-coal", short="Cheapest smokeless coal",
 title="Cheapest smokeless coal UK: prices compared this week | Fuel My Stove",
 h1="Cheapest smokeless coal in the UK",
 desc="Smokeless coal prices from UK suppliers compared by cost per kWh of heat, from single 10kg bags to full pallets. Updated every week.",
 lede="We compare smokeless coal from the UK's main online suppliers by what really matters: how much heat you get for your money. Pallets, bulk packs and single bags, updated every week.",
 answer=True,
 body='''
<h2>This week's smokeless coal prices</h2>
<p>Sorted by cost per kWh, cheapest first. A kWh is the same unit of energy as on your gas bill.</p>
<div id="table"></div>

<h2>Pallets, bulk packs or single bags?</h2>
<p>The cheapest smokeless coal per kWh almost always comes by the pallet, usually 40 or 50 bags. Bulk packs of 12 to 25 bags come next. Single bags from DIY stores cost the most per kWh, but you can pick them up today and they're easy to store.</p>
<p><b>Watch for minimum orders.</b> Some suppliers only deliver to your home on larger orders, such as £100 or more, and offer click and collect for smaller ones. We mark these in the table.</p>

<h2>What is smokeless coal?</h2>
<p>"Smokeless coal" usually means either natural anthracite, which burns with very little smoke, or a manufactured fuel pressed into ovals or briquettes from anthracite and other materials. Both burn hotter and longer than house coal and leave less soot in your chimney.</p>
<p>In England it has been illegal to sell traditional house coal for homes since May 2023. Manufactured smokeless fuels sold in England must be certified with a low sulphur content and carry the <a href="/ready-to-burn/">Ready to Burn</a> logo.</p>

<h2>Can I burn smokeless coal in my stove?</h2>
<p>Only in a <b>multi-fuel stove</b> or an open fire. Coal needs air from below, through a grate, to burn properly. A wood-only stove has a flat bed and isn't designed for coal, so check your stove's manual first.</p>
<p>If you live in a <a href="/smoke-control-areas/">smoke control area</a>, choose a fuel marked as authorised for smoke control areas.</p>
''',
 faq=[
  ("Where is the cheapest smokeless coal?", "This week's cheapest smokeless coal per kWh is shown at the top of the table above. Full pallets usually win, but check delivery charges for your postcode."),
  ("How much does a bag of smokeless coal cost?", "A 10kg bag usually costs about £7 to £12, and a 25kg bag about £18 to £22, depending on the brand and where you buy it. Our table shows this week's prices."),
  ("Is smokeless coal better than logs?", "Per kWh of heat it's usually cheaper, and it burns longer. But it only suits multi-fuel stoves and open fires, and it releases more carbon than wood."),
  ("Can I burn smokeless coal in a smoke control area?", "Yes, if the fuel is authorised for smoke control areas. Most leading smokeless brands are, and the bag or listing should say so."),
 ],
 script='''
  document.getElementById('table').innerHTML=FMS.priceTable(D,r=>r.t==='smokeless');
  const sm=D.filter(r=>r.t==='smokeless'&&r.pk!=null).sort((a,b)=>a.pk-b.pk), single=sm.filter(r=>!r.bulk&&!r.min)[0];
  ans.innerHTML='<b>Cheapest this week:</b> '+FMS.esc(sm[0].s)+', '+FMS.esc(sm[0].p)+', at <b>'+FMS.p1(sm[0].pk)+' per kWh</b> ('+FMS.gbp(sm[0].pr)+').'+(single?' Cheapest single bag with no minimum order: '+FMS.esc(single.s)+', '+FMS.esc(single.p)+', at '+FMS.gbp(single.pr)+'.':'');
'''))

PAGES.append(dict(
 slug="cheapest-kiln-dried-logs", short="Cheapest kiln-dried logs",
 title="Cheapest kiln-dried logs UK: crates and bulk bags compared | Fuel My Stove",
 h1="Cheapest kiln-dried logs in the UK",
 desc="Kiln-dried log prices from UK suppliers compared fairly by cost per kWh of heat, across crates, bulk bags and boxes. Delivered prices, updated every week.",
 lede="Logs are sold in crates, bulk bags and boxes of every size, which makes prices hard to compare. We turn them all into one figure, the cost per kWh of heat, so you can see the real cheapest.",
 answer=True,
 body='''
<h2>This week's kiln-dried log prices</h2>
<p>Sorted by cost per kWh, cheapest first. Prices include delivery where the retailer includes it.</p>
<div id="table"></div>

<h2>Loose volume versus stacked volume</h2>
<p>Log sellers measure volume in two ways. <b>Loose volume</b> is logs tipped into a bag or crate, with plenty of air between them. <b>Stacked volume</b> is the same logs packed neatly, so it's always the smaller figure. A crate of 2 m³ loose holds roughly 1.2 m³ stacked.</p>
<p>We compare everything on loose volume, the usual industry measure. Where a seller only gives a boxed or stacked figure, we flag it as not like-for-like.</p>

<h2>Crate or bulk bag?</h2>
<p>Crates usually work out cheaper per kWh, and the wood stays drier on its pallet. But a big crate is heavy, needs a flat, hard spot for the lorry to unload, and takes up more room. Bulk bags can be tipped or carried in by the driver more easily.</p>

<h2>Why kiln-dried?</h2>
<p>Kiln-dried logs have been dried to under 20% moisture, so they light easily and put out more heat with less smoke. In England, wood sold in amounts under 2 m³ must be certified <a href="/ready-to-burn/">Ready to Burn</a>, which guarantees this.</p>

<h2>When to buy</h2>
<p>Log prices usually rise through autumn and winter as demand peaks. Buying a crate in spring or summer, and storing it somewhere dry and airy, is the simplest way to cut your heating costs.</p>
''',
 faq=[
  ("How much do kiln-dried logs cost?", "A large crate or bulk bag typically costs about £190 to £520, depending on its size. Per loose cubic metre, that's about £145 to £270 this season. See the table above for this week's prices."),
  ("How long does a crate of logs last?", "It depends on your stove and how often you use it. As a rough guide, a 2 m³ loose crate lasts a few months of evening fires in a typical living room stove."),
  ("Are kiln-dried logs worth it?", "Yes, if you don't have space to season wood for a year or two. Dry wood gives far more heat than wet wood, burns cleaner and protects your chimney from tar."),
  ("Which hardwood burns best?", "Ash, oak, beech and birch are all good. Oak burns longest but needs a hot fire, ash and birch light easily. Most mixed hardwood crates combine them."),
 ],
 script='''
  document.getElementById('table').innerHTML=FMS.priceTable(D,r=>r.t==='logs');
  const c=FMS.cheapest(D,'logs');
  ans.innerHTML='<b>Cheapest this week:</b> '+FMS.esc(c.s)+', '+FMS.esc(c.p)+', at <b>'+FMS.p1(c.pk)+' per kWh</b> ('+FMS.gbp(c.pr)+', '+FMS.gbp(c.per)+' per loose m³).';
'''))

PAGES.append(dict(
 slug="heat-logs-vs-kiln-dried-logs", short="Heat logs vs kiln-dried logs",
 title="Heat logs vs kiln-dried logs: which is cheaper and better? | Fuel My Stove",
 h1="Heat logs vs kiln-dried logs: which is better value?",
 desc="Compressed heat logs and briquettes compared with kiln-dried logs on cost per kWh, burn time, storage and ease of lighting, with this week's prices.",
 lede="Heat logs are wood shavings and sawdust pressed into dense blocks. They pack more heat into less space than ordinary logs, but are they cheaper? Here's the comparison with this week's prices.",
 answer=True,
 body='''
<h2>The quick comparison</h2>
<div class="scroll"><table>
<thead><tr><th></th><th>Heat logs and briquettes</th><th>Kiln-dried logs</th></tr></thead>
<tbody>
<tr><td><b>Heat per kg</b></td><td>About 4.8 kWh, at around 10% moisture</td><td>About 4.2 kWh, at under 20% moisture</td></tr>
<tr><td><b>Storage space</b></td><td>Very compact, stacks neatly</td><td>Bulky, needs a log store</td></tr>
<tr><td><b>Lighting</b></td><td>Slower to catch, best on an established fire</td><td>Lights easily with kindling</td></tr>
<tr><td><b>Burn</b></td><td>Long and steady, good overnight</td><td>Livelier flame, needs topping up more often</td></tr>
<tr><td><b>Look</b></td><td>Less flame</td><td>The classic log fire</td></tr>
</tbody></table></div>

<h2>This week's cheapest heat logs</h2>
<div id="heat"></div>
<h2>This week's cheapest kiln-dried logs</h2>
<div id="logs"></div>

<h2>Which should you choose?</h2>
<p><b>Choose heat logs</b> if you're short of storage space, want a long overnight burn, or want the lowest moisture and the most consistent burn.</p>
<p><b>Choose kiln-dried logs</b> if you want a lively, traditional-looking fire, have room for a crate, and buy in bulk.</p>
<p>Many people use both: logs to get the fire going and for the look, then a heat log or two to keep it burning steadily.</p>
''',
 faq=[
  ("Are heat logs cheaper than real logs?", "Per kWh, the cheapest heat logs and the cheapest bulk kiln-dried logs often cost about the same. Heat logs bought in small packs usually cost more. Compare this week's prices above."),
  ("Can I burn heat logs in a wood burner?", "Yes. Wood heat logs and briquettes are made from wood, so they suit wood-burning and multi-fuel stoves. Check that they're Ready to Burn certified."),
  ("Do heat logs damage your stove?", "No, if you follow the stove maker's guidance. They burn hot, so don't overload the firebox: add one or two at a time."),
 ],
 script='''
  document.getElementById('heat').innerHTML=FMS.priceTable(D,r=>r.t==='heat',4);
  document.getElementById('logs').innerHTML=FMS.priceTable(D,r=>r.t==='logs',4);
  const h=FMS.cheapest(D,'heat'),l=FMS.cheapest(D,'logs');
  const diff=Math.abs(h.pk-l.pk);
  ans.innerHTML='<b>This week:</b> the cheapest heat logs cost <b>'+FMS.p1(h.pk)+'</b> per kWh and the cheapest kiln-dried logs <b>'+FMS.p1(l.pk)+'</b>. '+(diff<1?'That\\'s almost exactly the same, so choose on storage and how you like your fire.':(h.pk<l.pk?'Heat logs are cheaper':'Kiln-dried logs are cheaper')+' by '+FMS.p1(diff)+' per kWh.');
'''))

PAGES.append(dict(
 slug="ready-to-burn", short="Ready to Burn explained",
 title="Ready to Burn: what the logo means and the rules in England | Fuel My Stove",
 h1="Ready to Burn: what the logo means",
 desc="What the Ready to Burn logo means for firewood and smokeless fuel, the rules on selling wood and coal in England, and how to check your fuel is dry enough.",
 lede="Since May 2021, firewood and manufactured solid fuel sold for homes in England has had to meet clean-burning standards. Here's what the rules say and what to look for when you buy.",
 body='''
<h2>The rules in England</h2>
<p>The Air Quality (Domestic Solid Fuels Standards) (England) Regulations 2020 set out what can be sold for burning at home. They came into force on 1 May 2021.</p>
<ul>
<li><b>Wood in amounts under 2 m³</b> must be certified Ready to Burn. That means a moisture content of 20% or less, with the logo and a certificate number on the bag or listing.</li>
<li><b>Wood in amounts of 2 m³ or more</b> doesn't need the logo, but must come with a notice explaining how to dry it before burning if it isn't already dry.</li>
<li><b>Manufactured solid fuels</b>, such as smokeless ovals and briquettes, must be certified with a sulphur content under 2% and low smoke emissions.</li>
<li><b>Traditional house coal</b> can no longer be sold for homes. The last loose sales by coal merchants ended in May 2023. Anthracite and other naturally smokeless coal can still be sold.</li>
</ul>
<p>These rules cover England. Wales, Scotland and Northern Ireland have their own rules, so check locally if you live there.</p>

<h2>How to read the label</h2>
<p>Look for the Ready to Burn logo and a certificate number. Firewood certificates usually start with WS, for example WS207/00001, and you can check them on the Ready to Burn scheme's website.</p>

<h2>Why dry fuel matters</h2>
<ul>
<li><b>More heat:</b> wet wood wastes energy boiling off water before it gives you any heat.</li>
<li><b>Less smoke:</b> damp wood smoulders and releases far more fine particle pollution.</li>
<li><b>A safer chimney:</b> wet wood leaves tar and creosote in the flue, which can cause chimney fires.</li>
</ul>

<h2>Check wood you already have</h2>
<p>A cheap moisture meter is the easiest test. Split a log and push the pins into the fresh face: under 20% is ready to burn. Dry logs also feel lighter, sound hollow when knocked together and often have cracks in the ends.</p>
''',
 faq=[
  ("Is it illegal to burn wet wood?", "Selling wet wood in small amounts is illegal in England, but burning wood you already have isn't. In a smoke control area, though, you can be fined if your chimney gives off smoke, and wet wood makes that much more likely."),
  ("Do I need Ready to Burn logs for a crate?", "A crate under 2 m³ must be certified. Loads of 2 m³ or more don't need the logo, but must come with drying advice. Kiln-dried crates are usually certified anyway."),
  ("Can I still buy house coal?", "Not for burning at home in England. You can still buy smokeless fuels, including anthracite and manufactured smokeless ovals."),
 ]))

PAGES.append(dict(
 slug="smoke-control-areas", short="Smoke control areas",
 title="Smoke control areas: what you can burn and the fines | Fuel My Stove",
 h1="Smoke control areas: what you can burn",
 desc="What a smoke control area is, how to find out if you live in one, which fuels and stoves you can use, and the fines for smoke from your chimney in England.",
 lede="Many towns and cities in the UK are smoke control areas. If you live in one, there are rules about what you can burn and which stove you can burn it in.",
 body='''
<h2>What is a smoke control area?</h2>
<p>It's an area where your council has made a smoke control order under the Clean Air Act 1993. Inside it, you mustn't let smoke come from your chimney unless you're burning an authorised fuel or using an exempt appliance.</p>
<p>Smoke control areas cover much of London, Birmingham, Manchester and many other towns and cities.</p>

<h2>How to find out if you live in one</h2>
<p>Contact your local council or search its website for "smoke control area". The environmental health team will have a map or list of streets.</p>

<h2>What you can burn</h2>
<ul>
<li><b>Authorised fuels</b>, such as most smokeless coal brands. The bag or listing should say it's authorised for smoke control areas.</li>
<li><b>Wood only on an exempt stove.</b> Many modern stoves are Defra-exempt: they're designed to burn wood without making smoke. Check your stove's manual or the maker's website.</li>
</ul>
<p>Whatever you burn, use dry fuel. Wet wood makes far more smoke, even in an exempt stove. Look for the <a href="/ready-to-burn/">Ready to Burn</a> logo.</p>

<h2>The fines in England</h2>
<ul>
<li>Since May 2022, councils can issue a civil penalty of <b>£175 to £300</b> if your chimney gives off smoke in a smoke control area.</li>
<li>Buying fuel that isn't authorised, to burn in an appliance that isn't exempt, can lead to a fine of up to <b>£1,000</b>.</li>
</ul>
<p>Rules and penalties differ in Wales, Scotland and Northern Ireland.</p>

<h2>Tips for a smoke-free fire</h2>
<ul>
<li>Light the fire with plenty of kindling and get it hot quickly.</li>
<li>Don't damp the fire right down overnight: smouldering makes the most smoke.</li>
<li>Have your chimney swept at least once a year.</li>
<li>Never burn treated wood, pallets, packaging or household rubbish.</li>
</ul>
''',
 faq=[
  ("Can I use a log burner in a smoke control area?", "Yes, if the stove is Defra-exempt for burning wood, or if you burn only authorised smokeless fuel in it."),
  ("What is the fine for smoke from a chimney?", "In England, councils can issue a civil penalty of £175 to £300 for smoke from a chimney in a smoke control area."),
  ("How do I know if my stove is exempt?", "Check the manual, the maker's website or the stove's data plate. Exempt stoves are often labelled as Defra-approved or smoke control area approved."),
 ]))

# Guides hub
def hub_body():
    cards = "".join(f'<li><a href="/{p["slug"]}/"><b>{html.escape(p["h1"])}</b></a><br><span class="muted">{html.escape(p["desc"])}</span></li>' for p in PAGES)
    return f'<h2>All guides</h2><ul class="hub">{cards}</ul><style>.hub{{list-style:none;padding:0;margin:0}}.hub li{{padding:14px 0;border-bottom:1px solid var(--line)}}.hub a{{text-decoration:none;font-size:19px}}</style>'

GUIDES = dict(slug="guides", short="All guides", title="Stove fuel guides | Fuel My Stove", h1="Stove fuel guides",
 desc="Guides to buying stove fuel in the UK: comparing costs with gas central heating, the cheapest smokeless coal and logs, Ready to Burn and smoke control areas.",
 lede="Plain-English guides to buying fuel for a log burner or multi-fuel stove, using our weekly price data.", body="")

def build():
    os.makedirs(ROOT, exist_ok=True)
    for p in PAGES:
        d = os.path.join(ROOT, p["slug"]); os.makedirs(d, exist_ok=True)
        open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(p))
    g = dict(GUIDES, body=hub_body())
    PAGES.append(g)
    d = os.path.join(ROOT, "guides"); os.makedirs(d, exist_ok=True)
    open(os.path.join(d, "index.html"), "w", encoding="utf-8").write(page(g))
    urls = ["/"] + [f'/{p["slug"]}/' for p in PAGES]
    sm = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n' + "".join(f"  <url><loc>{SITE}{u}</loc></url>\n" for u in urls) + "</urlset>\n"
    open(os.path.join(ROOT, "sitemap.xml"), "w", encoding="utf-8").write(sm)
    open(os.path.join(ROOT, "robots.txt"), "w", encoding="utf-8").write(f"User-agent: *\nAllow: /\n\nSitemap: {SITE}/sitemap.xml\n")
    print("built", len(PAGES), "pages")

if __name__ == "__main__":
    build()
