param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
# Enumerate all singleton exclusions before compound and fresh cases.
# Distinct-looking alternatives on the fork share root 7 at the target.
function Set-Panel($dir,$name){
    New-View $dir
    if($name -eq 'fork'){
        $body='37 1 8 0 1 0 0 1 2 1 1 2 1 0 2 0 3 0 3 3 4 1 4 4 3 0 5 2 6 2 2 4 6 2 6 6 7 0 7 0 1 0 3 1 1 0 2 3 6 9 1'
        $pair='0 7'
    }else{
        $pieces=@('37 1 24')
        foreach($i in 0..22){$pieces+="$i $($i+1) 1 $($i%8)"}
        foreach($i in 0..21){$pieces+="$i $($i+2) 2 $(($i+3)%8)"}
        foreach($i in 1..11){$pieces+="$i $($i-1) 0 $(($i+5)%8)"}
        $body=$pieces -join ' '
        $pair='0 23'
    }
    $masks=0,1,2,4,8,16,32,64,128,129,255,0
    for($i=0;$i -lt 12;$i++){
        $data=$body
        if($i -eq 11){$data+=" 0 7 0 1"}
        if($name -eq 'chain' -and $i -eq 11){$data=$body.Replace('0 1 1 0','0 1 0 0')}
        Epoch $dir $i ([int]($i -in 0,11)) $masks[$i] $data '1 1 1 1' 1 $pair
    }
}
Open-ProofPath $Run
try{
    Use-ProofPath $Build
    foreach($name in 'fork','chain'){
        $expected=''
        foreach($mode in 1..4){
            $label="$name$mode"
            $dir="$out\$label"
            Set-Panel $dir $name
            Run-Series $label $dir (Request-Lines $mode 12)
            $rows=$log.calls["$label-judge"].stdout.TrimEnd().Split("`n")
            $answers=($rows|ForEach-Object {$_.Split(' ')[5]}) -join ','
            if($mode -eq 1){$expected=$answers}
            Confirm-Condition ($rows.Count -eq 12 -and $answers -ceq $expected) "$label answers"
            if($name -eq 'fork'){
                Confirm-Condition ($rows[8].Split(' ')[5] -eq '-1') 'shared root'
            }
        }
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
