# Prepare a fresh reproduction folder. Never remove historical evidence, run images or send requests.
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=New-Item -ItemType Directory -Path "$root\target\prism-replay"
$files=@(
    'prism/probe.cclng','prism/probe.plan','duet/end.cclng','pulse/events.cclng',
    'experiments/prism/contract.json','experiments/prism/run.ps1','experiments/prism/world.py',
    'experiments/prism/counter.py','experiments/prism/counter.ps1','station/units.json',
    'experiments/tally/support.ps1','experiments/tally/contract.json',
    'experiments/pulse/support.ps1','experiments/pulse/contract.json',
    'experiments/station/support.ps1','experiments/station/contract.json',
    'experiments/suite/support.ps1','experiments/direct/audit.ps1',
    'docs/evidence/direct/v01/result.json','docs/evidence/turn/t03/result.json',
    'docs/evidence/bindkit/v05/result.json','docs/evidence/forge/a02/result.json',
    'docs/evidence/station/v05/result.json','docs/evidence/pulse/v06/result.json',
    'docs/evidence/pulse/v06/CCL-Pulse-1.zip'
)
foreach($name in $files){
    $dest=Join-Path $dir.FullName $name
    [void][IO.Directory]::CreateDirectory((Split-Path $dest))
    [IO.File]::Copy((Join-Path $root $name),$dest)
}
$dir.FullName
