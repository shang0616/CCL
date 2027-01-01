param([Parameter(Mandatory)][string]$Run,[string]$Build="b01")
. "$PSScriptRoot\support.ps1"
Open-Ground $Run
try{
    Get-Actors $Build
    $baseDir="$homeDir\docs\evidence\shutter"
    $zip="$baseDir\records.zip"
    Confirm-Condition ((Get-Identity $zip) -ceq '39336CB967A8356D11755C7CE46DBDD515ADE1AEF123DE4BA05D4511A3748CEB') 'old materials'
    $prior=Get-Content "$baseDir\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,"$out\old")
    foreach($k in $prior.states.Keys){
        $d="$out\$k"
        foreach($p in $prior.states[$k].Keys){Copy-Input "$out\old" $d $prior.states[$k][$p] $p}
        $log.states[$k]=Get-Inventory $d
        Check-Set $log.states[$k] $prior.states[$k] 'archive'
        $want=if($k -in 'observer','limited'){"815`n"}elseif($k -eq 'mixed'){"801`n0`n"}else{"801`n1`n"}
        Run-Image $k "$root\match\linked.exe" $d "800`n" 0 $want
        Check-Set (Get-Inventory $d) $log.states[$k] 'read only'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
