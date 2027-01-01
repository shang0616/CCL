param([Parameter(Mandatory)][string]$Run,[string]$Build='b01')
. "$PSScriptRoot\support.ps1"
Open-BatchLink $Run
try{
    Connect-Actors $Build
    $trusted=Get-Content "$repo\v03\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition $trusted.ok 'verified base'
    foreach($tag in 'reserve','epoch','purity','mode','other','truncpack','edit','missing','short','stale','order','alias','source','image','sameout','failed','word','more','one','shared','uniform','restore'){
        $key='digits-0';$epoch=31;$kind='check'
        if($tag -eq 'shared'){$key='digits-1';$epoch=32}
        if($tag -eq 'sameout'){$key='sum-0';$epoch=33}
        $baseDir="$homeDir\target\batchlink\v03\$key"
        Check-Set (Get-Inventory $baseDir) $trusted.states[$key] 'base'
        $d="$out\$tag"
        New-Folder $d
        $p=[IO.File]::ReadAllBytes("$baseDir\order")
        $b=[IO.File]::ReadAllBytes("$baseDir\bundle")
        $r=[IO.File]::ReadAllBytes("$baseDir\reply")
        $offset=5
        $pos=@()
        $tail=@()
        while($offset -lt $r.Length){
            $pos+=$offset
            $offset+=7+$r[$offset+6]
            $offset+=2+[BitConverter]::ToUInt16($r,$offset)
            $tail+=$offset
            $offset+=2+$r[$offset+1]
        }
        $sourceAt=$pos[0]+7
        $imageAt=$sourceAt+$r[$pos[0]+6]+2
        switch($tag){
            reserve {$kind='draft'}
            epoch {$epoch++}
            purity {$p[4]=0}
            mode {$p[3]=1}
            other {$b=[IO.File]::ReadAllBytes("$homeDir\target\batchlink\v03\sum-0\bundle")}
            truncpack {$b=[byte[]]$b[0..($b.Length-2)]}
            edit {$b[$pos[1]+2]=2}
            short {$r=[byte[]]$r[0..($pos[8]-1)]}
            stale {$r[2]=30}
            order {[Array]::Copy($r,$pos[1],$r,$pos[0],$pos[1]-$pos[0])}
            alias {
                $tmp=[byte[]]$r[$pos[0]..($pos[1]-1)]
                [Array]::Copy($r,$pos[4],$r,$pos[0],$tmp.Length)
                [Array]::Copy($tmp,0,$r,$pos[4],$tmp.Length)
            }
            source {[Array]::Copy($r,$pos[4]+7,$r,$sourceAt,[int]$r[$pos[0]+6])}
            image {[Array]::Copy($r,$pos[1]+$imageAt-5,$r,$imageAt,($tail[0]-$imageAt))}
            sameout {
                $n=$r[$pos[1]+6]+9
                [Array]::Copy($r,$pos[2]+$n,$r,$pos[1]+$n,($tail[1]-$pos[1]-$n))
            }
            failed {$r[$tail[0]]=9}
            word {$r[$tail[0]+2]=48}
            more {$r=[byte[]]($r+0)}
            one {$r[$tail[0]+2]=57}
            shared {$r[$tail[0]+2]=57}
            uniform {foreach($j in 0,4,8,12,16,20){$r[$tail[$j]+2]=57}}
            restore {
                $prefix=[IO.File]::ReadAllBytes("$out\short\reply")
                Confirm-Condition ([Linq.Enumerable]::SequenceEqual[byte]($prefix,[byte[]]$r[0..($prefix.Length-1)])) 'prefix'
                $r=[byte[]]($prefix+$r[$prefix.Length..($r.Length-1)])
            }
        }
        [IO.File]::WriteAllBytes("$d\order",$p)
        [IO.File]::WriteAllBytes("$d\bundle",$b)
        if($tag -notin 'reserve','missing'){[IO.File]::WriteAllBytes("$d\reply",$r)}
        Invoke-Actor $kind $tag $d $epoch
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
