<#
Script name: Last backup
Author: Test Author
Contact: @testauthor
Description: Shows the most recent full, differential and log backup for each database on an instance.
Language: PowerShell
Supported versions: SQL Server 2016 and later
Tested on: SQL Server 2022
Safety label: Read-only
Changes made: None
Required permissions: VIEW ANY DATABASE and read access to msdb
Dependencies: The dbatools PowerShell module
Usage: .\last-backup.ps1 -SqlInstance myserver
Expected output: One object per database with the time of each backup type.
Risks: Low. It only reads backup history from msdb.
Original source: None
Original license: Not applicable
Last updated date: 2026-06-01
#>

#Requires -Version 5.1

[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $SqlInstance
)

Get-DbaLastBackup -SqlInstance $SqlInstance |
    Select-Object SqlInstance, Database, LastFullBackup, LastDiffBackup, LastLogBackup
