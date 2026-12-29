# From a checkout with the one retained archive. No previous target directory required.
param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot/audit.ps1"
Open-Run $Run
try{
    $zip="$homeDir\docs\evidence\direct\v01\CCL-Direct-1.zip"
    $kit="$out\kit"
    $log.archive=Get-Identity $zip
    Confirm-Condition ($log.archive -eq 'B56FA4A070FFA8AC07E92B7F6538401F780E28AB1A46749E7872E5F235AAB5B4') 'wrong archive'
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$kit)
    $prior=Get-Content docs/evidence/direct/v01/result.json -Raw|ConvertFrom-Json -AsHashtable
    foreach($path in $prior.sources.Keys){
        Confirm-Condition ((Get-Identity "$kit\$path") -eq $prior.sources[$path]) $path
        if($path.EndsWith('.cclng')){Confirm-Condition ((Get-Identity $path) -eq $prior.sources[$path]) "working copy $path"}
    }
    $null=Invoke-Native "$kit\start.exe" $kit cold
    $log.products=Get-Products $kit
    foreach($file in $log.products.Keys){
        Confirm-Condition ($log.products[$file].sha -eq $prior.first[$file].sha) "build $file"
    }
    $open=[IO.File]::ReadAllBytes("$kit\forge\demo\open.ints")
    $a=Invoke-Native "$kit\view.exe" $kit begin $open
    $msg=[byte[]]($a+[IO.File]::ReadAllBytes("$kit\forge\demo\late.ints"))
    # Simulate a left-over temporary file before the writer is allowed to consume input.
    $job=New-Native "$kit\observe.exe" $kit
    $file=('{0}\p{1:d10}.tmp' -f $kit,$job.p.Id)
    [IO.File]::WriteAllText($file,'occupied')
    Send-Bytes $job $msg
    $null=Complete-Call $job 'occupied-temp' $msg
    Confirm-Condition ($log.calls['occupied-temp'].exit -eq 9 -and !$log.calls['occupied-temp'].size -and !(Test-Path "$kit\w\002") -and [IO.File]::ReadAllText($file) -ceq 'occupied') 'temp collision'
    $log.occupied=(Get-Identity $file)
    # Close the only reader before supplying the request. The reply must fail
    # after a committed successor, not silently cause that event to be retried.
    $job=New-Native "$kit\observe.exe" $kit -DropOutput
    Send-Bytes $job $msg
    $null=Complete-Call $job 'broken-pipe' $msg
    Confirm-Condition ($log.calls['broken-pipe'].exit -eq 9 -and (Test-Path "$kit\w\002")) 'broken pipe'
    $log.written=Get-Identity "$kit\w\002"
    $null=Invoke-Native "$kit\view.exe" $kit after $a
    $null=Invoke-Native "$kit\observe.exe" $kit retry $msg
    Confirm-Condition ($log.calls['after'].stdout -ceq $prior.calls.extension.stdout -and $log.calls['retry'].stdout -ceq $prior.calls.retry.stdout -and !(Test-Path "$kit\w\003")) 'recovery'
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
