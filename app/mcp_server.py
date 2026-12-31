"""MCP server mode: AI assistants query restaurant KPIs safely (read-only).
Run: python -m app.mcp_server   (stdio transport, like DataLens MCP)"""
from mcp.server.fastmcp import FastMCP
from .analytics import parse_sales_csv, parse_reviews_csv, analyse, answer_question
from .sample_data import sales_csv, reviews_csv

mcp = FastMCP("gastrolens-ai")
_report = analyse(parse_sales_csv(sales_csv()), parse_reviews_csv(reviews_csv()))

@mcp.tool()
def restaurant_kpis() -> dict:
    """Revenue, orders, food-cost % and gross margin for the restaurant."""
    return _report["summary"]

@mcp.tool()
def best_dishes() -> list:
    """Top 5 dishes by revenue with units and margin %."""
    return _report["best_dishes"]

@mcp.tool()
def recommendations() -> list:
    """Smart recommendations: pricing, staffing, menu, quality."""
    return _report["recommendations"]

@mcp.tool()
def ask_restaurant_data(question: str) -> dict:
    """Ask a question about the restaurant data; answer cites exact numbers."""
    return answer_question(question, _report)

if __name__ == "__main__":
    mcp.run()
