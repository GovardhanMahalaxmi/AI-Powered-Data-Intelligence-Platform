"""API routes — Text-to-SQL, quality, anomaly, and insight endpoints."""
from fastapi import APIRouter, HTTPException
from fastapi.responses import StreamingResponse
from pydantic import BaseModel
from typing import Optional

from backend.agents.text2sql import run_text2sql, stream_insight
from backend.agents.quality_agent import run_quality_check, run_quality_check_all
from backend.agents.anomaly_agent import detect_anomalies
from backend.agents.insight_agent import generate_daily_report
from backend.tools.schema_loader import get_schema_context

router = APIRouter()


class QueryRequest(BaseModel):
    question: str
    stream_insight: Optional[bool] = False


class QualityRequest(BaseModel):
    table_name: str


class AnomalyRequest(BaseModel):
    table: str
    metric_column: str
    date_column: Optional[str] = "metric_date"
    lookback_days: Optional[int] = 90


# ── Text-to-SQL ────────────────────────────────────────────────────────────────

@router.post("/query")
async def natural_language_query(request: QueryRequest):
    """Convert natural language to SQL, execute on Oracle ADW, return results + insight."""
    if not request.question.strip():
        raise HTTPException(status_code=400, detail="Question cannot be empty.")

    result = await run_text2sql(request.question)

    if request.stream_insight and result.get("rows"):
        async def sse_stream():
            async for token in stream_insight(
                request.question, result["sql"], result["rows"]
            ):
                yield f"data: {token}\n\n"
            yield "data: [DONE]\n\n"

        return StreamingResponse(sse_stream(), media_type="text/event-stream")

    return result


@router.get("/schema")
async def get_schema():
    """Return the Oracle ADW schema context used for SQL generation."""
    schema = get_schema_context()
    return {"schema": schema}


# ── Data Quality ───────────────────────────────────────────────────────────────

@router.post("/quality/run")
async def run_quality(request: QualityRequest):
    """Run data quality checks on a specific Oracle ADW table."""
    try:
        report = run_quality_check(request.table_name.upper())
        return report
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))


@router.get("/quality/report")
async def quality_report_all():
    """Run data quality checks across all tables and return consolidated report."""
    reports = run_quality_check_all()
    total_issues = sum(r.get("issue_count", 0) for r in reports)
    avg_score = (
        sum(r.get("quality_score", 100) for r in reports) / len(reports)
        if reports else 100
    )
    return {
        "tables_checked": len(reports),
        "total_issues": total_issues,
        "average_quality_score": round(avg_score, 1),
        "reports": reports,
    }


# ── Anomaly Detection ──────────────────────────────────────────────────────────

@router.post("/anomaly/detect")
async def anomaly_detect(request: AnomalyRequest):
    """Detect statistical anomalies in a DWH metric column."""
    result = detect_anomalies(
        table=request.table.upper(),
        metric_column=request.metric_column,
        date_column=request.date_column,
        lookback_days=request.lookback_days,
    )
    return result


# ── Insights ───────────────────────────────────────────────────────────────────

@router.post("/insights/report")
async def daily_insight_report():
    """Generate AI executive summary from today's DWH KPIs."""
    report = generate_daily_report()
    return report


# ── Health ─────────────────────────────────────────────────────────────────────

@router.get("/health")
async def health():
    return {"status": "ok", "service": "AI-Powered Data Intelligence Platform"}
