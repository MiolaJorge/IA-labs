"""Ask AdventureWorks a question in plain language.

Usage:  python ask.py "¿Cuáles fueron los 5 productos más vendidos en 2013?"
Env:    OPENAI_API_KEY, optional OPENAI_BASE_URL / MODEL, SQL_CONN (ODBC string for a read-only login)
"""
import os
import re
import sys
from pathlib import Path

import pyodbc
from openai import OpenAI

from guardrails import UnsafeQuery, validate

SCHEMA = Path(__file__).with_name("schema_context.md").read_text(encoding="utf-8")
MODEL = os.getenv("MODEL", "gpt-4o-mini")
TIMEOUT_S = 15

SYSTEM = f"""You write a single read-only T-SQL SELECT for SQL Server (AdventureWorks2022).
Use only these tables and columns, always schema-qualified:
{SCHEMA}
Return only the SQL, no explanation, no markdown fences. If the question cannot be answered
with these tables, return: SELECT 'not answerable' AS message"""


def generate_sql(question: str) -> str:
    client = OpenAI()
    resp = client.chat.completions.create(
        model=MODEL, temperature=0,
        messages=[{"role": "system", "content": SYSTEM},
                  {"role": "user", "content": question}])
    sql = resp.choices[0].message.content.strip()
    return re.sub(r"^```\w*\s*|\s*```$", "", sql)


def run(sql: str):
    conn = pyodbc.connect(os.environ["SQL_CONN"], readonly=True, timeout=5)
    conn.timeout = TIMEOUT_S          # per-query timeout
    cur = conn.cursor()
    cur.execute(sql)
    cols = [c[0] for c in cur.description]
    return cols, cur.fetchall()


def main():
    question = " ".join(sys.argv[1:]) or input("Question: ")
    raw = generate_sql(question)
    print("\n-- Generated SQL\n" + raw)
    try:
        safe = validate(raw)
    except UnsafeQuery as e:
        print(f"\nBlocked: {e}")
        sys.exit(1)
    cols, rows = run(safe)
    print("\n" + " | ".join(cols))
    for r in rows:
        print(" | ".join("" if v is None else str(v) for v in r))
    print(f"\n{len(rows)} row(s)")


if __name__ == "__main__":
    main()
