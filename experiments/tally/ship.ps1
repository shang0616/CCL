param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\continuity.ps1"
function Write-Kit{
    Confirm-Condition ((Get-Identity $kit) -ceq $base.zip) 'base'
    $seed="$out\parent"
    [IO.Compression.ZipFile]::ExtractToDirectory($kit,$seed)
    $dir="$out\archive"
    foreach($k in 'station.exe','source','prep/a','prep/plan','work/w/000'){Copy-Input $seed $dir $k}
    foreach($kind in 'live','meter','view'){Write-Project $kind "$dir\$kind"}
    foreach($kind in 'save','restore'){New-ArchiveProject "$dir\$kind" $kind}
    foreach($k in 'bin','work/ask','work/end','work/bill','work/sample'){New-Folder "$dir\$k"}
    Set-Reading "$dir\work" 1 $first
    Set-Reading "$dir\work" 2 $other
    Set-Reading "$dir\work" 3 $second
    Copy-Input tally $dir 使用说明.txt
    [IO.File]::WriteAllText("$dir\open.txt",$start)
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
}
function Line-For($ticket,$op,$reading){
    return (Command-Key $ticket $op).Trim()+" "+$reading+"`n"
}
function Test-Cold($out){
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$out)
    Check-Set (Get-Inventory $out) $log.files 'extraction'
    Run-Image build "$out\station.exe" $out "1`n" 0 $sequence
    Run-Image verify "$out\station.exe" $out "0`n" 0 $sequence
    Check-Set (Get-Products "$out\bin") $base.station 'station'
    $cc="$out\bin\ccl.exe"
    Run-Image prep $cc "$out\prep"
    $prep="$out\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'loader'
    $priorBuild=Get-Content "$repo\v05\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($kind in 'live','meter','view','save','restore'){
        Compile-Lab $kind "$out\$kind"
        Confirm-Condition ($log.images[$kind] -ceq $priorBuild.images[$kind]) "cross build $kind"
    }
    $a="$out\work"
    Call-Lab init live $a ([IO.File]::ReadAllText("$out\open.txt"))
    Break-Owner $a interrupted "6`n" '^61 1 2 (\d+ ){8}9 1 1\n$'
    $ticket=$log.calls.interrupted.stdout
    $yes=Line-For $ticket 8 '1 2 3 4 5 17'
    $done=Line-For $ticket 9 '1 2 3 4 5 17'
    Call-Lab pending view $a "5`n"
    Affirm-Status pending 1 1 2
    Call-Lab noEffect live $a ("6`n"+$yes+$done) 0 ("2 6`n"*3)
    Check-Set $log.states.interrupted $log.states.noEffect 'no second reservation'
    Lose-Ack $a $ticket
    Call-Lab lookup meter $a "60 1`n" 0 "72 1 1 2 3 4 5 17`n"
    Call-Lab duplicate meter $a $ticket 0 $log.calls.lookup.stdout
    Check-Set $log.states.lost $log.states.duplicate 'no double debit'
    Call-Lab denied view $a ("6`n"+$yes+$done+"5`n0 9 1`n")
    Confirm-Condition ($log.calls.denied.stdout.StartsWith(("2 4`n"*3)+"62 2 1 7 2 ") -and $log.calls.denied.stdout.EndsWith("2 0 9 1 0 0 7 1 7 0 -1 0`n")) 'require approval'
    Check-Set $log.states.lost $log.states.denied 'view'
    Break-Owner $a approved $yes '^62 3 1 7 2 .+\n$'
    Call-Lab save save $a "1`n"
    $r="$out\restored"
    Copy-FromAnchor $a $r
    Call-Lab restore restore $r "2`n" 0 $log.calls.save.stdout
    Call-Lab verifyRestored save $r "0`n" 0 $log.calls.save.stdout
    Call-Lab preview view $r "5`n" 0 $log.calls.approved.stdout
    Call-Lab settle live $r ($done+$done+"0 9 1`n6`n")
    Confirm-Condition ($log.calls.settle.stdout.StartsWith("3 1 9 1 2 1 7 1 7 2 17 1`n3 6`n3 0 9 1 0 0 7 1 7 2 17 1`n61 2 3 ")) 'commit once'
    foreach($q in 2,3){
        $tag=if($q -eq 2){'settle'}else{'next2'}
        $ticket=$log.calls[$tag].stdout.TrimEnd().Split("`n")[-1]+"`n"
        $y=if($q -eq 2){'1 0 1 0 0 0'}else{'17 2 3 4 5 1'}
        Copy-Input $a $r ('sample/{0:d3}' -f ($q-1))
        Call-Lab "pay$q" meter $r $ticket 0 "71 $q $y`n"
        $tail=if($q -eq 2){"6`n"}else{$repair+"6`n5`n"}
        Call-Lab "next$q" live $r ((Line-For $ticket 8 $y)+(Line-For $ticket 9 $y)+$tail)
    }
    Check-Set (Get-Inventory "$r\w") $base.slots 'replayed seven events'
    Confirm-Condition ($log.calls.next3.stdout.Contains("7 10`n62 4 3 5 7 ")) 'idle'
    Save-Slots $r complete
    Call-Lab obsolete save $r "0`n" 2 ''
    Call-Lab occupied restore $r "2`n" 2 ''
    Check-Set $log.states.next3 $log.states.occupied 'occupied preserved'
}
Open-Tally $Run
try{
    $zip="$ev\CCL-Tally-1.zip"
    Write-Kit
    Test-Cold "$out\cold"
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
