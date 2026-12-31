param([string]$Run,[string]$Build,[string]$History)
. "$PSScriptRoot\support.ps1"
Open-Footprint $Run
try{
    Use-Images $Build
    $keys='tail','short','none','one','reverse','already','missing','stale','lane','id','bad','wrong','epoch','scope','mix','truncated'
    foreach($key in $keys){
        $tag=if($key -eq 'short'){'short'}else{'tail'}
        $credit=if($key -eq 'none'){0}elseif($key -eq 'one'){1}else{2}
        $d="$out\$key"
        $src="$homeDir\target\footprint\$History\$tag-2"
        Write-Sample $d $worlds[$tag] 2 2 $credit
        Copy-Input $src $d record
        New-Folder "$d\extra"
        # A fixed archive of all eight independently addressable slots.
        # Do not preselect the needed row or a stopping point for the subject.
        foreach($k in 0..7){
            $id='{0:d3}' -f $k
            $v=[IO.File]::ReadAllBytes("$src\old\$id")
            $a=[byte[]]@(11,0,$k,$v[0],$v[1])
            if($k -eq 7){
                if($key -eq 'missing'){continue}
                if($key -eq 'stale'){$a[0]=10}
                if($key -eq 'lane'){$a[1]=1}
                if($key -eq 'id'){$a[2]=4}
                if($key -eq 'bad'){$a[3]=4}
                if($key -eq 'wrong'){$a[3]=0;$a[4]=16}
            }
            [IO.File]::WriteAllBytes("$d\extra\$id",$a)
        }
        $epoch=11
        $withdraw=5
        switch($key){
            reverse {$withdraw=0}
            already {$withdraw=2}
            epoch {$epoch=10}
            scope {Write-Sample $d $worlds[$tag] 1 2 $credit}
            mix {[IO.File]::WriteAllBytes("$d\permit",[byte[]]@(81,1,11,5,0,2,2,1))}
            truncated {[IO.File]::WriteAllBytes("$d\record",[byte[]]@(81,1,11))}
        }
        Invoke-Row $key review $d "722`n$epoch`n$withdraw`n"
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
