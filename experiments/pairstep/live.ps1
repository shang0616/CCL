param([Parameter(Mandatory)][string]$Run,[string]$Build='b01')
. "$PSScriptRoot\support.ps1"
Open-PairStep $Run
try{
    Get-Owner $Build
    $prior=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition ($prior.ok -and $prior.owner -ceq $Build) 'preflight'
    Check-Set $prior.images $log.images 'stationary builds'
    # The owner names each fixed process, never the verifier or a proposal.
    function Send-Case($key,$tag,$request){
        $image="$owner\$key\linked.exe"
        Confirm-Condition ($key -cin 'roots','swap','loss','recent','stale','other','observer' -and
            (Get-Identity $image) -ceq $prior.images[$key]) 'not on roster'
        $d="$out\$tag"
        New-Folder $d
        Run-Image $tag $image $d $request
        Confirm-Condition ((Get-Inventory $d).Count -eq 0) 'effects'
    }
    foreach($key in 'roots','other','swap','loss','recent','stale','observer'){
        Send-Case $key $key "0`n"
    }
    foreach($spec in 'mirror roots swap','forget roots loss','short recent stale'){
        $tag,$a,$b=$spec.Split(' ')
        $r=[int[]]$prior.calls[$tag].stdout.TrimEnd().Split("`n")
        Confirm-Condition ($r[0] -eq 771) 'gate'
        $at=7
        $last=''
        foreach($kind in 'state','answer'){
            $count=$r[$at++]
            Confirm-Condition ($count -ge 0 -and $count -le 255) 'limit'
            if(!$count){continue}
            $request="1`n"
            for($j=0;$j -lt $count;$j++){
                $e=$r[$at++]
                Confirm-Condition ($e -ge 0 -and $e -lt 8) 'event'
                $request+="$e`n"
            }
            if($request -ceq $last){continue}
            Send-Case $a "$tag-$kind-a" $request
            Send-Case $b "$tag-$kind-b" $request
            $last=$request
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
