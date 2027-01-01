/*
Script name: Blocked sessions
Author: Test Author
Contact: 12345+testauthor@users.noreply.github.com
Description: Lists sessions that are waiting on another session and shows how long they have waited.
Language: T-SQL
Supported versions: SQL Server 2016 and later
Tested on: SQL Server 2022
Safety label: Read-only
Changes made: None
Required permissions: VIEW SERVER STATE
Dependencies: None
Usage: Run it in any database. There is nothing to change before running it.
Expected output: One row per blocked session with the blocker, the wait type and the wait in seconds.
Risks: Low. It only reads a dynamic management view. The query text is not returned.
Original source: None
Original license: Not applicable
Last updated date: 2026-06-01
*/

-- A comment can mention DELETE, DROP TABLE or UPDATE without changing anything.
SET NOCOUNT ON;

SELECT
    r.session_id,
    r.blocking_session_id,
    r.wait_type,
    r.wait_time / 1000.0 AS wait_seconds,
    'Update complete' AS note
FROM sys.dm_exec_requests AS r
WHERE r.blocking_session_id <> 0
ORDER BY r.wait_time DESC;
