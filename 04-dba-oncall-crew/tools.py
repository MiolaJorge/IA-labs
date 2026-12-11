"""Read-only tools the crew can use. Every query goes through lab 01's guardrails idea:
the crew may only run the fixed diagnostic queries below, never free-form SQL."""
import os

import pyodbc
from crewai.tools import tool

DIAGNOSTICS = {
    "top_waits": """
        SELECT TOP 10 wait_type, wait_time_ms, waiting_tasks_count
        FROM sys.dm_os_wait_stats
        WHERE wait_type NOT LIKE 'SLEEP%' AND wait_type NOT LIKE 'BROKER%'
        ORDER BY wait_time_ms DESC""",
    "blocking": """
        SELECT session_id, blocking_session_id, wait_type, wait_time, DB_NAME(database_id) AS db
        FROM sys.dm_exec_requests WHERE blocking_session_id <> 0""",
    "top_queries": """
        SELECT TOP 10 qs.total_logical_reads / qs.execution_count AS avg_reads,
               qs.execution_count, SUBSTRING(st.text, 1, 400) AS query_text,
               CONVERT(varchar(64), qs.plan_handle, 1) AS plan_handle
        FROM sys.dm_exec_query_stats qs CROSS APPLY sys.dm_exec_sql_text(qs.sql_handle) st
        ORDER BY avg_reads DESC""",
    "last_backups": """
        SELECT d.name, MAX(b.backup_finish_date) AS last_backup, b.type
        FROM sys.databases d LEFT JOIN msdb.dbo.backupset b ON b.database_name = d.name
        GROUP BY d.name, b.type""",
    # TODO: add missing indexes, index fragmentation, file growth (see sql-performance-lab demo 03)
}


def _run(sql: str) -> str:
    conn = pyodbc.connect(os.environ["SQL_CONN"], readonly=True, timeout=5)
    conn.timeout = 15
    cur = conn.cursor()
    cur.execute(sql)
    cols = [c[0] for c in cur.description]
    rows = cur.fetchmany(50)
    return "\n".join([" | ".join(cols)] + [" | ".join(str(v) for v in r) for r in rows])


@tool("Run diagnostic")
def run_diagnostic(name: str) -> str:
    """Run one read-only diagnostic by name: top_waits, blocking, top_queries, last_backups."""
    if name not in DIAGNOSTICS:
        return f"Unknown diagnostic. Options: {', '.join(DIAGNOSTICS)}"
    return _run(DIAGNOSTICS[name])


@tool("Get execution plan")
def get_plan(plan_handle: str) -> str:
    """Return the cached execution plan XML (first 8000 chars) for a plan_handle from top_queries."""
    # TODO: validate plan_handle format (0x + hex) before using it
    return _run(f"SELECT CAST(query_plan AS nvarchar(max)) FROM sys.dm_exec_query_plan({plan_handle})")[:8000]
