/*
Script name: <short name>
Author: <your name>
Contact: <your email address, a GitHub noreply address, or your GitHub handle>
Description: <what the script does, in one or two sentences>
Language: T-SQL
Supported versions: <for example SQL Server 2016 and later>
Tested on: <the versions you ran it on, or Not tested and why>
Safety label: <Read-only or Makes changes>
Changes made: <None, or a list such as update, dynamic SQL>
Required permissions: <the lowest permissions that work, for example VIEW SERVER STATE>
Dependencies: <None, or the features, tools or modules it needs>
Usage: <how to run it and which values to change>
Expected output: <the columns or messages it returns, with no real data>
Risks: <load, blocking, sensitive output, and anything that cannot be undone>
Original source: None
Original license: Not applicable
Last updated date: <YYYY-MM-DD>
*/

-- Template notes (delete when done).
-- Fill in every header field. The check fails while a <placeholder> remains.
-- Use names like myserver. Never put a password, key or real server name in a script.
-- Filter as early as you can so the script reads less data.

SET NOCOUNT ON;

SELECT
    r.session_id,
    r.blocking_session_id,
    r.wait_type,
    r.wait_time / 1000.0 AS wait_seconds
FROM sys.dm_exec_requests AS r
WHERE r.blocking_session_id <> 0
ORDER BY r.wait_time DESC;

/*
A script that makes changes must preview first and run only after the caller opts in.
Label it 'Makes changes', list what it changes, and use a pattern like this one.

DECLARE @Execute bit = 0;   -- 0 only prints the command, 1 runs it
DECLARE @Command nvarchar(max) = N'ALTER INDEX ALL ON dbo.MyTable REORGANIZE;';

PRINT @Command;
IF @Execute = 1
    EXEC sys.sp_executesql @Command;
*/
