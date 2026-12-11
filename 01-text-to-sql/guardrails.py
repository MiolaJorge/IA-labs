"""Checks a generated query before it ever reaches the database."""
import sqlglot
from sqlglot import exp

ALLOWED_SCHEMAS = {"sales", "production", "person"}
BLOCKED_TABLES = {"person.password", "person.emailaddress", "sales.creditcard", "person.personphone"}
MAX_ROWS = 200


class UnsafeQuery(ValueError):
    pass


def validate(sql: str) -> str:
    """Return a safe, row-limited T-SQL query or raise UnsafeQuery."""
    try:
        statements = sqlglot.parse(sql, read="tsql")
    except sqlglot.errors.ParseError as e:
        raise UnsafeQuery(f"Could not parse the query: {e}") from e

    if len(statements) != 1 or statements[0] is None:
        raise UnsafeQuery("Exactly one statement is allowed.")
    tree = statements[0]

    if not isinstance(tree, (exp.Select, exp.Union, exp.Intersect, exp.Except)):
        raise UnsafeQuery("Only SELECT queries are allowed.")

    forbidden = (exp.Insert, exp.Update, exp.Delete, exp.Merge, exp.Drop,
                 exp.Create, exp.Alter, exp.Command, exp.Into)
    for node in tree.walk():
        if isinstance(node, forbidden):
            raise UnsafeQuery(f"Forbidden operation: {type(node).__name__}.")

    ctes = {c.alias_or_name.lower() for c in tree.find_all(exp.CTE)}
    for table in tree.find_all(exp.Table):
        name = table.name.lower()
        if name in ctes:
            continue
        schema = (table.db or "").lower()
        if schema not in ALLOWED_SCHEMAS:
            raise UnsafeQuery(f"Table {table.sql('tsql')} is outside the allowed schemas.")
        if f"{schema}.{name}" in BLOCKED_TABLES:
            raise UnsafeQuery(f"Table {schema}.{name} holds personal data and is blocked.")

    # Cap the result size: wrap the query instead of trusting the model's TOP.
    inner = tree.sql(dialect="tsql")
    return f"SELECT TOP ({MAX_ROWS}) * FROM ({inner}) AS q"
