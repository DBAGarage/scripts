-- This script has no header, so the checker should reject it.
SELECT name
FROM sys.databases
WHERE database_id > 4;
