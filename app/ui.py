INDEX_HTML = """<!DOCTYPE html><html lang="en"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>GastroLens AI — Restaurant Business Assistant</title>
<style>
body{font-family:system-ui,Arial,sans-serif;margin:0;background:#f6f4ef;color:#1c1c1c}
header{background:#173f35;color:#fff;padding:20px 28px}header h1{margin:0;font-size:26px}
header p{margin:4px 0 0;opacity:.85}.wrap{max-width:1100px;margin:0 auto;padding:20px}
.cards{display:grid;grid-template-columns:repeat(auto-fit,minmax(170px,1fr));gap:12px}
.card{background:#fff;border-radius:12px;padding:16px;box-shadow:0 1px 4px #0002}
.card b{font-size:24px;display:block}.card span{color:#666;font-size:13px}
h2{margin:26px 0 10px}table{width:100%;border-collapse:collapse;background:#fff;border-radius:12px;overflow:hidden}
td,th{padding:9px 12px;text-align:left;border-bottom:1px solid #eee;font-size:14px}
.bar{height:14px;background:#2e7d5b;border-radius:4px;min-width:2px}
.rec{background:#fff;border-left:5px solid #e8a13a;border-radius:8px;padding:12px 16px;margin:8px 0}
button{background:#173f35;color:#fff;border:0;padding:10px 18px;border-radius:8px;cursor:pointer}
input[type=text]{width:70%;padding:10px;border-radius:8px;border:1px solid #ccc}
.badge{background:#ffe9c4;padding:2px 8px;border-radius:20px;font-size:12px}
</style></head><body>
<header><h1>🍽️ GastroLens AI</h1><p id="tag">AI business assistant for restaurants &amp; small businesses — demo data is synthetic</p>
<button onclick="toggleLang()" style="float:right;margin-top:-38px">DE / EN</button></header>
<div class="wrap">
<p><span class="badge" id="src"></span></p>
<div class="cards" id="kpis"></div>
<h2 id="hDish">Best-selling dishes</h2><table id="dishes"><tr><th>Dish</th><th>Units</th><th>Revenue €</th><th>Margin %</th></tr></table>
<h2 id="hHour">Revenue by hour</h2><table id="hours"></table>
<h2 id="hRec">Smart recommendations</h2><div id="recs"></div>
<h2 id="hAsk">Ask your data</h2>
<input type="text" id="q" placeholder="Which dish is best? / Welches Gericht läuft am besten?">
<button onclick="ask()" id="askBtn">Ask</button><p id="answer"></p>
<h2 id="hUp">Upload your own data (CSV)</h2>
<form id="up"><label>Sales CSV <input type="file" name="sales" required></label>
<label>Reviews CSV <input type="file" name="reviews"></label>
<button type="submit">Analyse</button></form>
<p style="color:#777;font-size:13px">Sales columns: timestamp,dish,category,quantity,price_eur,food_cost_eur,channel · Reviews: date,rating,text</p>
</div><script>
let lang='en',R=null;
const T={en:{tag:'AI business assistant for restaurants & small businesses — demo data is synthetic',hDish:'Best-selling dishes',hHour:'Revenue by hour',hRec:'Smart recommendations',hAsk:'Ask your data',hUp:'Upload your own data (CSV)',askBtn:'Ask'},
de:{tag:'KI-Assistent für Restaurants & kleine Betriebe — Demodaten sind synthetisch',hDish:'Meistverkaufte Gerichte',hHour:'Umsatz nach Stunde',hRec:'Smarte Empfehlungen',hAsk:'Fragen Sie Ihre Daten',hUp:'Eigene Daten hochladen (CSV)',askBtn:'Fragen'}};
function toggleLang(){lang=lang==='en'?'de':'en';for(const k in T[lang]){const e=document.getElementById(k);if(e)e.textContent=T[lang][k]}render()}
function render(){if(!R)return;const s=R.summary;
document.getElementById('src').textContent=R.data_source;
document.getElementById('kpis').innerHTML=
[['€'+s.revenue_eur.toLocaleString(),'Revenue / Umsatz'],[s.orders,'Orders / Bestellungen'],
['€'+s.avg_order_eur,'Avg order / Ø Bestellung'],[s.food_cost_pct+'%','Food cost / Wareneinsatz'],
['€'+s.gross_margin_eur.toLocaleString(),'Gross margin / Rohertrag'],
[R.reviews.avg_rating+' / 5','Review rating / Bewertung']].map(x=>`<div class="card"><b>${x[0]}</b><span>${x[1]}</span></div>`).join('');
document.getElementById('dishes').innerHTML='<tr><th>Dish</th><th>Units</th><th>Revenue €</th><th>Margin %</th></tr>'+
R.best_dishes.map(d=>`<tr><td>${d.dish}</td><td>${d.units}</td><td>${d.revenue_eur.toLocaleString()}</td><td>${d.margin_pct}%</td></tr>`).join('');
const hrs=R.time.revenue_by_hour.filter(h=>h.revenue_eur>0),mx=Math.max(...hrs.map(h=>h.revenue_eur));
document.getElementById('hours').innerHTML=hrs.map(h=>`<tr><td>${h.hour}:00</td><td style="width:60%"><div class="bar" style="width:${100*h.revenue_eur/mx}%"></div></td><td>€${h.revenue_eur.toLocaleString()}</td></tr>`).join('');
document.getElementById('recs').innerHTML=R.recommendations.map(r=>`<div class="rec"><b>${lang==='de'?r.title_de:r.title_en}</b><br>${lang==='de'?r.detail_de:r.detail_en}</div>`).join('');}
async function load(){R=await(await fetch('/api/report')).json();render()}
async function ask(){const q=document.getElementById('q').value;
const r=await(await fetch('/api/ask',{method:'POST',headers:{'Content-Type':'application/json'},body:JSON.stringify({question:q})})).json();
document.getElementById('answer').innerHTML='<b>'+r.answer+'</b><br><small>Cited: '+r.citations.join(', ')+' · '+r.mode+'</small>'}
document.getElementById('up').onsubmit=async e=>{e.preventDefault();
R=await(await fetch('/api/upload',{method:'POST',body:new FormData(e.target)})).json();render()};
load();
</script></body></html>"""
