function Test-Recompile($src){
    foreach($kind in 'self','view','observe','keep','save','check','restore'){
        $dir=if($kind -eq 'self'){"$out\next"}else{"$src\$kind"}
        $plan=[IO.File]::ReadAllText("$dir\plan")
        Write-Input "$dir\plan" ($plan.Remove(1,1).Insert(1,'?'))
        $before=Get-Inventory $dir
        $null=Invoke-Native $cc $dir "verify-$kind"
        Confirm-Condition ((($before|ConvertTo-Json) -ceq ((Get-Inventory $dir)|ConvertTo-Json))) "changed $kind"
        Write-Input "$dir\plan" $plan
    }
    $bad="$out\bad"
    Copy-Input "$src\check" $bad a
    Copy-Input "$src\check" $bad b
    Write-Input "$bad\plan" (([IO.File]::ReadAllText("$src\check\plan")).Remove(1,1).Insert(1,'?'))
    $null=Invoke-Native $cc $bad missing-product @() text @(2)
    Confirm-Condition (!(Test-Path "$bad\linked.exe")) 'auto publish'
    $x=[IO.File]::ReadAllBytes($apps.check)
    $x[-1]=$x[-1] -bxor 1
    [IO.File]::WriteAllBytes("$bad\linked.exe",$x)
    $null=Invoke-Native $cc $bad altered-product @() text @(2)
    Confirm-Condition ((Get-Identity "$bad\linked.exe") -eq (Get-Digest $x)) 'auto repair'
    $null=Invoke-Native $cc "$src\check" occupied @() text @(9)
    Confirm-Condition ((Get-Identity $apps.check) -eq $log.apps.check.sha) 'output clobber'
}
function Test-Bounds($src,$ref){
    Test-Recompile $src
    $sample=[IO.File]::ReadAllText("$out\input\suite\sample.cclng")
    $simple=Invoke-Link pure "0 1`n" @($sample)
    Write-Input "$out\pure\program.cclng" $sample
    $null=Invoke-Native "$ref\compile.exe" "$out\pure" oracle
    $log.match=Get-Identity "$out\pure\program.exe"
    Confirm-Condition ($log.match -ceq (Get-Identity $simple)) 'pure emitter'
    Invoke-Check oneLine $simple $src "3 1 2 3 -2 0 1`n" '' 1
    Invoke-Check ascending $simple $src "3`n1`n2`n3`n-2`n0`n1`n" '3 1'
    $body="fn main():`n    print(1)`n"
    $badPlans=[ordered]@{
        path="2 1`nr ../a 0`n";reserved="2 1`nr con 0`n";overlap="2 1`nr a 0`nw a 1`n"
        order="2 1`nr a 0`nw b 0`nr c 0`n";nowitness="2 1`nw a 0`n"
        limit="2 1`nr a 513`n";nosep="2 1`nr a 0";decimal="2 1`nr a 00`n"
        invalid="4 1`n";empty="2 1`n";unknown="0 1`n:- absent`n";marker="2 1`nm x 1`n"
        bare="0 1`nr a 1`n";missingunit="0 2`n";malformed="0 1`n:main main`n"
    }
    foreach($tag in $badPlans.Keys){$null=Invoke-Link $tag $badPlans[$tag] @($body) 2}
    $null=Invoke-Link nostream "3 1`nr x 0`n" @("fn main():`n    let data = read_ints()`n    print(len(data))`n") 2
    $write="fn main():`n    let d = read_ints()`n    var b = 0..2`n    set(mut b,0,87)`n    print(slotio(1,d[0],mut b,1))`n"
    $exe=Invoke-Link edge "2 1`nr old 511`nw next 0`n" @($write)
    New-Folder "$out\edge\old"
    foreach($index in (-1),0,1,510,512){
        Invoke-Check "deny$index" $exe "$out\edge" "$index`n" '' 9
    }
    Invoke-Check long $exe "$out\edge" ("511`n"+("0`n"*9999)) '1'
    Invoke-Check repeat $exe "$out\edge" "511`n" '' 9
    Confirm-Condition ((Get-Content "$out\edge\next" -Raw) -ceq 'W' -and !(Get-ChildItem "$out\edge\old")) 'write cutoff'
    $ro=Invoke-Link readonly "2 1`nr w 241`nr p 65`nr anchor 0`n" @($write)
    New-Folder "$out\readonly\p";New-Folder "$out\readonly\w"
    $initial=Get-Inventory "$out\readonly"
    foreach($index in 1,240,241,305,306){Invoke-Check "readonly$index" $ro "$out\readonly" "$index`n" '' 9}
    Confirm-Condition (($initial|ConvertTo-Json) -ceq ((Get-Inventory "$out\readonly")|ConvertTo-Json)) 'write through read-only'
}
