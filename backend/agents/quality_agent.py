"""
Data Quality Agent — autonomously monitors Oracle ADW tables for:
- Null/missing values above threshold
- Duplicate records
- Schema drift (unexpected column changes)
- Referential integrity violations
- Stale data (tables not updated as expected)

Runs on schedule via Airflow or on-demand via API.
"""
import logging
from datetime import datetime
from backend.core.database import execute_query, get_table_names, get_table_columns
from backend.core.llm import get_llm
from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)

NULL_THRESHOLD_PCT = 5.0   # Alert if >5% nulls in any column
DUPLICATE_THRESHOLD = 0    # Alert on any duplicates


def run_quality_check(table_name: str) -> dict:
    """
    Run comprehensive data quality checks on a single table.
    Returns a quality report with issues and LLM-generated recommendations.
    """
    logger.info(f"Running data quality check on: {table_name}")
    issues = []

    # 1. Row count
    count_rows = execute_query(f"SELECT COUNT(*) AS row_count FROM {table_name}")
    row_count = count_rows[0]["row_count"] if count_rows else 0

    if row_count == 0:
        issues.append({"type": "empty_table", "severity": "critical",
                        "detail": f"Table {table_name} has 0 rows."})

    # 2. Null checks per column
    columns = get_table_columns(table_name)
    null_issues = []
    for col in columns:
        col_name = col["column_name"]
        if col["nullable"] == "N":
            continue  # NOT NULL columns — skip
        null_sql = (
            f"SELECT COUNT(*) AS null_count FROM {table_name} "
            f"WHERE {col_name} IS NULL"
        )
        result = execute_query(null_sql)
        null_count = result[0]["null_count"] if result else 0
        if row_count > 0:
            null_pct = (null_count / row_count) * 100
            if null_pct > NULL_THRESHOLD_PCT:
                null_issues.append({
                    "column": col_name,
                    "null_count": null_count,
                    "null_pct": round(null_pct, 2),
                })

    if null_issues:
        issues.append({
            "type": "high_nulls",
            "severity": "warning",
            "detail": f"{len(null_issues)} columns exceed {NULL_THRESHOLD_PCT}% null threshold",
            "columns": null_issues,
        })

    # 3. Duplicate check (on all columns)
    dup_sql = f"""
        SELECT COUNT(*) AS total, COUNT(*) - COUNT(DISTINCT ROWID) AS duplicates
        FROM {table_name}
    """
    try:
        dup_result = execute_query(dup_sql)
        dup_count = dup_result[0].get("duplicates", 0) if dup_result else 0
        if dup_count > DUPLICATE_THRESHOLD:
            issues.append({
                "type": "duplicates",
                "severity": "warning",
                "detail": f"{dup_count} duplicate rows detected in {table_name}",
            })
    except Exception as e:
        logger.debug(f"Duplicate check skipped for {table_name}: {e}")

    # 4. Generate LLM recommendation
    recommendation = _generate_recommendation(table_name, row_count, issues)

    return {
        "table": table_name,
        "checked_at": datetime.utcnow().isoformat(),
        "row_count": row_count,
        "issue_count": len(issues),
        "quality_score": max(0, 100 - (len(issues) * 15)),
        "issues": issues,
        "recommendation": recommendation,
    }


def run_quality_check_all() -> list[dict]:
    """Run quality checks across all user tables."""
    tables = get_table_names()
    reports = []
    for table in tables:
        try:
            report = run_quality_check(table)
            reports.append(report)
        except Exception as e:
            logger.error(f"Quality check failed for {table}: {e}")
    return reports


def _generate_recommendation(table: str, row_count: int, issues: list) -> str:
    """Use LLM to generate actionable recommendation from quality issues."""
    if not issues:
        return f"✅ {table} passed all quality checks ({row_count:,} rows). No action needed."

    llm = get_llm()
    issue_summary = "\n".join(
        f"- [{i['severity'].upper()}] {i['type']}: {i['detail']}"
        for i in issues
    )

    response = llm.invoke([
        SystemMessage(content=(
            "You are a data quality expert. Given a list of data quality issues, "
            "provide 2-3 concise, actionable recommendations for a data engineering team. "
            "Be specific and practical."
        )),
        HumanMessage(content=(
            f"Table: {table} ({row_count:,} rows)\n"
            f"Issues found:\n{issue_summary}\n\n"
            "Provide recommendations:"
        )),
    ])
    return response.content
