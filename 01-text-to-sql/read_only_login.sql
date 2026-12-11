-- Defense in depth: even if a check is missed, this login cannot change anything.
USE master;
CREATE LOGIN ai_reader WITH PASSWORD = '<choose-a-strong-password>', CHECK_POLICY = ON;
USE AdventureWorks2022;
CREATE USER ai_reader FOR LOGIN ai_reader;
GRANT SELECT ON SCHEMA::Sales      TO ai_reader;
GRANT SELECT ON SCHEMA::Production TO ai_reader;
GRANT SELECT ON SCHEMA::Person     TO ai_reader;
DENY  SELECT ON Person.Password     TO ai_reader;
DENY  SELECT ON Person.EmailAddress TO ai_reader;
DENY  SELECT ON Person.PersonPhone  TO ai_reader;
DENY  SELECT ON Sales.CreditCard    TO ai_reader;
