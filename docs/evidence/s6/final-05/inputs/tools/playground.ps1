param([Parameter(ValueFromRemainingArguments=$true)][string[]]$EntryArguments)
$ErrorActionPreference = 'Stop'
$python = Get-Command python.exe -ErrorAction Stop
& $python.Source (Join-Path $PSScriptRoot 'launch_playground.py') @EntryArguments
exit $LASTEXITCODE
