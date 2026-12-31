param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
Open-Triage $Run
try{
    Use-Triage $Build
    Read-Materials
    $cc="$seed\bin\ccl.exe"
    Confirm-Condition ((Get-Identity $cc) -ceq $base.station['ccl.exe']) 'stock'
    $tally=Get-Content docs/evidence/tally/v06/result.json -Raw|ConvertFrom-Json -AsHashtable
    $expected=$tally.images.live,$tally.images.meter,$base.dialog
    $gold=@{}
    $log.gold=@()
    foreach($j in 0..2){
        $d="$out\stock$j"
        New-Folder $d
        $i=0
        foreach($u in $ids[$j]){
            [IO.File]::WriteAllBytes("$d\$([char](97+$i))",$units[$u])
            $i++
        }
        Copy-Input $homeDir $d "$($plans[$j]).plan" plan
        Remember-World "stock$j-before" $d
        Run-Image "stock$j" $cc $d
        Remember-World "stock$j" $d
        $gold[$j]=[IO.File]::ReadAllBytes("$d\linked.exe")
        $log.gold+=@([Convert]::ToBase64String($gold[$j]))
        Confirm-Condition ((Get-Digest $gold[$j]) -ceq $expected[$j]) 'prior compiler result'
    }
    New-Folder "$out\original"
    Set-World "$out\original" -1
    Invoke-Set original build "$out\original" @(3)
    $numbers=$log.calls['original-3'].stdout.Trim().Split("`n")
    Confirm-Condition ($numbers.Count -eq 108 -and $numbers[5] -eq '0' -and $numbers[39] -eq '0' -and $numbers[73] -eq '0' -and $numbers[106] -eq '-1') 'clean comparison'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
