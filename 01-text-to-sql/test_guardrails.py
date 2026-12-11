import pytest
from guardrails import UnsafeQuery, validate

OK = [
    "SELECT TOP 5 p.Name, SUM(d.OrderQty) AS qty FROM Sales.SalesOrderDetail d JOIN Production.Product p ON p.ProductID = d.ProductID GROUP BY p.Name ORDER BY qty DESC",
    "WITH t AS (SELECT CustomerID, SUM(TotalDue) AS r FROM Sales.SalesOrderHeader GROUP BY CustomerID) SELECT * FROM t",
]
BAD = [
    "DELETE FROM Sales.Customer",
    "SELECT * FROM Sales.Customer; DROP TABLE Sales.Customer",
    "UPDATE Production.Product SET ListPrice = 0",
    "SELECT * INTO dbo.copy FROM Sales.Customer",
    "SELECT * FROM Person.Password",
    "SELECT * FROM dbo.ErrorLog",
    "EXEC xp_cmdshell 'dir'",
]

@pytest.mark.parametrize("sql", OK)
def test_allowed(sql):
    assert validate(sql).startswith("SELECT TOP (200)")

@pytest.mark.parametrize("sql", BAD)
def test_blocked(sql):
    with pytest.raises(UnsafeQuery):
        validate(sql)
