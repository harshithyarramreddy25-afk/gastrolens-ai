"""Synthetic sample data for a fictional Koblenz restaurant. Clearly labelled demo data."""
import csv, io, random
from datetime import datetime, timedelta

MENU = [  # dish, category, price, food cost, popularity weight
    ("Schnitzel Wiener Art","Main",16.90,5.40,10),("Currywurst mit Pommes","Main",11.50,3.20,8),
    ("Rinderburger Deluxe","Main",15.90,5.90,9),("Veggie Burger","Main",13.90,4.10,5),
    ("Pasta Arrabbiata","Main",12.90,3.00,6),("Flammkuchen Klassik","Main",11.90,3.40,7),
    ("Caesar Salat","Starter",9.90,3.80,4),("Tomatensuppe","Starter",6.90,1.60,3),
    ("Pommes Frites","Side",4.90,1.10,9),("Bratkartoffeln","Side",5.50,1.50,4),
    ("Apfelstrudel","Dessert",7.50,2.20,5),("Tiramisu","Dessert",7.90,2.90,6),
    ("Kölsch 0,5l","Drink",4.80,1.20,10),("Riesling Glas","Drink",6.50,2.40,6),
    ("Cola 0,4l","Drink",3.90,0.80,7),("Mineralwasser","Drink",3.20,0.50,5),
    ("Leberkäse Teller","Main",13.50,6.80,2),("Heringssalat","Starter",10.90,5.60,1),
]
REVIEWS = [
    (5,"Super lecker, freundlicher Service und gemütliche Atmosphäre!"),(5,"Best schnitzel in Koblenz, delicious and fresh."),
    (4,"Gutes Essen, aber lange Wartezeit am Freitagabend."),(2,"Food was cold and service slow, disappointed."),
    (5,"Toller Flammkuchen, schneller Service, empfehlenswert."),(3,"Essen gut, aber Preise etwas teuer für die Portion."),
    (4,"Friendly staff, great burger, will come again."),(1,"Unfreundlich und schmutzig, nie wieder."),
    (5,"Perfekt für Familien, lecker und freundlich."),(4,"Nice ambience, tasty pasta, a bit expensive."),
    (2,"Warten, warten... Essen kalt angekommen."),(5,"Wunderbar! Frisch, lecker, super Personal."),
    (4,"Good value lunch menu, fast service."),(3,"Average food, slow waiting time at peak."),
    (5,"Gemütlich, toller Riesling, freundliche Bedienung."),(4,"Delicious tiramisu, friendly waiter."),
]

def sales_csv(days=30, seed=42) -> str:
    rng = random.Random(seed)
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["timestamp","dish","category","quantity","price_eur","food_cost_eur","channel"])
    start = datetime(2026,12,1,11,0)
    weights = [m[4] for m in MENU]
    for d in range(days):
        day = start + timedelta(days=d)
        weekend = day.weekday() >= 5
        orders = rng.randint(55,85) if weekend else rng.randint(35,60)
        for _ in range(orders):
            hour = rng.choices([12,13,18,19,20,21],[3,3,2,4,4,2])[0]
            ts = day.replace(hour=hour, minute=rng.randint(0,59))
            for _ in range(rng.randint(1,3)):
                dish,cat,price,cost,_w = rng.choices(MENU,weights=weights)[0]
                w.writerow([ts.isoformat(),dish,cat,rng.randint(1,2),price,cost,
                            rng.choices(["dine-in","takeaway","delivery"],[7,2,1])[0]])
    return out.getvalue()

def reviews_csv() -> str:
    out = io.StringIO(); w = csv.writer(out)
    w.writerow(["date","rating","text"])
    for i,(rating,text) in enumerate(REVIEWS*3):
        w.writerow([f"2026-12-{1+i%28:02d}",rating,text])
    return out.getvalue()
