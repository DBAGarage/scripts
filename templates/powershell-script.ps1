<#
Script name: <short name>
Author: <your name>
Contact: <your email address, a GitHub noreply address, or your GitHub handle>
Description: <what the script does, in one or two sentences>
Language: PowerShell
Supported versions: <for example SQL Server 2016 and later, or PostgreSQL 12 and later>
Tested on: <the versions you ran it on, or Not tested and why>
Safety label: <Read-only or Makes changes>
Changes made: <None, or a list such as update, configuration>
Required permissions: <the lowest permissions that work on the database and on the machine>
Dependencies: <None, or the modules, tools or features it needs, for example dbatools>
Usage: <how to run it, for example .\script.ps1 -SqlInstance myserver>
Expected output: <the objects or messages it returns, with no real data>
Risks: <load, sensitive output, and anything that cannot be undone>
Original source: None
Original license: Not applicable
Last updated date: <YYYY-MM-DD>
#>

#Requires -Version 5.1

# Template notes (delete when done).
# Fill in every header field. The check fails while a <placeholder> remains.
# Use names like myserver. Never put a password, key or real server name in a script.
# Use Windows authentication or take a credential object as a parameter. Never type a password here.

[CmdletBinding()]
param(
    [Parameter(Mandatory)]
    [string] $SqlInstance
)

Get-DbaLastBackup -SqlInstance $SqlInstance |
    Select-Object SqlInstance, Database, LastFullBackup, LastDiffBackup, LastLogBackup

<#
A script that makes changes must support -WhatIf so the caller can preview first.
Label it 'Makes changes', list what it changes, and use [CmdletBinding(SupportsShouldProcess)]
with a check like this one around each change.

if ($PSCmdlet.ShouldProcess($SqlInstance, 'Describe the change')) {
    # the change goes here
}
#>
