# IA Labs

Practical experiments that put AI to work on real database tasks: asking questions in plain language, reviewing execution plans and searching a data dictionary.
Each lab runs locally against Microsoft's public **AdventureWorks2022** sample database, with clear guardrails so the AI never touches data it shouldn't.

> Lab 01 is ready; 02, 03 and 04 are in progress. These are lab demos built on public sample data, not client code.

| # | Lab | What it shows |
|---|-----|---------------|
| 01 | [Text-to-SQL with guardrails](01-text-to-sql/) | Ask a business question in English or Spanish and get a read-only SQL query, validated before it runs: SELECT only, allow-listed schemas, row limits and a timeout. |
| 02 | AI execution-plan reviewer | Feed it an actual execution plan (XML) and get a plain-language review: scans, key lookups, bad estimates and index suggestions, each tied to the plan operator it came from. |
| 03 | Data dictionary assistant (RAG) | Index table and column descriptions, then ask "where do we store a customer's shipping address?" and get the tables, columns and joins with sources. |
| 04 | [DBA on-call crew (CrewAI)](04-dba-oncall-crew/) | Three agents (monitor, tuner, reviewer) diagnose a SQL Server incident with read-only tools and write a change ticket for a human to approve. Work in progress. |

## Stack
- Python 3.11+
- SQL Server 2019+ with AdventureWorks2022, connected through `pyodbc`
- An LLM API of your choice (OpenAI-compatible), with the key read from an environment variable
- A local vector store for lab 03

## Principles
- Read-only by default: the AI suggests, a person decides.
- Every answer shows the SQL or the source it is based on.
- No real or personal data: public sample databases only.

## About me
**Jorge L. Miola** — Systems Engineer, SQL Server DBA and data architect (SQL Server, Oracle 19c, MySQL/MariaDB, MongoDB).
I build practical data tooling and help teams fix slow databases and migrate between engines.

Available for freelance work: query tuning, migrations, health checks, data modeling and AI-assisted data tools.

## License
MIT
