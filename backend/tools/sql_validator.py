"""
SQL Validator — enforces safety rules on LLM-generated SQL before execution.
Prevents destructive, expensive, or malicious queries in production ADW.
"""
import re
import logging

logger = logging.getLogger(__name__)

# Blocked SQL keywords (DML / DDL / dangerous operations)
BLOCKED_KEYWORDS = {
    "INSERT", "UPDATE", "DELETE", "DROP", "TRUNCATE",
    "CREATE", "ALTER", "MERGE", "EXEC", "EXECUTE",
    "GRANT", "REVOKE", "COMMIT", "ROLLBACK",
    "DBMS_", "UTL_", "SYS.", "DUAL",
}

MAX_QUERY_LENGTH = 2000


class SQLValidationError(Exception):
    pass


def validate_sql(sql: str) -> str:
    """
    Validate and sanitise LLM-generated SQL.
    Returns cleaned SQL if safe, raises SQLValidationError otherwise.
    """
    if not sql or not sql.strip():
        raise SQLValidationError("Empty SQL query.")

    # Strip markdown code fences if LLM wrapped in ```sql
    sql = re.sub(r"```sql\s*", "", sql, flags=re.IGNORECASE)
    sql = re.sub(r"```\s*", "", sql)
    sql = sql.strip().rstrip(";")

    if len(sql) > MAX_QUERY_LENGTH:
        raise SQLValidationError(f"Query too long ({len(sql)} chars). Max: {MAX_QUERY_LENGTH}.")

    sql_upper = sql.upper()

    # Must start with SELECT
    if not sql_upper.lstrip().startswith("SELECT"):
        raise SQLValidationError("Only SELECT queries are permitted.")

    # Check for blocked keywords
    for keyword in BLOCKED_KEYWORDS:
        pattern = r'\b' + re.escape(keyword) + r'\b'
        if re.search(pattern, sql_upper):
            raise SQLValidationError(f"Blocked keyword detected: {keyword}")

    # No semicolons (prevents SQL injection stacking)
    if ";" in sql:
        raise SQLValidationError("Semicolons not permitted in queries.")

    logger.info(f"SQL validated successfully: {sql[:80]}...")
    return sql


def extract_sql_from_llm_response(response: str) -> str:
    """
    Extract SQL from an LLM response that may contain explanation text.
    Looks for ```sql blocks first, then falls back to SELECT detection.
    """
    # Try to extract from code block
    code_block = re.search(r"```(?:sql)?\s*(SELECT[\s\S]*?)```", response, re.IGNORECASE)
    if code_block:
        return code_block.group(1).strip()

    # Find SELECT statement in plain text
    select_match = re.search(r"(SELECT[\s\S]+?)(?:\n\n|$)", response, re.IGNORECASE)
    if select_match:
        return select_match.group(1).strip()

    return response.strip()
