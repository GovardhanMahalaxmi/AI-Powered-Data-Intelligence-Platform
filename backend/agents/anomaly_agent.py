"""
Anomaly Detection Agent — detects outliers and anomalies in DWH metrics.

Combines:
- Z-score detection (standard deviations from mean)
- IQR (Interquartile Range) for skewed distributions
- LLM explanation of detected anomalies in business context

Designed for time-series KPI metrics in Oracle ADW.
"""
import logging
import statistics
from datetime import datetime
from typing import Optional

from backend.core.database import execute_query
from backend.core.llm import get_llm
from langchain_core.messages import HumanMessage, SystemMessage

logger = logging.getLogger(__name__)

Z_SCORE_THRESHOLD = 2.5    # Flag values > 2.5 std deviations from mean
IQR_MULTIPLIER = 1.5       # Standard IQR outlier multiplier


def detect_anomalies(
    table: str,
    metric_column: str,
    date_column: str = "metric_date",
    lookback_days: int = 90,
) -> dict:
    """
    Detect anomalies in a numeric metric column over time.

    Steps:
    1. Pull recent metric values from Oracle ADW
    2. Apply Z-score + IQR statistical detection
    3. Use LLM to explain anomalies in business context
    """
    logger.info(f"Anomaly detection: {table}.{metric_column} (last {lookback_days} days)")

    # Fetch time-series data
    sql = f"""
        SELECT {date_column} AS metric_date,
               {metric_column} AS metric_value
        FROM {table}
        WHERE {date_column} >= SYSDATE - {lookback_days}
          AND {metric_column} IS NOT NULL
        ORDER BY {date_column}
    """

    try:
        rows = execute_query(sql)
    except Exception as e:
        return {"error": str(e), "anomalies": []}

    if len(rows) < 10:
        return {
            "table": table,
            "metric": metric_column,
            "message": "Insufficient data for anomaly detection (need ≥10 data points)",
            "anomalies": [],
        }

    values = [float(r["metric_value"]) for r in rows]
    dates = [r["metric_date"] for r in rows]

    # Statistical detection
    anomaly_indices = _detect_statistical_anomalies(values)
    anomalies = [
        {
            "date": str(dates[i]),
            "value": values[i],
            "mean": round(statistics.mean(values), 2),
            "std_dev": round(statistics.stdev(values), 2),
            "z_score": round(_z_score(values[i], values), 2),
        }
        for i in anomaly_indices
    ]

    # LLM explanation
    explanation = _explain_anomalies(table, metric_column, anomalies, values)

    return {
        "table": table,
        "metric": metric_column,
        "period_days": lookback_days,
        "data_points": len(rows),
        "anomaly_count": len(anomalies),
        "anomalies": anomalies,
        "mean": round(statistics.mean(values), 2),
        "std_dev": round(statistics.stdev(values), 2),
        "explanation": explanation,
        "checked_at": datetime.utcnow().isoformat(),
    }


def _z_score(value: float, population: list[float]) -> float:
    mean = statistics.mean(population)
    std = statistics.stdev(population)
    return (value - mean) / std if std > 0 else 0.0


def _detect_statistical_anomalies(values: list[float]) -> list[int]:
    """Combined Z-score and IQR detection — returns indices of anomalies."""
    anomaly_indices = set()
    mean = statistics.mean(values)
    std = statistics.stdev(values)

    # Z-score
    for i, v in enumerate(values):
        if std > 0 and abs((v - mean) / std) > Z_SCORE_THRESHOLD:
            anomaly_indices.add(i)

    # IQR
    sorted_vals = sorted(values)
    q1 = sorted_vals[len(sorted_vals) // 4]
    q3 = sorted_vals[(3 * len(sorted_vals)) // 4]
    iqr = q3 - q1
    lower = q1 - IQR_MULTIPLIER * iqr
    upper = q3 + IQR_MULTIPLIER * iqr
    for i, v in enumerate(values):
        if v < lower or v > upper:
            anomaly_indices.add(i)

    return sorted(anomaly_indices)


def _explain_anomalies(
    table: str,
    metric: str,
    anomalies: list[dict],
    all_values: list[float],
) -> str:
    """Use LLM to explain anomalies in plain business language."""
    if not anomalies:
        return f"✅ No anomalies detected in {metric}. Values are within normal range."

    llm = get_llm()
    anomaly_summary = "\n".join(
        f"  - {a['date']}: value={a['value']}, z-score={a['z_score']}"
        for a in anomalies[:5]
    )

    response = llm.invoke([
        SystemMessage(content=(
            "You are a senior data analyst explaining metric anomalies to business stakeholders. "
            "Provide possible business reasons for each anomaly and suggest investigation steps. "
            "Be concise and practical."
        )),
        HumanMessage(content=(
            f"Metric: {metric} from table {table}\n"
            f"Baseline: mean={round(statistics.mean(all_values), 2)}, "
            f"std={round(statistics.stdev(all_values), 2)}\n"
            f"Anomalies detected:\n{anomaly_summary}\n\n"
            "Explain possible causes and recommended actions:"
        )),
    ])
    return response.content
