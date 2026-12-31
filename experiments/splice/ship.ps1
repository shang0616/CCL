param([string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
Open-Splice $Run
try{
    Confirm-Condition ((Get-Identity $kit) -ceq $base.zip) 'parent'
    $seed="$out\parent"
    [IO.Compression.ZipFile]::ExtractToDirectory($kit,$seed)
    $dir="$out\archive"
    foreach($k in 'station.exe','prep/a','prep/plan'){Copy-Input $seed $dir $k}
    New-Folder "$dir\bin"
    Write-Project issue $dir
    Copy-Input tally $dir offset.cclng unit/000
    Copy-Input pulse $dir events.cclng unit/001
    Copy-Input pulse $dir loop.cclng unit/002
    [IO.File]::WriteAllBytes("$dir\unit\003",(Read-Old))
    [IO.File]::WriteAllBytes("$dir\order",(Get-Route 1 19))
    [IO.File]::WriteAllBytes("$dir\proof",(Get-Approval 1))
    $trial=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    [IO.File]::WriteAllBytes("$dir\delta",[Convert]::FromBase64String($trial.deltas.author))
    foreach($pair in @(@('inspect',0),@('issue',1),@('verify',4))){
        [IO.File]::WriteAllText("$dir\$($pair[0]).ints",(Wire 1 $pair[1]))
    }
    Copy-Input splice $dir 使用说明.txt
    $zip="$ev\CCL-Splice-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
    $cold="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$cold)
    Check-Set (Get-Inventory $cold) $log.files 'extraction'
    Run-Image build "$cold\station.exe" $cold "1`n" 0 $sequence
    Run-Image verify "$cold\station.exe" $cold "0`n" 0 $sequence
    Check-Set (Get-Products "$cold\bin") $base.station 'station'
    $cc="$cold\bin\ccl.exe"
    Run-Image prep $cc "$cold\prep"
    $prep="$cold\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'loader'
    Compile-Role issue $cold
    Confirm-Condition ($log.images.issue -ceq $trial.images.issue) 'cold compiler'
    foreach($op in 'inspect','issue','verify'){
        Remember-World "$op-before" $cold
        Run-Image "cold-$op" "$cold\linked.exe" $cold ([IO.File]::ReadAllText("$cold\$op.ints")) 0 $trial.calls["$($op)1"].stdout
        Remember-World $op $cold
    }
    $log.product=Get-Identity "$cold\built"
    Confirm-Condition ($log.product -ceq $target.images.live) 'cold product'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
