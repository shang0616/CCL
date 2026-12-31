param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\apps.ps1"
Open-Bind $Run
try{
    Confirm-Condition ($used+6 -le 200) 'remaining calls'
    $previous=Get-Content docs/evidence/bindkit/v05/result.json -Raw|ConvertFrom-Json -AsHashtable
    $zip="$homeDir\docs\evidence\bindkit\v05\CCL-Bind-1.zip"
    $log.archive=Get-Identity $zip
    Confirm-Condition ($log.archive -ceq $previous.archive) 'package'
    $dir="$out\fresh"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$dir)
    $log.sources=Get-Inventory $dir
    Confirm-Condition (($log.sources|ConvertTo-Json) -ceq ($previous.sources|ConvertTo-Json)) 'inputs'
    foreach($app in 'base','lift','start'){$null=Invoke-Native "$dir\$app.exe" $dir $app}
    $log.tool=Get-Identity "$dir\linked.exe"
    Confirm-Condition ($log.tool -ceq $previous.tool -and (Get-Identity "$dir\start.exe") -ceq $log.tool) 'self'
    Write-Input "$dir\plan" "1?0`n"
    $log.before=Get-Inventory $dir
    $null=Invoke-Native "$dir\linked.exe" $dir verify
    $log.after=Get-Inventory $dir
    Confirm-Condition (($log.before|ConvertTo-Json) -ceq ($log.after|ConvertTo-Json)) 'verify changed files'
    $null=Invoke-Native "$dir\linked.exe" "$dir\check" compile
    $log.reader=Get-Identity "$dir\check\linked.exe"
    Confirm-Condition ($log.reader -ceq $previous.apps.check.sha) 'reader'
    Invoke-Check noAnchor "$dir\check\linked.exe" "$dir\demo" '' '0'
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
