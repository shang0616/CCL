param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Pulse $Run
try{
    $baseline=Get-Content docs/evidence/pulse/v02/result.json -Raw|ConvertFrom-Json -AsHashtable
    # Use the exact previously built program. A new lab may reuse a verified
    # fresh build under another name with the same SHA-256.
    $live="$homeDir\target\pulse\v02\live\linked.exe"
    Confirm-Condition ((Get-Identity $live) -ceq $baseline.live) 'verified program'
    $r="$out\full"
    New-Folder "$r\w"
    [IO.File]::WriteAllText("$r\w\000","0`n0`n")
    $rolling=[long]0
    $offers=''
    for($i=1;$i -le 232;$i++){
        # Ascending synthetic openings only. No fixture comes from a real workspace.
        $words=@(421,$i,1,$i,1,1,0,1,2,3,4,5,6)
        foreach($v in $words[1..12]){$rolling=[long](($rolling*257+$v+2)%1000000007)}
        $name="$r\w\{0:d3}" -f $i
        $bytes=[byte[]](($words+@($rolling))|ForEach-Object{[BitConverter]::GetBytes([uint32]($_+1))})
        [IO.File]::WriteAllBytes($name,$bytes)
        if($i -le 8){$offers=" $i 1 1 0 1 2 3 4 5 6 1 1 2 3 4 5 6"+$offers}
    }
    $log.fixture='232 synthetic openings, id=seq, epoch=domain=1 impl=0 x=1..6'
    $log.prefix=Get-Inventory "$r\w"
    Run-Image fill $live $r "5 8$offers`n"
    $log.full=Get-Inventory "$r\w"
    Confirm-Condition ($log.full.Count -eq 241 -and $log.calls.fill.stdout.EndsWith("240 11 9 1 1`n")) 'exact capacity'
    Run-Image last $live $r "1 233 1 1 0 1 2 3 4 5 6`n0 8 1`n5 1 9 1 1 0 1 2 3 4 5 6 1 1 2 3 4 5 6`n" 0 "240 8`n240 0 8 1 0 0 6 1 6 1 6 1`n240 8`n"
    Run-Image long $live $r ("5 8$offers`n"*32) 0 ("240 11 9 1 1`n"*32)
    Check-Set (Get-Inventory "$r\w") $log.full 'no writes'
    $log.ok=$true
}catch{Stop-Pulse $_;throw}finally{Close-Run}
