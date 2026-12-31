"""GastroLens AI analytics core. Pure stdlib statistics, no API keys needed."""
from __future__ import annotations
import csv, io, re
from collections import Counter, defaultdict
from datetime import datetime

POS = {"great","excellent","amazing","delicious","friendly","fresh","best","love","perfect","fast",
       "super","toll","lecker","freundlich","frisch","perfekt","wunderbar","empfehlenswert","gut","schön","gemütlich"}
NEG = {"slow","cold","bad","rude","dirty","expensive","wait","waiting","worst","poor","overpriced",
       "langsam","kalt","schlecht","unfreundlich","schmutzig","teuer","warten","schlimm","enttäuscht"}
THEMES = {
    "service": ["service","staff","waiter","freundlich","unfreundlich","personal","bedienung","rude","friendly"],
    "food_quality": ["food","delicious","lecker","taste","geschmack","fresh","frisch","cold","kalt","essen"],
    "waiting_time": ["wait","waiting","slow","langsam","warten","wartezeit","fast","schnell"],
    "price": ["price","expensive","teuer","overpriced","preis","cheap","günstig","value"],
    "ambience": ["ambience","atmosphere","gemütlich","atmosphäre","dirty","schmutzig","clean","sauber","music"],
}

def parse_sales_csv(text: str) -> list[dict]:
    rows = []
    reader = csv.DictReader(io.StringIO(text))
    for r in reader:
        try:
            rows.append({
                "timestamp": r["timestamp"].strip(),
                "dish": r["dish"].strip(),
                "category": (r.get("category") or "Other").strip(),
                "quantity": int(float(r.get("quantity") or 1)),
                "price_eur": float(r["price_eur"]),
                "food_cost_eur": float(r.get("food_cost_eur") or 0),
                "channel": (r.get("channel") or "dine-in").strip(),
            })
        except (KeyError, ValueError, AttributeError):
            continue
    return rows

def parse_reviews_csv(text: str) -> list[dict]:
    rows = []
    for r in csv.DictReader(io.StringIO(text)):
        if r.get("text"):
            rows.append({"date": (r.get("date") or "").strip(),
                         "rating": float(r.get("rating") or 0),
                         "text": r["text"].strip()})
    return rows

def dish_stats(rows):
    agg = defaultdict(lambda: {"units":0,"revenue":0.0,"cost":0.0,"category":""})
    for r in rows:
        a = agg[r["dish"]]; a["units"] += r["quantity"]
        a["revenue"] += r["quantity"]*r["price_eur"]
        a["cost"] += r["quantity"]*r["food_cost_eur"]
        a["category"] = r["category"]
    out = []
    for dish, a in agg.items():
        margin = a["revenue"] - a["cost"]
        out.append({"dish":dish,"category":a["category"],"units":a["units"],
                    "revenue_eur":round(a["revenue"],2),"food_cost_eur":round(a["cost"],2),
                    "margin_eur":round(margin,2),
                    "margin_pct":round(100*margin/a["revenue"],1) if a["revenue"] else 0,
                    "avg_price_eur":round(a["revenue"]/a["units"],2) if a["units"] else 0})
    return sorted(out, key=lambda d:-d["revenue_eur"])

def time_stats(rows):
    by_day, by_hour, by_weekday = Counter(), Counter(), Counter()
    days = ["Mon","Tue","Wed","Thu","Fri","Sat","Sun"]
    for r in rows:
        try: dt = datetime.fromisoformat(r["timestamp"])
        except ValueError: continue
        rev = r["quantity"]*r["price_eur"]
        by_day[dt.date().isoformat()] += rev
        by_hour[dt.hour] += rev
        by_weekday[days[dt.weekday()]] += rev
    return {"revenue_by_day":[{"day":k,"revenue_eur":round(v,2)} for k,v in sorted(by_day.items())],
            "revenue_by_hour":[{"hour":h,"revenue_eur":round(by_hour.get(h,0),2)} for h in range(24)],
            "revenue_by_weekday":[{"weekday":d,"revenue_eur":round(by_weekday.get(d,0),2)} for d in days]}

def review_insights(reviews):
    if not reviews:
        return {"count":0,"avg_rating":0,"sentiment":{"positive":0,"negative":0,"neutral":0},"themes":{}}
    sent = Counter(); themes = defaultdict(lambda: {"mentions":0,"positive":0,"negative":0})
    for rv in reviews:
        words = set(re.findall(r"[a-zäöüß]+", rv["text"].lower()))
        score = len(words & POS) - len(words & NEG)
        label = "positive" if score > 0 else "negative" if score < 0 else "neutral"
        sent[label] += 1
        low = rv["text"].lower()
        for theme, keys in THEMES.items():
            if any(k in low for k in keys):
                themes[theme]["mentions"] += 1
                if label in ("positive","negative"): themes[theme][label] += 1
    return {"count":len(reviews),
            "avg_rating":round(sum(r["rating"] for r in reviews)/len(reviews),2),
            "sentiment":dict(sent),
            "themes":{k:dict(v) for k,v in sorted(themes.items(), key=lambda x:-x[1]["mentions"])}}

def recommendations(dishes, times, reviews):
    recs = []
    if dishes:
        best, worst = dishes[0], dishes[-1]
        recs.append({"type":"promote","title_en":f"Promote '{best['dish']}'",
            "title_de":f"'{best['dish']}' stärker bewerben",
            "detail_en":f"Top seller: {best['units']} units, €{best['revenue_eur']:,.2f} revenue, {best['margin_pct']}% margin. Feature it on the menu board, Instagram and as a combo.",
            "detail_de":f"Bestseller: {best['units']} Stück, {best['revenue_eur']:,.2f} € Umsatz, {best['margin_pct']}% Marge. Auf Speisekarte, Instagram und als Menü hervorheben."})
        low_margin = [d for d in dishes if d["margin_pct"] < 55 and d["units"] >= 20]
        for d in low_margin[:2]:
            new_price = round(d["avg_price_eur"]*1.08, 2)
            gain = round((new_price-d["avg_price_eur"])*d["units"], 2)
            recs.append({"type":"price","title_en":f"Raise price of '{d['dish']}'",
                "title_de":f"Preis für '{d['dish']}' erhöhen",
                "detail_en":f"Margin only {d['margin_pct']}% on {d['units']} units. +8% to €{new_price} could add ~€{gain:,.2f} per period at same volume.",
                "detail_de":f"Nur {d['margin_pct']}% Marge bei {d['units']} Stück. +8% auf {new_price} € könnte ca. {gain:,.2f} € mehr pro Zeitraum bringen."})
        slow = [d for d in dishes if d["units"] <= max(5, dishes[0]["units"]*0.05)]
        if slow:
            names = ", ".join(d["dish"] for d in slow[:3])
            recs.append({"type":"menu","title_en":"Review slow sellers",
                "title_de":"Langsame Gerichte prüfen",
                "detail_en":f"{names} sell very little. Consider removing, reworking, or bundling them to cut waste and prep time.",
                "detail_de":f"{names} verkaufen sich kaum. Entfernen, überarbeiten oder als Bundle anbieten, um Abfall und Vorbereitungszeit zu sparen."})
    hours = [h for h in times["revenue_by_hour"] if h["revenue_eur"] > 0]
    if hours:
        peak = max(hours, key=lambda h:h["revenue_eur"])
        quiet = min(hours, key=lambda h:h["revenue_eur"])
        recs.append({"type":"staffing","title_en":f"Staff for the {peak['hour']}:00 peak",
            "title_de":f"Personal für Spitze um {peak['hour']} Uhr planen",
            "detail_en":f"Peak hour {peak['hour']}:00 brings €{peak['revenue_eur']:,.2f}; quietest open hour {quiet['hour']}:00 only €{quiet['revenue_eur']:,.2f}. Shift one staff member from quiet to peak, or run a happy-hour offer at {quiet['hour']}:00.",
            "detail_de":f"Spitzenstunde {peak['hour']} Uhr bringt {peak['revenue_eur']:,.2f} €; ruhigste Stunde {quiet['hour']} Uhr nur {quiet['revenue_eur']:,.2f} €. Personal verschieben oder Happy-Hour-Angebot um {quiet['hour']} Uhr testen."})
    th = reviews.get("themes", {})
    for theme, v in th.items():
        if v["negative"] >= 3 and v["negative"] > v["positive"]:
            recs.append({"type":"quality","title_en":f"Fix '{theme.replace('_',' ')}' complaints",
                "title_de":f"Beschwerden zu '{theme.replace('_',' ')}' beheben",
                "detail_en":f"{v['negative']} negative vs {v['positive']} positive mentions in {v['mentions']} reviews. This is your biggest reputation lever.",
                "detail_de":f"{v['negative']} negative vs. {v['positive']} positive Erwähnungen in {v['mentions']} Bewertungen. Größter Hebel für Ihren Ruf."})
    return recs

def analyse(sales, reviews):
    dishes = dish_stats(sales); times = time_stats(sales); rev = review_insights(reviews)
    total_rev = round(sum(d["revenue_eur"] for d in dishes), 2)
    total_cost = round(sum(d["food_cost_eur"] for d in dishes), 2)
    return {"summary":{"orders":len(sales),"units_sold":sum(d["units"] for d in dishes),
                       "revenue_eur":total_rev,"food_cost_eur":total_cost,
                       "gross_margin_eur":round(total_rev-total_cost,2),
                       "food_cost_pct":round(100*total_cost/total_rev,1) if total_rev else 0,
                       "avg_order_eur":round(total_rev/len(sales),2) if sales else 0},
            "dishes":dishes,"best_dishes":dishes[:5],"worst_dishes":list(reversed(dishes[-5:])),
            "time":times,"reviews":rev,"recommendations":recommendations(dishes, times, rev)}

def answer_question(question: str, report: dict) -> dict:
    """Rule-based Q&A with cited numbers. Optional LLM hook: see README."""
    q = question.lower(); s = report["summary"]
    def ans(text, cite): return {"answer":text,"citations":cite,"mode":"rule-based (no API key)"}
    if any(w in q for w in ["best","top","bestseller","beliebt","meistverkauft"]):
        d = report["best_dishes"][0]
        return ans(f"Your best seller is {d['dish']}: {d['units']} units, €{d['revenue_eur']:,.2f} revenue, {d['margin_pct']}% margin.",
                   [f"dish={d['dish']}",f"units={d['units']}",f"revenue_eur={d['revenue_eur']}"])
    if any(w in q for w in ["worst","slow","schlecht","wenig"]):
        d = report["worst_dishes"][0]
        return ans(f"Your slowest dish is {d['dish']}: only {d['units']} units, €{d['revenue_eur']:,.2f} revenue.",
                   [f"dish={d['dish']}",f"units={d['units']}"])
    if any(w in q for w in ["margin","profit","gewinn","marge","food cost","wareneinsatz"]):
        return ans(f"Revenue €{s['revenue_eur']:,.2f}, food cost €{s['food_cost_eur']:,.2f} ({s['food_cost_pct']}%), gross margin €{s['gross_margin_eur']:,.2f}. Healthy food cost is usually 28-35%.",
                   [f"revenue_eur={s['revenue_eur']}",f"food_cost_pct={s['food_cost_pct']}"])
    if any(w in q for w in ["hour","peak","busy","stoßzeit","uhr","staff","personal"]):
        peak = max(report["time"]["revenue_by_hour"], key=lambda h:h["revenue_eur"])
        return ans(f"Your peak hour is {peak['hour']}:00 with €{peak['revenue_eur']:,.2f} revenue. Staff strongest then.",
                   [f"peak_hour={peak['hour']}",f"revenue_eur={peak['revenue_eur']}"])
    if any(w in q for w in ["review","bewertung","customer","kunde","complaint","beschwerde"]):
        r = report["reviews"]
        return ans(f"{r['count']} reviews, average {r['avg_rating']}/5. Sentiment: {r['sentiment']}. Top themes: {list(r['themes'].keys())[:3]}.",
                   [f"reviews={r['count']}",f"avg_rating={r['avg_rating']}"])
    if any(w in q for w in ["recommend","improve","empfehlung","verbessern","price","preis"]):
        recs = report["recommendations"][:3]
        return ans("Top recommendations: " + " | ".join(r["title_en"] for r in recs),
                   [r["type"] for r in recs])
    return ans(f"In this period: {s['orders']} orders, €{s['revenue_eur']:,.2f} revenue, average order €{s['avg_order_eur']}. Ask me about best dishes, margins, peak hours, reviews or recommendations.",
               [f"orders={s['orders']}",f"revenue_eur={s['revenue_eur']}"])
