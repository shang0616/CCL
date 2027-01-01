# v04/edit used a reply offset on a bundle, corrupting a source byte.
# Independently address the intended position field via record boundaries.
param([Parameter(Mandatory)][string]$Run,[string]$Build='b01')
. "$PSScriptRoot\support.ps1"
Open-BatchLink $Run
try{
    Connect-Actors $Build
    $orig=Get-Content "$repo\v03\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($tag in 'position','representative','launch'){
        $key=if($tag -eq 'position'){'digits-0'}else{'digits-1'}
        $d="$out\$tag"
        foreach($f in 'order','bundle','reply'){Copy-Input "$homeDir\target\batchlink\v03\$key" $d $f}
        Check-Set (Get-Inventory $d) $orig.states[$key] 'base'
        $b=[IO.File]::ReadAllBytes("$d\bundle")
        $at=5
        $target=if($tag -eq 'position'){1}else{4}
        foreach($i in 0..($target-1)){
            $sz=$at+7+$b[$at+6]
            $at=$sz+2+[BitConverter]::ToUInt16($b,$sz)
        }
        Confirm-Condition ($b[$at] -eq $target) 'record'
        switch($tag){
            position {Confirm-Condition ($b[$at+2] -eq 1) 'old position';$b[$at+2]=2}
            representative {Confirm-Condition ($b[$at+4] -eq 0) 'old representative';$b[$at+4]=1}
            launch {Confirm-Condition ($b[$at+5] -eq 0) 'old action';$b[$at+5]=1}
        }
        [IO.File]::WriteAllBytes("$d\bundle",$b)
        Invoke-Actor check $tag $d $b[2] "754`n3`n-1`n"
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
