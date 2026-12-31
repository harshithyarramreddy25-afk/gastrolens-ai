from fastapi.testclient import TestClient
from app.main import app
from app.analytics import parse_sales_csv, parse_reviews_csv, analyse, answer_question
from app.sample_data import sales_csv, reviews_csv

client = TestClient(app)

def test_sample_report():
    r = analyse(parse_sales_csv(sales_csv()), parse_reviews_csv(reviews_csv()))
    assert r["summary"]["revenue_eur"] > 0
    assert r["summary"]["orders"] > 500
    assert 10 < r["summary"]["food_cost_pct"] < 60
    assert r["best_dishes"][0]["revenue_eur"] >= r["best_dishes"][-1]["revenue_eur"]
    assert len(r["recommendations"]) >= 3
    assert r["reviews"]["count"] == 48

def test_ask_cites_numbers():
    r = analyse(parse_sales_csv(sales_csv()), parse_reviews_csv(reviews_csv()))
    a = answer_question("Which dish is the best seller?", r)
    assert r["best_dishes"][0]["dish"] in a["answer"] and a["citations"]

def test_api_endpoints():
    assert client.get("/health").json()["status"] == "ok"
    assert client.get("/").status_code == 200
    assert "GastroLens" in client.get("/").text
    assert client.get("/api/kpis").json()["revenue_eur"] > 0
    assert client.get("/api/dishes").json()["best"]
    assert client.get("/api/recommendations").json()["recommendations"]
    a = client.post("/api/ask", json={"question": "What is my food cost margin?"}).json()
    assert "margin" in a["answer"].lower()

def test_upload_and_reset():
    csv_data = ("timestamp,dish,category,quantity,price_eur,food_cost_eur,channel\n"
                "2026-12-20T19:00:00,Burger,Main,2,15.0,5.0,dine-in\n"
                "2026-12-20T20:00:00,Salad,Starter,1,9.0,3.0,dine-in\n")
    r = client.post("/api/upload", files={"sales": ("sales.csv", csv_data, "text/csv")})
    assert r.status_code == 200 and r.json()["summary"]["revenue_eur"] == 39.0
    bad = client.post("/api/upload", files={"sales": ("x.csv", "a,b\n1,2\n", "text/csv")})
    assert bad.status_code == 422
    assert client.post("/api/reset").status_code == 200
    assert client.get("/api/kpis").json()["orders"] > 500
