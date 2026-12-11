# 01 · Text-to-SQL with guardrails

Ask AdventureWorks a question in plain English or Spanish; an LLM writes the T-SQL, and the code checks it before it runs.

```
python ask.py "¿Cuáles fueron los 5 productos más vendidos en 2013?"
```

## Guardrails (three layers)
1. **Prompt**: the model only sees an allow-listed slice of the schema (`schema_context.md`).
2. **Validation** (`guardrails.py`, parsed with sqlglot, never with regex):
   - exactly one statement, and it must be a `SELECT`
   - no `INSERT/UPDATE/DELETE/MERGE/DROP/ALTER/EXEC/SELECT INTO`
   - only tables in `Sales`, `Production` and `Person`; tables with personal data are blocked
   - the result is wrapped in `SELECT TOP (200)` whatever the model wrote
3. **Database**: runs as `ai_reader`, a login that can only `SELECT` (`read_only_login.sql`), with a 15 s query timeout.

The model suggests; the database never trusts it.

## Run it
```
pip install -r requirements.txt
export OPENAI_API_KEY=...            # or any OpenAI-compatible API via OPENAI_BASE_URL and MODEL
export SQL_CONN="DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=AdventureWorks2022;UID=ai_reader;PWD=...;TrustServerCertificate=yes"
python ask.py "Top 5 territories by revenue in 2013"
```

## Tests
`pytest -q` runs the guardrail tests: allowed queries pass, and deletes, updates, stacked statements, `SELECT INTO`, `EXEC` and blocked tables are rejected. No database or API key needed.
