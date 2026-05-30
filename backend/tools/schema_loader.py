"""
Schema Loader — fetches Oracle ADW table and column metadata
to inject into Text-to-SQL prompts. Schema-aware prompting
dramatically reduces hallucinated column/table names.
"""
import logging
from functools import lru_cache
from backend.core.database import get_table_names, get_table_columns

logger = logging.getLogger(__name__)


@lru_cache(maxsize=1)
def get_schema_context(max_tables: int = 30) -> str:
    """
    Build a schema context string for SQL generation prompts.
    Returns a formatted description of tables and their columns.
    """
    try:
        tables = get_table_names()[:max_tables]
        if not tables:
            return _mock_schema()

        schema_parts = []
        for table in tables:
            columns = get_table_columns(table)
            col_descriptions = ", ".join(
                f"{c['column_name']} ({c['data_type']})"
                for c in columns
            )
            schema_parts.append(f"  {table}({col_descriptions})")

        schema_text = "\n".join(schema_parts)
        logger.info(f"Schema context built: {len(tables)} tables")
        return f"Oracle ADW Tables:\n{schema_text}"

    except Exception as e:
        logger.warning(f"Could not load schema: {e}. Using mock schema.")
        return _mock_schema()


def _mock_schema() -> str:
    """Sample schema for development/demo without a live DB."""
    return """Oracle ADW Tables (sample):
  SALES(sale_id NUMBER, product_id NUMBER, customer_id NUMBER, amount NUMBER, sale_date DATE, region VARCHAR2)
  PRODUCTS(product_id NUMBER, product_name VARCHAR2, category VARCHAR2, unit_price NUMBER, stock_qty NUMBER)
  CUSTOMERS(customer_id NUMBER, customer_name VARCHAR2, email VARCHAR2, country VARCHAR2, segment VARCHAR2)
  ORDERS(order_id NUMBER, customer_id NUMBER, order_date DATE, status VARCHAR2, total_amount NUMBER)
  EMPLOYEES(employee_id NUMBER, name VARCHAR2, department VARCHAR2, hire_date DATE, salary NUMBER)
  KPI_DAILY(kpi_date DATE, metric_name VARCHAR2, metric_value NUMBER, region VARCHAR2, department VARCHAR2)"""


def invalidate_schema_cache():
    """Call this when schema changes (e.g. after dbt run)."""
    get_schema_context.cache_clear()
    logger.info("Schema cache invalidated")
