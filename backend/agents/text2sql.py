"""
Text-to-SQL Agent — converts natural language to Oracle SQL,
executes against ADW, and streams AI-generated business insights.

This is the core capability that makes your DWH conversational.
"""
import logging
from typing import AsyncIterator
from langchain_core.messages import HumanMessage, SystemMessage

from backend.core.llm import get_llm
from backend.core.database import execute_query
from backend.tools.schema_loader import get_schema_context
from backend.tools.sql_validator import validate_sql, extract_sql_from_llm_response, SQLValidationError

logger = logging.getLogger(__name__)

SQL_GENERATION_SYSTEM = """You are an expert Oracle SQL developer with deep knowledge of Oracle ADW syntax.

Given a database schema and a user question, generate a precise, efficient Oracle SQL SELECT query.

Rules:
- Use ONLY the tables and columns from the provided schema
- Use Oracle SQL syntax (ROWNUM, TO_DATE, NVL, DECODE, CONNECT BY, etc.)
- Always use table aliases for multi-table queries
- Add ORDER BY for ranked/top-N queries
- Use FETCH FIRST N ROWS ONLY for limiting results (Oracle 12c+ syntax)
- Return ONLY the SQL query — no explanation, no markdown, no comments

Schema:
{schema}
"""

INSIGHT_SYSTEM = """You are a senior business analyst presenting data insights to executives.

Given a SQL query and its results, produce a concise, insightful business narrative.

Format:
- 2-3 sentence summary of key finding
- 2-3 bullet points of notable observations
- 1 actionable recommendation

Keep it clear, jargon-free, and focused on business impact.
"""


async def run_text2sql(question: str) -> dict:
    """
    Full Text-to-SQL pipeline:
    1. Load schema context
    2. Generate Oracle SQL with LLM
    3. Validate SQL safety
    4. Execute against Oracle ADW
    5. Generate business insight

    Returns structured result with SQL, data, and insight.
    """
    logger.info(f"Text-to-SQL: '{question[:80]}'")

    llm = get_llm()
    schema = get_schema_context()

    # Step 1: Generate SQL
    sql_prompt = SQL_GENERATION_SYSTEM.format(schema=schema)
    sql_response = llm.invoke([
        SystemMessage(content=sql_prompt),
        HumanMessage(content=f"Question: {question}"),
    ])

    raw_sql = sql_response.content

    # Step 2: Extract + validate SQL
    try:
        extracted_sql = extract_sql_from_llm_response(raw_sql)
        safe_sql = validate_sql(extracted_sql)
    except SQLValidationError as e:
        logger.warning(f"SQL validation failed: {e}")
        return {
            "question": question,
            "sql": raw_sql,
            "error": str(e),
            "rows": [],
            "insight": "Could not generate a safe SQL query for this request. Please rephrase.",
            "row_count": 0,
        }

    # Step 3: Execute
    try:
        rows = execute_query(safe_sql)
    except Exception as e:
        logger.error(f"Query execution failed: {e}")
        return {
            "question": question,
            "sql": safe_sql,
            "error": str(e),
            "rows": [],
            "insight": "Query executed but returned an error. Check the SQL and database connection.",
            "row_count": 0,
        }

    # Step 4: Generate insight
    result_preview = str(rows[:10]) if rows else "No rows returned."
    insight_response = llm.invoke([
        SystemMessage(content=INSIGHT_SYSTEM),
        HumanMessage(content=(
            f"Question: {question}\n"
            f"SQL: {safe_sql}\n"
            f"Results ({len(rows)} rows): {result_preview}"
        )),
    ])

    return {
        "question": question,
        "sql": safe_sql,
        "rows": rows,
        "row_count": len(rows),
        "insight": insight_response.content,
        "error": None,
    }


async def stream_insight(question: str, sql: str, rows: list) -> AsyncIterator[str]:
    """Stream AI insight generation token by token (SSE)."""
    llm = get_llm(streaming=True)
    result_preview = str(rows[:10]) if rows else "No rows returned."

    messages = [
        SystemMessage(content=INSIGHT_SYSTEM),
        HumanMessage(content=(
            f"Question: {question}\nSQL: {sql}\n"
            f"Results ({len(rows)} rows): {result_preview}"
        )),
    ]

    async for chunk in llm.astream(messages):
        if chunk.content:
            yield chunk.content
