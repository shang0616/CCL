# Counterfactual copies only. Never launch any archived or modified sample.
param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Custody $Run
try{
    Connect-Custody b02
    Open-Materials
    $origin=Get-Content "$repo\v03\result.json" -Raw|ConvertFrom-Json -AsHashtable
    foreach($tag in 'single','uniform','shared','swapped','duplicate','held','synthetic','changed','coherent'){
        $mode=[int]($tag -notin 'single','uniform','swapped')
        $key="digits-$mode"
        $d="$out\$tag"
        $epoch=31+$mode
        New-Scope $d digits $mode $epoch
        if($tag -eq 'synthetic'){
            # The old output tape can satisfy all checks without an execution here.
            foreach($i in 0..3){
                $slot='{0:d3}' -f $i
                $old=[IO.File]::ReadAllBytes("$out\owner\digits\reply\item\$slot")
                [IO.File]::WriteAllBytes("$d\start\$slot",[byte[]]($epoch,$i))
                [IO.File]::WriteAllBytes("$d\done\$slot",[byte[]](@($epoch,$i,0)+$old))
            }
        }else{
            $orig="$homeDir\target\custody\v03\$key"
            Check-Set (Get-Inventory $orig) $origin.states["$key-end"] 'original'
            foreach($f in Get-ChildItem "$orig\start" -File){
                Copy-Input "$orig\start" "$d\start" $f.Name
                if($tag -eq 'held' -and $f.Name -eq '001'){continue}
                $row=[IO.File]::ReadAllBytes("$orig\done\$($f.Name)")
                if(($tag -in 'single','shared','changed','coherent' -and $f.Name -eq '000') -or
                    ($tag -eq 'uniform' -and ([int]$f.Name%4) -eq 0)){$row[3]=57}
                if($tag -eq 'swapped' -and $f.Name -eq '000'){$row=[IO.File]::ReadAllBytes("$orig\done\004")}
                [IO.File]::WriteAllBytes("$d\done\$($f.Name)",$row)
            }
            if($tag -eq 'duplicate'){[IO.File]::WriteAllBytes("$d\start\004",[byte[]](32,4))}
            if($tag -in 'changed','coherent'){
                # Corrupt an assertion shared by the candidate and the source list.
                # Never change an executable. Change 100 to 900 in base sources.
                $b=[IO.File]::ReadAllBytes("$d\bundle")
                $at=5
                foreach($i in 0..23){
                    $n=$b[$at+6]
                    if($i -eq 0 -or ($tag -eq 'coherent' -and $i%4 -eq 0)){
                        $slot='{0:d3}' -f $i
                        $src=[IO.File]::ReadAllBytes("$d\src\$slot")
                        $off=[Text.Encoding]::ASCII.GetString($src).IndexOf('100*')
                        Confirm-Condition ($off -gt 0 -and $b[$at+7+$off] -eq 49) 'edit site'
                        $src[$off]=57
                        $b[$at+7+$off]=57
                        [IO.File]::WriteAllBytes("$d\src\$slot",$src)
                    }
                    $at+=7+$n
                    $at+=2+[BitConverter]::ToUInt16($b,$at)
                }
                [IO.File]::WriteAllBytes("$d\bundle",$b)
            }
        }
        Invoke-Gate $tag $d $epoch
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
