/*
Script name: <short name in plain words>
Author: <your name>
Contact: <your email address, a GitHub noreply address, or your GitHub handle>
Description: <what the script does, in one or two plain sentences>
Language: PostgreSQL SQL
Supported versions: <for example PostgreSQL 12 and later>
Tested on: <the versions you ran it on, or Not tested and why>
Safety label: <Read-only or Makes changes>
Changes made: <None, or a list such as update, dynamic SQL>
Required permissions: <the lowest permissions that work, for example the pg_monitor role>
Dependencies: <None, or the extensions, tools or settings it needs>
Usage: <how to run it, for example with psql, and which values to change>
Expected output: <the columns or messages it returns, described without real data>
Risks: <load, locking, sensitive output, and anything that cannot be undone>
Original source: None
Original license: Not applicable
Last updated date: <YYYY-MM-DD>
*/

-- Template notes, delete them when you are done.
-- Fill in every header field. The CI check fails while any <placeholder> is left.
-- Use placeholders such as myserver or mydatabase. Never put a password, key or real server name in a script.
-- Keep the SQL simple and filter as early as you can so the script reads as little data as possible.

SELECT
    pid,
    usename,
    state,
    wait_event_type,
    now() - query_start AS running_for
FROM pg_stat_activity
WHERE state <> 'idle'
  AND pid <> pg_backend_pid()
ORDER BY query_start;

/*
If the script makes changes, a preview comes first and nothing runs until the caller opts in.
Label it 'Makes changes', list what it changes, and use a pattern like this one with psql.

\set execute false

SELECT format('VACUUM %I.%I', schemaname, relname) AS command
FROM pg_stat_user_tables
WHERE n_dead_tup > 10000;

\if :execute
    VACUUM public.mytable;
\endif
*/
