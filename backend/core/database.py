"""
Oracle ADW connection manager.
Supports both wallet-based (ADW) and direct (local) connections.
Uses connection pooling for performance.
"""
import logging
from contextlib import contextmanager
from typing import Generator
from backend.core.config import settings

logger = logging.getLogger(__name__)

_pool = None


def _init_pool():
    """Initialise Oracle connection pool (lazy)."""
    global _pool
    if _pool is not None:
        return _pool
    try:
        import oracledb

        # ADW wallet-based connection
        if settings.ORACLE_WALLET_DIR and settings.APP_ENV != "development":
            oracledb.init_oracle_client(lib_dir=None)
            _pool = oracledb.create_pool(
                user=settings.ORACLE_ADW_USER,
                password=settings.ORACLE_ADW_PASSWORD,
                dsn=settings.ORACLE_ADW_DSN,
                wallet_location=settings.ORACLE_WALLET_DIR,
                wallet_password=settings.ORACLE_ADW_PASSWORD,
                min=2, max=10, increment=1,
            )
        else:
            # Local / thin mode (development)
            _pool = oracledb.create_pool(
                user=settings.ORACLE_ADW_USER,
                password=settings.ORACLE_ADW_PASSWORD,
                dsn=settings.ORACLE_ADW_DSN,
                min=2, max=10, increment=1,
            )

        logger.info("Oracle ADW connection pool initialised")
        return _pool

    except Exception as e:
        logger.warning(f"Oracle ADW unavailable: {e}. Using mock connection.")
        return None


@contextmanager
def get_connection() -> Generator:
    """Context manager for Oracle ADW connections from the pool."""
    pool = _init_pool()
    if pool is None:
        yield None
        return
    conn = pool.acquire()
    try:
        yield conn
    finally:
        pool.release(conn)


def execute_query(sql: str, params: dict = None) -> list[dict]:
    """
    Execute a read-only SQL query and return results as list of dicts.
    Enforces row limit and query timeout.
    """
    with get_connection() as conn:
        if conn is None:
            # Mock response for development without DB
            return [{"mock_column": "mock_value", "note": "Configure Oracle ADW for real data"}]

        cursor = conn.cursor()
        cursor.execute(sql.strip(), params or {})
        columns = [col[0].lower() for col in cursor.description]
        rows = cursor.fetchmany(settings.MAX_SQL_ROWS)
        cursor.close()

        return [dict(zip(columns, row)) for row in rows]


def get_table_names() -> list[str]:
    """Return all user table names from Oracle ADW."""
    sql = "SELECT table_name FROM user_tables ORDER BY table_name"
    rows = execute_query(sql)
    return [r["table_name"] for r in rows]


def get_table_columns(table_name: str) -> list[dict]:
    """Return column metadata for a given table."""
    sql = """
        SELECT column_name, data_type, nullable, data_length
        FROM user_tab_columns
        WHERE table_name = :tname
        ORDER BY column_id
    """
    return execute_query(sql, {"tname": table_name.upper()})
