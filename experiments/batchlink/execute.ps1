# The owner, never the candidate, admits processes. The entire batch must
# match the pre-existing closed fixtures before any child is started.
param([Parameter(Mandatory)][string]$Run,[string]$From='v01')
. "$PSScriptRoot\support.ps1"
Open-BatchLink $Run
try{
    Get-Templates
    Confirm-Condition ($From -cmatch '^v\d\d$') 'draft'
    $made=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $made.ok 'draft failed'
    $jobs=[ordered]@{}
    $epoch=30
    foreach($family in 'digits','sum'){
        foreach($mode in 0,1){
            $epoch++
            $key="$family-$mode"
            $fromDir="$homeDir\target\batchlink\$From\$key"
            $d="$out\$key"
            foreach($file in 'order','bundle'){Copy-Input $fromDir $d $file}
            Check-Set (Get-Inventory $d) $made.states["$key-after"] 'handoff'
            $b=[IO.File]::ReadAllBytes("$d\bundle")
            $header=[byte[]](75,1,$epoch,$mode,1)
            Confirm-Condition ([Linq.Enumerable]::SequenceEqual[byte]($header,[byte[]]$b[0..4])) 'permit'
            $ticket=[byte[]]($header+[IO.File]::ReadAllBytes("$out\prior\$family\sample"))
            Confirm-Condition ((Get-Identity "$d\order") -ceq (Get-Digest $ticket)) 'wrong source'
            $at=5
            $jobs[$key]=@()
            $allowed=@{}
            foreach($i in 0..23){
                $slot='{0:d3}' -f $i
                $start=$at
                $rep=[int]$b[$at+4]
                $launch=[int]$b[$at+5]
                $n=[int]$b[$at+6]
                Confirm-Condition ($b[$at] -eq $i -and $b[$at+1] -eq ($i%4) -and $rep -le $i -and $launch -le 1) 'control'
                $at+=7
                $source=[IO.File]::ReadAllBytes("$out\prior\$family\units\$slot\a")
                Confirm-Condition ([Linq.Enumerable]::SequenceEqual[byte]($source,[byte[]]$b[$at..($at+$n-1)])) 'source'
                $at+=$n
                $m=[BitConverter]::ToUInt16($b,$at)
                $at+=2
                $ref=[IO.File]::ReadAllBytes("$out\prior\$family\binary\item\$slot")
                if($launch){
                    Confirm-Condition ($m -gt 0 -and $at+$m -le $b.Length) 'span'
                    $pe=[byte[]]$b[$at..($at+$m-1)]
                    Confirm-Condition ([Linq.Enumerable]::SequenceEqual[byte]($ref,$pe)) 'not approved'
                    $allowed[$i]=$pe
                    $at+=$m
                    $jobs[$key]+=@{slot=$slot;pe=$pe;record=[byte[]]$b[$start..($at-1)]}
                }else{
                    Confirm-Condition ($mode -eq 1 -and $m -eq 0 -and $allowed.ContainsKey($rep) -and
                        [Linq.Enumerable]::SequenceEqual[byte]($ref,[byte[]]$allowed[$rep])) 'not reusable'
                }
            }
            Confirm-Condition ($at -eq $b.Length) 'end'
        }
    }
    foreach($key in $jobs.Keys){
        $d="$out\$key"
        $stream=[IO.MemoryStream]::new()
        try{
            $stream.Write([IO.File]::ReadAllBytes("$d\order"),0,5)
            foreach($job in $jobs[$key]){
                $tag="$key-$($job.slot)"
                $work="$out\run\$tag"
                New-Folder $work
                [IO.File]::WriteAllBytes("$work\linked.exe",$job.pe)
                Confirm-Condition ((Get-Identity "$work\linked.exe") -ceq (Get-Digest $job.pe)) 'changed image'
                Run-Image $tag "$work\linked.exe" $work
                $call=$log.calls[$tag]
                Confirm-Condition ($call.stdout -cmatch '\A(0|[1-9][0-9]{0,8})\n\z') 'unsigned line'
                $stream.Write($job.record,0,$job.record.Length)
                $stream.WriteByte($call.exit)
                $stream.WriteByte($call.size)
                $stream.Write($utf8.GetBytes($call.stdout),0,$call.size)
            }
            [IO.File]::WriteAllBytes("$d\reply",$stream.ToArray())
            $log.states[$key]=Get-Inventory $d
        }finally{$stream.Dispose()}
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
