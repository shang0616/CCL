# Optional distribution and recovery, external to the self rebuild.
param([Parameter(Mandatory)][string]$Out,[switch]$Handoff)
$ErrorActionPreference='Stop'
$root=(Resolve-Path "$PSScriptRoot\..\..").Path
$dir=(New-Item -ItemType Directory -Path $Out).FullName
if(Test-Path "$dir.zip"){throw 'zip exists'}
& "$root\forge\recover.ps1" -Out "$dir\forge.exe"
foreach($name in 'forge/compiler.cclng','forge/inspect.cclng','forge/join.cclng','forge/batch.cclng','forge/observe.cclng','forge/view.cclng',
 'forge/main.cut','forge/advance.cut','forge/rebuild.cmd','forge/使用说明.txt','forge/demo/open.ints','forge/demo/late.ints',
 'examples/relay/main.cclng','examples/relay/start.ints','examples/chuzhi/live.cclng','examples/chuzhi/desk.cclng','examples/sensebook/main.cclng'){
    [void][IO.Directory]::CreateDirectory([IO.Path]::GetDirectoryName("$dir\$name"))
    [IO.File]::Copy("$root\$name","$dir\$name")
}
if($Handoff){
    foreach($name in 'handoff.cclng','handoff.cmd','接续.txt'){
        [IO.File]::Copy("$root\forge\$name","$dir\forge\$name")
    }
}
[IO.Compression.ZipFile]::CreateFromDirectory($dir,"$dir.zip")
Get-FileHash "$dir.zip"
