param([string]$Run)
. "$PSScriptRoot\support.ps1"
function Compile-Stage($name,$dir){
    Run-Image "$name-make" $prep $dir ([IO.File]::ReadAllText("$dir\make.ints"))
    if($name -eq 'live'){
        # prep already checks each write. Reconstruct the selection independently.
        $source=[IO.File]::ReadAllBytes("$dir\source")
        $pos=88;$slot=0
        foreach($i in 0..27){
            $h=4+3*$i
            $n=[int]$source[$h]+256*$source[$h+1]+65536*$source[$h+2]
            if($i -in 7,8,10,11,13){
                $dest=[char](97+$slot)
                $wanted=[byte[]]$source[$pos..($pos+$n-1)]
                Confirm-Condition ([Convert]::ToHexString($wanted) -ceq [Convert]::ToHexString([IO.File]::ReadAllBytes("$dir\$dest"))) "base $dest"
                $slot++
            }
            $pos+=$n
        }
        Confirm-Condition ($pos -eq $source.Length -and (Get-Identity "$dir\recipe") -ceq (Get-Identity "$dir\plan")) 'layout'
        foreach($j in 0..3){
            $dest=[char](102+$j)
            Confirm-Condition ((Get-Identity "$dir\add\00$j") -ceq (Get-Identity "$dir\$dest")) "extra $dest"
        }
        Remember-World prepared $dir
    }else{
        Run-Image "$name-check" $prep $dir ([IO.File]::ReadAllText("$dir\check.ints")) 0 $log.calls["$name-make"].stdout
    }
    Run-Image "$name-build" $cc $dir
    $log.images[$name]=Get-Identity "$dir\linked.exe"
    $expected=@($apiNames|ForEach-Object{"KERNEL32.dll/$_"})+'bcrypt.dll/BCryptGenRandom'
    Confirm-Condition ((@(Read-Imports "$dir\linked.exe") -join ',') -ceq ($expected -join ',')) "$name imports"
}
function Test-Decode($tag){
    $dir="$out\$tag"
    New-Folder "$dir\add"
    New-Folder "$dir\lib"
    [IO.File]::WriteAllBytes("$dir\head",$head)
    $mask=5
    $packet='packed/002'
    if($tag -eq 'literal'){
        $mask=0
        $packet='packed/006'
    }else{
        Copy-Input "$seed\work" $dir lib/000
        if($tag -eq 'swap'){Copy-Input "$seed\work" $dir lib/000 lib/002}
        elseif($tag -ne 'absent'){Copy-Input "$seed\work" $dir lib/002}
    }
    if($tag -eq 'denied'){$mask=1}
    $bytes=[Convert]::FromHexString($cold.final[$packet])
    if($tag -eq 'short'){$bytes=[byte[]]$bytes[0..($bytes.Length-2)]}
    [IO.File]::WriteAllBytes("$dir\packet",$bytes)
    if($tag -ne 'ungated'){[IO.File]::WriteAllText("$dir\gate","665 1 $mask $($full.Length) $high $low`n")}
    $ok=$tag -in 'replaced','literal'
    $exitCode=2;$reply=''
    if($ok){$exitCode=0}
    Remember-World "$tag-start" $dir
    try{Call-Lab $tag recover $dir '' $exitCode $reply}finally{Save-Slots $dir $tag}
    if($ok){
        Confirm-Condition ((Get-Identity "$dir\add\003") -ceq $expectedDigest) 'independent source identity'
    }else{Check-Set $log.states["$tag-start"] $log.states[$tag] 'rejected before write'}
}
Open-ProofPath $Run
try{
    Confirm-Condition ($used+8 -le $cap.limits.calls) 'remaining budget'
    $cold=Get-Content "$repo\v08\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $seed="$homeDir\target\proofpath\v08\cold"
    $cc="$seed\bin\ccl.exe";$prep="$seed\prep\linked.exe"
    Confirm-Condition ((Get-Identity $cc) -ceq $base.station['ccl.exe'] -and (Get-Identity $prep) -ceq $base.loader) 'tools'
    foreach($k in 'source','work/lib/000','work/lib/002'){
        Confirm-Condition ((Get-Identity "$seed\$k") -ceq $cold.files[$k]) 'known inputs'
    }
    $saved=Get-Content "$repo\v10\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Copy-Input "$homeDir\target\proofpath\v10\recover" "$out\recover" linked.exe
    $log.images.recover=$saved.images.recover
    $expectedDigest=Get-Identity "$homeDir\tally\main.cclng"
    $full=[IO.File]::ReadAllBytes("$homeDir\tally\main.cclng")
    $head=[byte[]]$full[0..($full.Length-380)]
    [long]$sum=0
    foreach($b in $full){$sum=(257*$sum+$b+2)%1000000007}
    $high=[int][math]::Floor($sum/100000);$low=$sum%100000
    foreach($test in 'literal','absent','swap','denied','short','ungated'){Test-Decode $test}
    # External qualification of exact compiler inputs, never an executable from a failed job.
    $live="$out\qualified"
    $candidate=$saved.replaced['add/003']
    Confirm-Condition ($candidate -ceq [Convert]::ToHexString($full) -and $expectedDigest -ceq '9FEE0C10B2E4089C84244B0C746D8918B6B09D4CD6311C8F8C091A97B14A5794') 'qualified bytes'
    New-Folder "$live\add"
    [IO.File]::WriteAllBytes("$live\add\003",[Convert]::FromHexString($candidate))
    Confirm-Condition ((Get-Identity "$live\add\003") -ceq $expectedDigest) 'recheck'
    Copy-Input $seed $live source
    Copy-Input tally $live live.plan recipe
    Copy-Input tally $live offset.cclng add/000
    Copy-Input pulse $live events.cclng add/001
    Copy-Input pulse $live loop.cclng add/002
    $sel="7`n8`n10`n11`n13`n28`n29`n30`n31`n"
    [IO.File]::WriteAllText("$live\make.ints","1`n"+$sel)
    [IO.File]::WriteAllText("$live\check.ints","0`n"+$sel)
    Remember-World live $live
    Compile-Stage live $live
    $prior=Get-Content docs/evidence/tally/v06/result.json -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition ($log.images.live -ceq $prior.images.live) 'same Tally image'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
