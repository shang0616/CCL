# Optional recovery from the recorded S0 stdout. No source translation here.
param([Parameter(Mandatory)][string]$Out)
$ErrorActionPreference='Stop'
$root='990798D2296DF71A5CBF3B0AACA10D872AB0701FEB18A0127E6062DA2D4199EC'
$record=Get-Content "$PSScriptRoot\..\docs\evidence\forge\p04\execution.json" -Raw | ConvertFrom-Json
$bytes=[byte[]]$record.output
if([Convert]::ToHexString([Security.Cryptography.SHA256]::HashData($bytes)) -cne $root){throw 'Unexpected compiler image'}
$file=[IO.File]::Open([IO.Path]::GetFullPath($Out,$PWD.Path),[IO.FileMode]::CreateNew)
try {$file.Write($bytes,0,$bytes.Length)} finally {$file.Dispose()}
Write-Output "$root  $Out"
