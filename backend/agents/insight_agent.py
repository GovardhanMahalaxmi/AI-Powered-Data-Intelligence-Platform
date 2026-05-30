"""
Insight Reporter — generates AI-powered executive summaries and KPI narratives
from Oracle ADW Gold layer data. Runs daily and delivers to Slack/email.
"""
import logging
from datetime import datetime
from backend.core.database import execute_query
from backend.core.llm import get_llm
from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)

EXECUTIVE_SUMMARY_PROMPT = """You are a Chief Data Officer preparing a daily business intelligence briefing.

Using the KPI data provided, write a concise executive summary covering:
1. **Performance Highlights** — what went well
2. **Areas of Concern** — metrics below target or declining
3. **Key Trends** — patterns worth watching
4. **Recommended Actions** — 2-3 specific next steps

Tone: professional, data-driven, concise. Max 300 words.
"""


def generate_daily_report() -> dict:
    """
    Generate a daily AI executive summary from DWH KPI data.
    Queries the Gold layer KPI tables and synthesises with LLM.
    """
    logger.info("Generating daily AI insight report")

    # Pull KPI snapshot from Gold layer
    kpi_data = _fetch_kpi_snapshot()

    # Generate executive summary
    summary = _generate_summary(kpi_data)

    return {
        "report_date": datetime.utcnow().strftime("%Y-%m-%d"),
        "generated_at": datetime.utcnow().isoformat(),
        "kpi_snapshot": kpi_data,
        "executive_summary": summary,
    }


def _fetch_kpi_snapshot() -> list[dict]:
    """Fetch latest KPIs from Gold layer tables."""
    kpi_queries = [
        ("Total Revenue Today",
         "SELECT NVL(SUM(amount), 0) AS value FROM sales WHERE TRUNC(sale_date) = TRUNC(SYSDATE)"),
        ("Orders Today",
         "SELECT COUNT(*) AS value FROM orders WHERE TRUNC(order_date) = TRUNC(SYSDATE)"),
        ("Revenue vs Yesterday",
         """SELECT
              ROUND((today.rev - yday.rev) / NULLIF(yday.rev, 0) * 100, 1) AS value
            FROM
              (SELECT NVL(SUM(amount),0) rev FROM sales WHERE TRUNC(sale_date)=TRUNC(SYSDATE)) today,
              (SELECT NVL(SUM(amount),0) rev FROM sales WHERE TRUNC(sale_date)=TRUNC(SYSDATE-1)) yday
         """),
        ("Active Customers (30d)",
         "SELECT COUNT(DISTINCT customer_id) AS value FROM orders WHERE order_date >= SYSDATE-30"),
    ]

    snapshot = []
    for name, sql in kpi_queries:
        try:
            result = execute_query(sql)
            value = result[0].get("value", 0) if result else 0
            snapshot.append({"metric": name, "value": value})
        except Exception as e:
            logger.warning(f"KPI query failed for '{name}': {e}")
            snapshot.append({"metric": name, "value": "N/A", "error": str(e)})

    return snapshot


def _generate_summary(kpi_data: list[dict]) -> str:
    """Generate LLM executive summary from KPI data."""
    llm = get_llm()
    kpi_text = "\n".join(f"- {k['metric']}: {k['value']}" for k in kpi_data)

    response = llm.invoke([
        SystemMessage(content=EXECUTIVE_SUMMARY_PROMPT),
        HumanMessage(content=f"Today's KPI Data:\n{kpi_text}"),
    ])
    return response.content
