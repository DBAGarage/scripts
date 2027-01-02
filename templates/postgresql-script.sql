/*
Script name: <short name>
Author: <your name>
Contact: <your email address, a GitHub noreply address, or your GitHub handle>
Description: <what the script does, in one or two sentences>
Language: PostgreSQL SQL
Supported versions: <for example PostgreSQL 12 and later>
Tested on: <the versions you ran it on, or Not tested and why>
Safety label: <Read-only or Makes changes>
Changes made: <None, or a list such as update, dynamic SQL>
Required permissions: <the lowest permissions that work, for example the pg_monitor role>
Dependencies: <None, or the extensions, tools or settings it needs>
Usage: <how to run it, for example with psql, and which values to change>
Expected output: <the columns or messages it returns, with no real data>
Risks: <load, locking, sensitive output, and anything that cannot be undone>
Original source: None
Original license: Not applicable
Last updated date: <YYYY-MM-DD>
*/

-- Template notes (delete when done).
-- Fill in every header field. The check fails while a <placeholder> remains.
-- Use names like myserver. Never put a password, key or real server name in a script.
-- Filter as early as you can so the script reads less data.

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
A script that makes changes must preview first and run only after the caller opts in.
Label it 'Makes changes', list what it changes, and use a pattern like this one with psql.
The caller runs it with: psql -v execute=true -f script.sql (psql 13 or later).

\if :{?execute}
\else
    \set execute false
\endif

SELECT format('VACUUM %I.%I', schemaname, relname) AS command
FROM pg_stat_user_tables
WHERE n_dead_tup > 10000;

\if :execute
    VACUUM public.mytable;
\endif
*/
