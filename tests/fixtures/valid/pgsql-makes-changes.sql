/*
Script name: Vacuum one table
Author: Test Author
Contact: @testauthor
Description: Runs VACUUM on one table, but only when the execute switch in psql is set to true.
Language: PostgreSQL SQL
Supported versions: PostgreSQL 12 and later
Tested on: PostgreSQL 16
Safety label: Makes changes
Changes made: maintenance
Required permissions: Owner of the table, or the pg_maintain role on PostgreSQL 17 and later
Dependencies: psql, because it uses \if and \set
Usage: Run it with psql. Add -v execute=true to run the command. Without it the script only prints what it would do.
Expected output: The command text, and a VACUUM message when it runs.
Risks: VACUUM takes a light lock and uses disk reads. Run it outside busy hours.
Original source: None
Original license: Not applicable
Last updated date: 2026-06-01
*/

\if :{?execute}
\else
    \set execute false
\endif

SELECT 'VACUUM public.mytable' AS command;

\if :execute
    VACUUM public.mytable;
\endif
