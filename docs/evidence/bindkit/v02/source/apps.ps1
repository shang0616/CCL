# Package raw modules. All slicing, assembly and granting are done in CCL.
function Add-Apps($src){
    foreach($kind in 'save','check','restore'){
        Copy-Input bindkit "$src\$kind" "$kind.plan" plan
        Copy-Input bindkit "$src\$kind" 'ledger.cclng' a
        Copy-Input bindkit "$src\$kind" "$kind.cclng" b
    }
    foreach($kind in 'view','observe','keep'){
        $items=@('examples/relay/main','examples/chuzhi/live',"forge/$kind",'forge/batch','forge/handoff','cell/gate','native/session')
        $plan='task'
        if($kind -eq 'keep'){
            $items=@('examples/sensebook/main','examples/chuzhi/desk','turn/desk','suite/profile')
            $plan='keep'
        }
        Copy-Input bindkit "$src\$kind" "$plan.plan" plan
        for($i=0;$i -lt $items.Count;$i++){Copy-Input "$out\input" "$src\$kind" "$($items[$i]).cclng" ([string][char](97+$i))}
    }
    foreach($f in 'w/000','p/000','forge/demo/open.ints','forge/demo/late.ints'){Copy-Input "$out\input" "$src\demo" $f}
}
function Build-Apps($src){
    $log.apps=[ordered]@{}
    $script:apps=[ordered]@{}
    foreach($kind in 'save','check','restore','view','observe','keep'){
        $dir="$src\$kind"
        $null=Invoke-Native $cc $dir "link-$kind"
        $items=@(Read-Imports "$dir\linked.exe")
        $expected=@($apiNames|ForEach-Object{"KERNEL32.dll/$_"})
        if($kind -eq 'keep'){$expected+='bcrypt.dll/BCryptGenRandom'}
        Confirm-Condition (($items -join ',') -ceq ($expected -join ',')) "$kind imports"
        $log.apps[$kind]=@{sha=Get-Identity "$dir\linked.exe";size=(Get-Item "$dir\linked.exe").Length;imports=$items}
        $apps[$kind]="$dir\linked.exe"
    }
}
function Invoke-Check($tag,$exe,$where,$body,$want,$exit=0){
    $bytes=Invoke-Native $exe $where $tag $utf8.GetBytes($body) binary @($exit)
    $r=$utf8.GetString($bytes)
    $log.calls[$tag].request=$body
    $log.calls[$tag].reply=$r
    if($null -ne $want){Confirm-Condition (($r.Trim() -replace '\s+',' ') -ceq $want) "$tag got $r"}
}
function Set-Demo($src){
    $dir="$src\demo"
    Invoke-Check open $apps.view $dir $direct.calls.open.stdin ($direct.calls.open.stdout.Trim() -replace '\s+',' ')
    Invoke-Check firstrow $apps.observe $dir $direct.calls.first.stdin ($direct.calls.first.stdout.Trim() -replace '\s+',' ')
    Invoke-Check note $apps.keep $dir "原文 X|X`n把青羽 X 改为 Y`n记住 左边最近`n历史`n" $null
    Confirm-Condition ($log.calls.note.reply -match '依据#1') 'record 1'
    Invoke-Check missing $apps.check $dir '' '0'
    Invoke-Check saved $apps.save $dir '' '2 1'
    Invoke-Check identical $apps.check $dir '' '1 2 2 2 1 1 1 1'
    $log.demo=Get-Inventory $dir
}
