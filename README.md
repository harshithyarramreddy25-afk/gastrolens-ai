# GastroLens AI 🍽️

**AI business assistant for German restaurants & small businesses.**
Upload sales + reviews → get best/worst dishes, revenue by day/hour, food-cost margin per dish,
review sentiment themes (German + English), smart recommendations in €, and chat Q&A over your
data with cited numbers. Bilingual EN/DE UI. No API key required for the core demo.

Built by **Harshith Chowdary Yarramreddy** (M.Sc. Web & Data Science, University of Koblenz) —
Python, FastAPI, LLM/RAG, MCP, BI. Companion project: [DataLens MCP](https://github.com/harshithyarramreddy25-afk/datalens-mcp).

> Demo dataset is **synthetic** (fictional Koblenz restaurant, 30 days, ~3,200 orders) and clearly labelled in the UI.

## Demo in 30 seconds
```bash
python -m venv .venv && .venv/bin/pip install -r requirements.txt
.venv/bin/uvicorn app.main:app --port 8000
# open http://localhost:8000  → KPIs, dishes, peak hours, recommendations, Ask-your-data, EN/DE toggle
```
Or Docker: `docker build -t gastrolens . && docker run -p 8000:8000 gastrolens`

**Demo script for owners/HR:** 1) Show KPI cards (€45,995 revenue, 30.9% food cost on sample).
2) Best dish Schnitzel vs slow sellers. 3) Peak-hour staffing insight. 4) Read 2 recommendations
with € impact. 5) Ask "Which dish is best?" — answer cites exact numbers. 6) Toggle DE.
7) Upload their own CSV live.

## Your own data (CSV)
- Sales: `timestamp,dish,category,quantity,price_eur,food_cost_eur,channel`
- Reviews: `date,rating,text` (German and English sentiment + themes: service, food, waiting, price, ambience)

## API
`GET /` UI · `GET /health` · `GET /api/report` · `GET /api/kpis` · `GET /api/dishes` ·
`GET /api/recommendations` · `POST /api/ask {"question": "..."}` ·
`POST /api/upload` (multipart sales + optional reviews) · `POST /api/reset` · OpenAPI at `/docs`

## MCP server mode
AI assistants (Claude, etc.) can query restaurant KPIs safely, read-only — same pattern as DataLens MCP:
```bash
.venv/bin/python -m app.mcp_server   # stdio; tools: restaurant_kpis, best_dishes, recommendations, ask_restaurant_data
```

## Architecture
```
CSV upload / sample data ─► app/analytics.py (stdlib statistics, sentiment, recommendations, cited Q&A)
                              ├─► app/main.py  FastAPI REST + single-page UI (app/ui.py, EN/DE)
                              └─► app/mcp_server.py  MCP tools for AI assistants
```
Core is rule-based/statistics so it runs free and offline. **Optional LLM hook:** replace/augment
`answer_question()` in `app/analytics.py` with an LLM call (OpenAI/Anthropic/local) using the
report JSON as grounded context — citations stay exact because numbers come from the analytics layer.

## Tests
```bash
.venv/bin/pip install pytest httpx && .venv/bin/python -m pytest tests -q   # 4 passed
```

## Roadmap / pilot offer
Free 2-week pilot for Koblenz restaurants → then €49–99/month: POS export connectors
(orderbird, Lightspeed, SumUp), weekly WhatsApp/email report, menu-price simulator,
Google-review monitoring, multi-location dashboard.

## Links
GitHub: https://github.com/harshithyarramreddy25-afk · Portfolio: https://harshithyarramreddy25-afk.github.io ·
LinkedIn: https://www.linkedin.com/in/harshith-chowdary-yarramreddy-19aa9a395
