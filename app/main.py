"""GastroLens AI — FastAPI backend + single-page UI. No API keys required."""
from fastapi import FastAPI, UploadFile, File
from fastapi.responses import HTMLResponse, JSONResponse
from pydantic import BaseModel
from .analytics import parse_sales_csv, parse_reviews_csv, analyse, answer_question
from .sample_data import sales_csv, reviews_csv
from .ui import INDEX_HTML

app = FastAPI(title="GastroLens AI", version="1.0.0",
              description="AI business assistant for German restaurants & SMEs. Demo data is synthetic.")
_state = {}

def _report():
    if "report" not in _state:
        _state["report"] = analyse(parse_sales_csv(sales_csv()), parse_reviews_csv(reviews_csv()))
        _state["source"] = "sample (synthetic demo data)"
    return _state["report"]

@app.get("/", response_class=HTMLResponse)
def index(): return INDEX_HTML

@app.get("/health")
def health(): return {"status":"ok","service":"gastrolens-ai","data_source":_state.get("source","sample (synthetic demo data)")}

@app.get("/api/report")
def report():
    r = _report(); return {"data_source":_state["source"], **r}

@app.get("/api/kpis")
def kpis(): return {"data_source":_state.get("source","sample"), **_report()["summary"]}

@app.get("/api/dishes")
def dishes(): return {"best":_report()["best_dishes"],"worst":_report()["worst_dishes"],"all":_report()["dishes"]}

@app.get("/api/recommendations")
def recs(): return {"recommendations":_report()["recommendations"]}

class Question(BaseModel): question: str

@app.post("/api/ask")
def ask(q: Question): return answer_question(q.question, _report())

@app.post("/api/upload")
async def upload(sales: UploadFile = File(...), reviews: UploadFile | None = File(None)):
    sales_rows = parse_sales_csv((await sales.read()).decode("utf-8-sig", errors="ignore"))
    if not sales_rows:
        return JSONResponse(status_code=422, content={"error":"No valid sales rows. Required columns: timestamp,dish,category,quantity,price_eur,food_cost_eur,channel"})
    review_rows = []
    if reviews is not None:
        review_rows = parse_reviews_csv((await reviews.read()).decode("utf-8-sig", errors="ignore"))
    _state["report"] = analyse(sales_rows, review_rows)
    _state["source"] = f"uploaded: {sales.filename}"
    return {"data_source":_state["source"], **_state["report"]}

@app.post("/api/reset")
def reset():
    _state.clear(); _report()
    return {"status":"reset to sample data"}
