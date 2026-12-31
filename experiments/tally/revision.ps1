param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\continuity.ps1"
Open-Tally $Run
try{
    # Independent preparation via the old export, without prep or its module selector.
    Start-Lab
    New-Folder "$seed\src"
    Run-Image export "$seed\station.exe" $seed "2`n" 0 ((13..40|ForEach-Object{"$_`n"}) -join '')
    Test-Capsule "$seed\source" "$seed\src"
    foreach($kind in 'live','view','meter'){
        $dir="$out\ref$kind"
        if($kind -eq 'meter'){
            $paths=@('src/007','src/008','src/011','offset.cclng','events.cclng','main.cclng','meter.cclng')
            Copy-Input tally $dir meter.plan plan
        }else{
            $role=if($kind -eq 'view'){'src/009'}else{'src/010'}
            $paths=@('src/007','src/008',$role,'src/011','src/013','offset.cclng','events.cclng','loop.cclng','main.cclng')
            $config=[IO.File]::ReadAllText("$homeDir\tally\live.plan")
            if($kind -eq 'view'){$config=$config.Replace("m w ","r w ").Replace("w ask ","r ask ").Replace("w end ","r end ")}
            [IO.File]::WriteAllText("$out\$kind.override",$config)
            Copy-Input $out $dir "$kind.override" plan
        }
        for($i=0;$i -lt $paths.Count;$i++){
            $file=$paths[$i]
            $folder=if($file.StartsWith('src/')){$seed}elseif($file -in 'events.cclng','loop.cclng'){'pulse'}else{'tally'}
            Copy-Input $folder $dir $file ([string][char](97+$i))
        }
        $log[$kind+'Units']=Get-Inventory $dir
        Compile-Lab $kind $dir
        Copy-Input $dir "$out\$kind" linked.exe
    }
    Write-ArchivePrograms
    $a=New-World a
    $b=New-World b
    Call-Lab init live $a "1 $one`n6`n"
    $ticket=$log.calls.init.stdout.Split("`n")[1]+"`n"
    foreach($file in 'ask/000','w/001'){Copy-Input $a $b $file}
    Set-Reading $a 1 $first
    Set-Reading $b 1 "$one 1 7 2 3 4 5 1"
    Call-Lab billA meter $a $ticket
    Call-Lab billB meter $b $ticket
    Call-Lab readA view $a "5`n"
    Call-Lab readB view $b "5`n"
    $yes=(Command-Key $ticket 8).Trim()
    $post=(Command-Key $ticket 9).Trim()
    $x='1 2 3 4 5 17';$y='7 2 3 4 5 1'
    Call-Lab crossed live $b "$yes`n$yes $x`n$post $x`n" 0 ("1 6`n"*3)
    Check-Set $log.states.crossed $log.states.readB 'wrong review'
    Call-Lab correct live $b "$yes $y`n"
    Affirm-Status correct 3 1 1
    Call-Lab mismatch live $b "$post $x`n$post`n" 0 "1 6`n1 6`n"
    Check-Set $log.states.mismatch $log.states.correct 'wrong settlement'
    Call-Lab settled live $b "$post $y`n" 0 "2 1 9 1 2 1 7 1 7 1 7 1`n"
    Call-Lab opposite live $a "$yes $x`n$post $x`n"
    Confirm-Condition ($log.calls.opposite.stdout.EndsWith("2 1 9 1 2 1 7 1 7 2 17 1`n")) 'opposite'
    Save-Slots $a A
    Save-Slots $b B
    $old="$homeDir\target\tally\v03\b"
    $legacy=New-World legacy
    foreach($file in 'ask/000','w/001','bill/000','end/000'){Copy-Input $old $legacy $file}
    Call-Lab oldVersion view $legacy "5`n" 2 ''
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
