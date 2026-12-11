# 04 · DBA on-call crew (CrewAI)

> Work in progress. My own DBA adaptation of ideas from DeepLearning.AI's *Multi AI Agent Systems with crewAI* course.

Three agents work one incident on SQL Server, in order:

| Agent | Does | Tools |
|---|---|---|
| Monitor | Finds the top problems: waits, blocking, expensive queries, missing backups | Fixed read-only diagnostic queries |
| Tuner | Reads execution plans and proposes one fix per problem, with the script | Plan reader |
| Reviewer | Rates the risk and writes a change ticket with a rollback script | None |

**No agent can change the database.** Tools only run predefined read-only queries through a read-only login; the crew's output is a Markdown change ticket a person approves.

## Run
```
pip install -r requirements.txt
export OPENAI_API_KEY=...
export SQL_CONN="DRIVER={ODBC Driver 18 for SQL Server};SERVER=localhost;DATABASE=AdventureWorks2022;UID=ai_reader;PWD=...;TrustServerCertificate=yes"
python crew.py AdventureWorks2022
```
Use the `ai_reader` login from lab 01 (`read_only_login.sql`) plus `GRANT VIEW SERVER STATE` for the DMVs.

## To do
- [ ] More diagnostics: missing indexes, fragmentation, file growth
- [ ] Validate `plan_handle` before use
- [ ] A workload script that creates a real problem to diagnose
- [ ] Example change ticket from a real run
