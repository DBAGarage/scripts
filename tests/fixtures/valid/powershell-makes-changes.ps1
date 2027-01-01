<#
Script name: Stop one SQL Server Agent job
Author: Test Author
Contact: @testauthor
Description: Stops a running SQL Server Agent job by name. It supports -WhatIf so the caller can preview it first.
Language: PowerShell
Supported versions: SQL Server 2016 and later
Tested on: Not tested, the author has no test instance
Safety label: Makes changes
Changes made: other (stops a SQL Server Agent job)
Required permissions: The sysadmin role, or ownership of the job
Dependencies: The dbatools PowerShell module
Usage: .\stop-agent-job.ps1 -SqlInstance myserver -Job MyJob -WhatIf
Expected output: A message that says whether the job was stopped.
Risks: Stopping a job can leave its work half done. Check what the job does before you stop it.
Original source: None
Original license: Not applicable
Last updated date: 2026-06-01
#>

#Requires -Version 5.1

[CmdletBinding(SupportsShouldProcess)]
param(
    [Parameter(Mandatory)]
    [string] $SqlInstance,

    [Parameter(Mandatory)]
    [string] $Job
)

if ($PSCmdlet.ShouldProcess($SqlInstance, "Stop job $Job")) {
    Stop-DbaAgentJob -SqlInstance $SqlInstance -Job $Job
}
