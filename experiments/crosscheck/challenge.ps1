param([string]$Run,[string]$Build,[string]$CaptureRun)
. "$PSScriptRoot\support.ps1"
Open-Crosscheck $Run
try{
    Get-Actor $Build decide
    foreach($key in 'epoch','memoepoch','root','context','mode','cost','denied','loop','rowid','version','live','bad','truncated','substitute','copied'){
        $d="$out\$key"
        $spec=$design.cases.wrong
        $m=if($key -eq 'substitute'){1}else{0}
        Write-Scenario $d tail $m 3 $spec
        $memo=if($m -eq 1){'short-1'}else{'tail-0'}
        Copy-Input "$homeDir\target\crosscheck\$CaptureRun\$memo" $d memo
        $epoch=11
        $p=[IO.File]::ReadAllBytes("$d\permit")
        $r=[IO.File]::ReadAllBytes("$d\memo")
        $a=[IO.File]::ReadAllBytes("$d\origin\007")
        switch($key){
            epoch {$epoch=12}
            memoepoch {$r[2]=10}
            root {$p[3]=3}
            context {$p[4]=1}
            mode {$p[5]=2}
            cost {$p[6]=10}
            denied {$p[11]=0}
            loop {$a[4]=5}
            rowid {$a[2]=1}
            version {$a[0]=12}
            live {$p[7]=0;$p[8]=255}
            bad {$a[3]=4}
            truncated {$r=[byte[]]@(82,1)}
            copied {$a=[IO.File]::ReadAllBytes("$d\late\007")}
        }
        [IO.File]::WriteAllBytes("$d\permit",$p)
        [IO.File]::WriteAllBytes("$d\memo",$r)
        [IO.File]::WriteAllBytes("$d\origin\007",$a)
        Invoke-Case $key $d "732`n$epoch`n32`n"
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
