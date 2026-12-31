param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
. "$PSScriptRoot\trails.ps1"
Open-Triage $Run
try{
    Use-Triage $Build
    foreach($name in 'missing','blocked','wrong','stale','over','silent'){
        $d="$out\$name"
        New-Folder $d
        $case=if($name -eq 'blocked'){3}else{0}
        if($name -eq 'missing'){
            $template="$out\template"
            New-Folder $template
            Set-Trail $template 0
            foreach($k in (Get-Inventory $template).Keys){
                if($k -ne 'copy/004'){Copy-Input $template $d $k}
            }
        }else{Set-Trail $d $case}
        $mode=2;$limit=2;$epoch=9
        switch($name){
            blocked {
                $capability=[IO.File]::ReadAllBytes("$d\permit")
                $capability[6]=0
                $capability[11]=1
                [IO.File]::WriteAllBytes("$d\permit",$capability)
                $mode=4
            }
            wrong {Save-Port $d copy 4 ([IO.File]::ReadAllBytes("$d\now\004"))}
            stale {$epoch=8}
            over {$limit=9}
            silent {
                Save-Port $d gold 0 @(0,0)
                Save-Port $d gold 1 @(0,0)
            }
        }
        Invoke-Set $name trail $d @($mode) $limit $epoch
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
