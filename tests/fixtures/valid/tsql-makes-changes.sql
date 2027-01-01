/*
Script name: Update statistics preview
Author: Test Author
Contact: @testauthor
Description: Builds an UPDATE STATISTICS command for one table and runs it only when the caller sets the execute switch.
Language: T-SQL
Supported versions: SQL Server 2016 and later
Tested on: SQL Server 2022
Safety label: Makes changes
Changes made: update, dynamic SQL
Required permissions: ALTER on the table
Dependencies: None
Usage: Set the table name, then run it. It only prints the command until the execute switch is set to 1.
Expected output: The command that was built, and a message when it runs.
Risks: Updating statistics can invalidate cached plans. Run it outside busy hours.
Original source: None
Original license: Not applicable
Last updated date: 2026-06-01
*/

SET NOCOUNT ON;

DECLARE @Execute bit = 0;
DECLARE @Table sysname = N'sys.objects';
DECLARE @Command nvarchar(max) = N'UPDATE STATISTICS ' + @Table + N';';

PRINT @Command;

IF @Execute = 1
    EXEC sys.sp_executesql @Command;
