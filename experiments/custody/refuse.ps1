param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Custody $Run
try{
    Connect-Custody b02
    Open-Materials
    $fields=(Get-Content docs/evidence/batchlink/v06/result.json -Raw|ConvertFrom-Json -AsHashtable).states
    foreach($key in 'late','purity','denied','budget','truncate','source','image','target','alias','launch','orphan','unresolved','stale','badexit','malformed','duplicate'){
        $d="$out\$key"
        New-Scope $d digits 1 32
        $p=[IO.File]::ReadAllBytes("$d\policy")
        $epoch=32
        switch($key){
            late {$epoch=31}
            purity {$p[4]=0}
            denied {$p[29]=0}
            budget {$p[5]=3}
            truncate {$b=[IO.File]::ReadAllBytes("$d\bundle");[IO.File]::WriteAllBytes("$d\bundle",[byte[]]$b[0..($b.Length-2)])}
            source {[IO.File]::Copy("$d\src\000","$d\src\004",$true)}
            image {[IO.File]::Copy("$d\image\001","$d\image\023",$true);if((Get-Identity "$d\image\023") -ceq (Get-Identity "$out\owner\digits\binary\item\023")){[IO.File]::Copy("$d\image\000","$d\image\023",$true)}}
            target {$b=[IO.File]::ReadAllBytes("$d\bundle");$b[7]=1;[IO.File]::WriteAllBytes("$d\bundle",$b)}
            alias {[IO.File]::Copy("$out\archive\$($fields.representative.bundle)","$d\bundle",$true)}
            launch {[IO.File]::Copy("$out\archive\$($fields.launch.bundle)","$d\bundle",$true)}
            orphan {[IO.File]::WriteAllBytes("$d\done\000",[byte[]](32,0,0,49,50,51,10))}
            unresolved {[IO.File]::WriteAllBytes("$d\start\002",[byte[]](32,2))}
            stale {[IO.File]::WriteAllBytes("$d\start\001",[byte[]](31,1))}
            badexit {
                [IO.File]::WriteAllBytes("$d\start\000",[byte[]](32,0))
                [IO.File]::WriteAllBytes("$d\done\000",[byte[]](32,0,9,49,50,51,10))
            }
            malformed {
                [IO.File]::WriteAllBytes("$d\start\000",[byte[]](32,0))
                [IO.File]::WriteAllBytes("$d\done\000",[byte[]](32,0,0,48,49,50,51,10))
            }
            duplicate {[IO.File]::WriteAllBytes("$d\start\004",[byte[]](32,4))}
        }
        [IO.File]::WriteAllBytes("$d\policy",$p)
        Invoke-Gate $key $d $epoch
        Confirm-Condition ($log.calls[$key].stdout.StartsWith("764`n")) 'bad admission'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
