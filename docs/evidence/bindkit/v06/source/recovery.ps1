param([Parameter(Mandatory)][string]$Run,[switch]$ReuseV04)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\apps.ps1"
Open-Bind $Run
function Copy-State($from,$name,$nw,$np,$anchor=''){
    $dst="$out\$name"
    foreach($i in 0..$nw){Copy-Input $from $dst ('w/{0:d3}' -f $i)}
    foreach($i in 0..$np){Copy-Input $from $dst ('p/{0:d3}' -f $i)}
    if($anchor){Copy-Input $anchor $dst anchor}
    return $dst
}
function Test-Result($tag,$dir,$want,$code=0){
    $before=Get-Inventory $dir
    Invoke-Check $tag $apps.check $dir '' $want $code
    $after=Get-Inventory $dir
    $log.cases[$tag]=@{before=$before;after=$after}
    Confirm-Condition (($before|ConvertTo-Json) -ceq ($after|ConvertTo-Json)) $tag
}
function Test-Anchor($tag,$dir){
    $w=@(Get-ChildItem "$dir\w" -File|Sort-Object Name)
    $p=@(Get-ChildItem "$dir\p" -File|Sort-Object Name)
    [byte[]]$all=87,66,49,10,($w.Count-1),($p.Count-1)
    foreach($f in $w+$p){$all+=[IO.File]::ReadAllBytes($f.FullName)}
    $actual=[IO.File]::ReadAllBytes("$dir\anchor")
    $log.anchors[$tag]=[Convert]::ToBase64String($actual)
    Confirm-Condition ([Linq.Enumerable]::SequenceEqual($all,$actual)) $tag
}
function Test-Recovery($src,$ref){
    $log.anchors=[ordered]@{};$log.cases=[ordered]@{}
    $dir="$src\demo"
    Test-Anchor original $dir
    Invoke-Check conflict $apps.save $dir '' '' 9
    Test-Result afterConflict $dir '1 2 2 2 1 1 1 1'
    $dest="$out\restored"
    New-Folder "$dest\w";New-Folder "$dest\p"
    Copy-Input $dir $dest anchor
    Invoke-Check materialize $apps.restore $dest '' '2 1'
    Test-Result restored $dest '1 2 2 2 1 1 1 1'
    Test-Anchor reopened $dest
    Invoke-Check oldRead "$ref\view.exe" $dest "-1`n" $null
    Invoke-Check newRead $apps.view $dest "-1`n" $null
    Confirm-Condition ($log.calls.oldRead.reply -ceq $log.calls.newRead.reply) 'task replay'
    $lead="原文 X|X`n把青羽 X 改为 Y`n"
    $query=$lead+"历史`n"
    Invoke-Check oldNote "$ref\keep.exe" $dest $query $null
    Invoke-Check newNote $apps.keep $dest $query $null
    foreach($tag in 'oldNote','newNote'){
        Confirm-Condition ($log.calls[$tag].reply -cmatch '^就绪\n已载入\n依据#1 预览 Y\|X 确认 [0-9a-f]{16}\n依据#1\n$') 'profile replay'
    }
    Invoke-Check collide $apps.restore $dest '' '' 2
    Test-Result noClobber $dest '1 2 2 2 1 1 1 1'
    Invoke-Check more "$ref\observe.exe" $dest $direct.calls.corroborate.stdin ($direct.calls.corroborate.stdout.Trim() -replace '\s+',' ')
    Test-Result extendW $dest '2 3 2 2 1 1 1 1'
    Invoke-Check later "$ref\keep.exe" $dest ($lead+"记住 右边最近`n历史`n") $null
    Test-Result extendBoth $dest '2 3 2 2 2 2 1 1'
    Invoke-Check changed $apps.observe $dest $direct.calls.withdraw.stdin ($direct.calls.withdraw.stdout.Trim() -replace '\s+',' ')
    Invoke-Check reread $apps.keep $dest $query $null
    Confirm-Condition ($log.calls.reread.reply -match '依据#1#2') 'new owners'
    $more=Copy-State $dest more 4 2
    Invoke-Check captureMore $apps.save $more '' '4 2'
    Test-Anchor longer $more
    $cut=Copy-State $dir short 1 1 $dir
    Test-Result shortTask $cut '3 1 2 1 1 1 1 1'
    $both=Copy-State $dir both 1 0 $dir
    Test-Result shortBoth $both '3 1 2 1 3 0 1 0'
    $old=Copy-State $dir old 1 0
    Invoke-Check saveOld $apps.save $old '' '1 0'
    Test-Anchor shorter $old
    Test-Result blind $old '1 1 1 1 1 0 0 0'
    $fork=Copy-State $dir fork 1 0 $dir
    Invoke-Check alt $apps.observe $fork $direct.calls.alt.stdin ($direct.calls.alt.stdout.Trim() -replace '\s+',' ')
    Test-Result forkTask $fork '4 2 2 1 3 0 1 0'
    Invoke-Check opposite $apps.keep $fork ($lead+"记住 右边最近`n历史`n") $null
    Test-Result forkBoth $fork '4 2 2 1 4 1 1 0'
    $bad=Copy-State $dir bad 2 1 $dir
    $broken=[IO.File]::ReadAllBytes("$bad\anchor")
    $broken[-1]=$broken[-1] -bxor 1
    [IO.File]::WriteAllBytes("$bad\anchor",$broken)
    Test-Result badAnchor $bad '' 2
    $reject="$out\reject"
    Copy-Input $bad $reject anchor
    New-Folder "$reject\p";New-Folder "$reject\w"
    Invoke-Check corrupt $apps.restore $reject '' '' 2
    Confirm-Condition ((Get-Inventory $reject).Count -eq 1) 'corrupt wrote state'
    $gap=Copy-State $dir gap 0 1
    Copy-Input $dir $gap w/002
    Invoke-Check gap $apps.save $gap '' '' 2
    Confirm-Condition (!(Test-Path "$gap\anchor")) 'published gap'
    $busy="$out\busy"
    Copy-Input $dir $busy anchor
    Copy-Input $dir $busy p/001 p/064
    New-Folder "$busy\w"
    Invoke-Check lastBusy $apps.restore $busy '' '' 2
    Confirm-Condition ((Get-Inventory $busy).Count -eq 2) 'partial write before late conflict'
    $empty=Copy-State $dir empty 0 0
    Invoke-Check init $apps.save $empty '' '0 0'
    Test-Anchor empty $empty
    Test-Result zero $empty '1 0 0 0 1 0 0 0'
}
try {
    $src="$out\kit"
    Get-Kit $src
    Add-Apps $src
    Copy-Input bindkit $src 使用说明.txt
    $log.sources=Get-Inventory $src
    $zip="$ev\CCL-Bind-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($src,$zip)
    $log.archive=Get-Identity $zip
    $ready="$out\ready"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$ready)
    Confirm-Condition (($log.sources|ConvertTo-Json) -ceq ((Get-Inventory $ready)|ConvertTo-Json)) 'zip'
    if($ReuseV04){
        $previous=Get-Content docs/evidence/bindkit/v04/result.json -Raw|ConvertFrom-Json -AsHashtable
        Confirm-Condition ($previous.failure -ceq 'profile replay') 'resume reason'
        foreach($p in $previous.sources.Keys){
            if($p -cne '使用说明.txt'){Confirm-Condition ($previous.sources[$p] -ceq $log.sources[$p]) "drift $p"}
        }
        $log.reused='v04'
        $log.tool=$previous.tool
        $log.apps=$previous.apps
        $apps=[ordered]@{}
        foreach($kind in $previous.apps.Keys){
            Copy-Input "$homeDir\target\bindkit\v04\ready" $ready "$kind/linked.exe"
            $apps[$kind]="$ready\$kind\linked.exe"
            Confirm-Condition ((Get-Identity $apps[$kind]) -ceq $previous.apps[$kind].sha) 'reused app'
        }
    }else{
        New-Compiler $ready
        Build-Apps $ready
    }
    $verified=Get-Content docs/evidence/bindkit/v03/result.json -Raw|ConvertFrom-Json -AsHashtable
    Confirm-Condition ($log.tool -ceq $verified.tool) 'tool drift'
    foreach($kind in $apps.Keys){Confirm-Condition ($log.apps[$kind].sha -ceq $verified.apps[$kind].sha) $kind}
    Set-Demo $ready
    if($ReuseV04){
        $ref="$homeDir\target\bindkit\v04\input"
        $record=Get-Content docs/evidence/root/v01/result.json -Raw|ConvertFrom-Json -AsHashtable
        foreach($name in 'view.exe','observe.exe','keep.exe'){
            Confirm-Condition ((Get-Identity "$ref\$name") -ceq $record.complete[$name]) $name
        }
    }else{$ref=Get-Reference}
    Test-Recovery $ready $ref
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
