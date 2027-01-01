/*
Script name: Active queries
Author: Test Author
Contact: testauthor@users.noreply.github.com
Description: Lists the queries that are running now, longest first, without the current session.
Language: PostgreSQL SQL
Supported versions: PostgreSQL 12 and later
Tested on: PostgreSQL 16
Safety label: Read-only
Changes made: None
Required permissions: The pg_monitor role to see other users' queries
Dependencies: None
Usage: Run it with psql in any database. There is nothing to change before running it.
Expected output: One row per active session with the user, state, wait event and how long it has run.
Risks: Low. It only reads pg_stat_activity. Query text is not returned.
Original source: None
Original license: Not applicable
Last updated date: 2026-06-01
*/

-- The words DELETE and DROP in a comment do not count.
SELECT
    pid,
    usename,
    state,
    wait_event_type,
    now() - query_start AS running_for,
    $note$ text between dollar signs is only a string here $note$ AS note
FROM pg_stat_activity
WHERE state <> 'idle'
  AND pid <> pg_backend_pid()
ORDER BY query_start;
