param([Parameter(Mandatory)][string]$Run,[string]$Ready='target/root/v01/ready')
. "$PSScriptRoot\common.ps1"
$receipt=Get-Content docs/evidence/root/v01/result.json -Raw|ConvertFrom-Json -AsHashtable
$root=Get-Content docs/evidence/root/b01/result.json -Raw|ConvertFrom-Json -AsHashtable
$prior=Get-ChildItem docs/evidence/root/*/result.json|ForEach-Object {
    Get-Content $_.FullName -Raw|ConvertFrom-Json -AsHashtable
}|Where-Object {$_.experiment -eq 'root.renew@1'}
Confirm-Condition ((($prior|ForEach-Object {$_.calls.Count}|Measure-Object -Sum).Sum+12 -le 24) -and (($prior|Measure-Object wall_ms -Sum).Sum -lt 30000)) 'maintenance budget'
Open-Root $Run 12
$log.experiment='root.renew@1'
function Get-Clip($path,$left,$right){
    $s=[IO.File]::ReadAllText("$homeDir\$path.cclng",$utf8)
    if($right){$s=$s.Substring(0,$s.IndexOf("`nfn $right(")+1)}
    if($left){$s=$s.Substring($s.IndexOf("`nfn $left(")+1)}
    return $s
}
try{
    $source="$out\original"
    $archive="$homeDir\docs\evidence\root\b01\CCL-Root-1.zip"
    Confirm-Condition ((Get-Identity $archive) -ceq $root.archive) 'root identity'
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,$source)
    $kit="$out\kit"
    $old="$kit\old"
    $candidate="$kit\new"
    foreach($p in $root.sources.Keys){
        if($p -notin 'base.exe','root/base.cclng'){Copy-Input $source $candidate $p}
        if($p -in 'base.exe','root/base.cclng','root/emit.cclng','native/port.cclng','native/make.cclng','forge/compiler.cclng','suite/target.cclng'){
            Copy-Input $source $old $p
        }
    }
    Copy-Input $homeDir $kit 'root/换代.txt' '换代.txt'
    Copy-Input $homeDir $candidate 'root/reuse.cclng' 'root/base.cclng'
    Copy-Input $homeDir $old 'root/reuse.cclng' 'suite/build.cclng'
    $emit=Get-Clip root/emit
    [IO.File]::WriteAllText("$old\root\lift.cclng",$emit+(Get-Clip root/renew),$utf8)
    $zip="$ev\CCL-Renew-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($kit,$zip)
    $log.archive=Get-Identity $zip
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,"$out\trial")
    $old="$out\trial\old";$candidate="$out\trial\new"
    $log.inputs=Get-Inventory "$out\trial"
    Invoke-Step $old compile base.exe
    Invoke-Step $old produce lift.exe
    $log.produced=Get-Inventory $old
    $log.new=Read-Slots "$old\start.exe" $false
    Confirm-Condition ($log.new.sha -cne $root.initial.sha) 'ineffective change'

    # Independent route: old pure CCL application compiled in the earlier cold build.
    $pure=(Resolve-Path -LiteralPath "$Ready\forge.exe").Path
    Confirm-Condition ((Get-Identity $pure) -ceq $receipt.complete['forge.exe']) 'prior Forge'
    $prefix=(Get-Clip forge/compiler '' finish)+(Get-Clip forge/compiler output main)+(Get-Clip native/port '' assemble)
    $cross=$prefix+$emit+(Get-Clip suite/prime).Replace('kitimage(a,n,mut w)','stem(a,n,mut w,false)')
    $body=$prefix+(Get-Clip native/make '' compose)+$emit+(Get-Clip root/reuse)
    $gen=Invoke-Native $pure $out translate $utf8.GetBytes($cross) binary
    Confirm-Condition ((Get-Digest $gen) -ceq $root.mid.sha) 'emitter identity'
    [IO.File]::WriteAllBytes("$out\ref.exe",$gen)
    $check=Invoke-Native "$out\ref.exe" $out reference $utf8.GetBytes($body) binary
    Confirm-Condition ([Linq.Enumerable]::SequenceEqual[byte]($check,[IO.File]::ReadAllBytes("$old\start.exe"))) 'reference mismatch'
    Copy-Input $old $ev 'start.exe' 'new.bin'
    foreach($tag in 'old-on-new','new-on-old'){
        $dir="$out\$tag"
        $from=if($tag -eq 'old-on-new'){$candidate}else{$source}
        foreach($p in $root.sources.Keys){if($p -ne 'base.exe'){Copy-Input $from $dir $p}}
        if($tag -eq 'old-on-new'){Copy-Input $source $dir base.exe}else{Copy-Input $old $dir start.exe base.exe}
        Invoke-Step $dir $tag base.exe @(2)
        $log[$tag]=Get-Inventory $dir
        Confirm-Condition ($log[$tag].Count -eq $root.sources.Count) 'partial output'
    }
    Copy-Input $old $candidate 'start.exe' 'base.exe'
    foreach($x in 'base','lift','start','build'){Invoke-Step $candidate $x "$x.exe"}
    $log.final=Get-Inventory $candidate
    $expect=[ordered]@{};foreach($key in $receipt.complete.Keys){$expect[$key]=$receipt.complete[$key]}
    $expect['root/base.cclng']=Get-Identity "$homeDir\root\reuse.cclng"
    foreach($exe in 'base.exe','mirror.exe'){$expect[$exe]=$log.new.sha}
    foreach($p in $expect.Keys){Confirm-Condition ($expect[$p] -ceq $log.final[$p]) "unexpected $p"}
    Confirm-Condition ($log.final.Count -eq $expect.Count) 'extra files'
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
