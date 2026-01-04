from typing import Any, Dict, List, Optional, Callable
from app.db.connection import get_connection, transactional_query


class QUERY_HELPER:
    """Database query helper singleton"""
    
    @staticmethod
    async def fetch_one(query: str, *params) -> Optional[Dict[str, Any]]:
        """Return one record as dict or None"""
        async with get_connection() as conn:
            row = await conn.fetchrow(query, *params)
            return dict(row) if row else None

    @staticmethod
    async def fetch_all(query: str, *params) -> List[Dict[str, Any]]:
        """Return all records as list of dicts"""
        async with get_connection() as conn:
            rows = await conn.fetch(query, *params)
            return [dict(r) for r in rows]

    @staticmethod
    async def execute_query(query: str, *params) -> str:
        """Execute query (INSERT/UPDATE/DELETE)"""
        async with transactional_query() as conn:
            return await conn.execute(query, *params)

    @staticmethod
    async def execute_script(script: str) -> str:
        """Execute script (CREATE/DROP/ALTER)"""
        async with transactional_query() as conn:
            return await conn.execute(script)

    @staticmethod
    async def execute_transaction(callback: Callable, retries: int = 3):
        """Execute multiple queries in a single transaction with automatic rollback"""
        async with transactional_query(retries=retries) as conn:
            return await callback(conn)
    
    @staticmethod
    async def fetch_one_transactional(conn, query: str, *params) -> Optional[Dict[str, Any]]:
        """Helper: Fetch one record within existing transaction"""
        row = await conn.fetchrow(query, *params)
        return dict(row) if row else None
    
    @staticmethod
    async def fetch_all_transactional(conn, query: str, *params) -> List[Dict[str, Any]]:
        """Helper: Fetch all records within existing transaction"""
        rows = await conn.fetch(query, *params)
        return [dict(r) for r in rows]
    
    @staticmethod
    async def count(table: str, where: str = "", *params) -> int:
        """Count records in a table"""
        query = f"SELECT COUNT(*) as total FROM {table}"
        if where:
            query += f" WHERE {where}"
        result = await QUERY_HELPER.fetch_one(query, *params)
        return result['total'] if result else 0


query_helper = QUERY_HELPER()
