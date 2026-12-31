param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
Open-Splice $Run
try{
    Use-Stage $Build
    $trial=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $effects=Get-Content "$repo\v02\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $src=Source-Bytes 1
    $text=$utf8.GetString($src)
    $log.deltas=[ordered]@{}
    $double=Make-Delta ambiguous $src ($utf8.GetBytes($text+"fn review():`n    print(1)`n")) 31 2
    $moved=Make-Delta moved $src ($utf8.GetBytes($text.Replace('fn review(', "# note`nfn review("))) 31 2
    $tail=[Convert]::FromBase64String($effects.deltas.limitEdit)
    $none=[byte[]]@(83,68,49,2,3,31,0)
    $cases='missing','stale','denied','noDelta','mixed','wrongProof','short','duplicate','shift','alias','reserved','overlap','refuse','corrupt','nonwriter','bothWrong','late'
    foreach($case in $cases){
        $d="$out\$case"
        $op=1;$status=0;$exitCode=0;$who=''
        $job=2
        $order=Get-Route $job
        $order[4]=2;$order[5]=3
        $delta=$tail.Clone()
        $auth=[Convert]::FromBase64String($effects.limit)
        $original=$src.Clone()
        switch($case){
            missing {$status=1}
            stale {$order[6]=8;$status=2}
            denied {$op=2;$order[7]=27;$status=3}
            noDelta {$status=4}
            mixed {$delta=[Convert]::FromBase64String($trial.deltas.author);$status=13}
            wrongProof {$auth[5]=30;$status=13}
            short {$delta=[byte[]]$delta[0..($delta.Length-2)];$exitCode=2}
            duplicate {$delta=$double;$auth=$null;$op=2;$exitCode=2}
            shift {$delta=$moved;$auth=$null;$op=2;$status=7}
            alias {$order[11]=31;$exitCode=2}
            reserved {$auth=$none;$status=6}
            overlap {$auth=[byte[]](@(83,68,49,2,3,31,2)+$auth[7..($auth.Length-1)]+$auth[7..($auth.Length-1)]);$exitCode=2}
            refuse {$auth=$none;$op=2;$status=6}
            corrupt {[IO.File]::WriteAllBytes("$d.tmp",[byte[]]@(1,2,3));$status=8}
            nonwriter {$who='reader';$exitCode=9}
            bothWrong {
                # The trusted parent now contains an unrelated, wrong line
                # outside the approved edit, inherited by both reconstructions.
                $original=$utf8.GetBytes($text.Replace('if count!=16','if count!=15'))
                Confirm-Condition ((Get-Digest $original) -cne (Get-Digest $src)) 'intentional fault'
                $status=11
            }
            late {$auth=$null;$op=2;$status=6}
        }
        if($case -eq 'missing'){
            New-Folder "$d\unit"
            Copy-Input $seed $d source
        }else{
            Set-Inputs $d $job $original
            [IO.File]::WriteAllBytes("$d\order",$order)
        }
        if($case -ne 'noDelta'){[IO.File]::WriteAllBytes("$d\delta",$delta)}
        if($null -ne $auth){[IO.File]::WriteAllBytes("$d\proof",$auth)}
        if($case -eq 'corrupt'){Copy-Input $out $d 'corrupt.tmp' built}
        if($case -eq 'late'){
            Step-Job $d temporary 2 2 11 -parentRev 2
            [IO.File]::WriteAllBytes("$d\proof",$none)
        }
        Step-Job $d $case $job $op $status 9 $exitCode $who 2
        if($case -eq 'bothWrong'){
            Confirm-Condition ((Get-Identity "$d\built") -ceq $target.images.meter) 'unchanged PE'
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
