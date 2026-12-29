# External test harness. Never included in the source kit.
. "$PSScriptRoot\..\direct\audit.ps1"
$files=@('forge\compiler.cclng','native\port.cclng','native\make.cclng','examples\relay\main.cclng','examples\chuzhi\live.cclng','forge\view.cclng','forge\observe.cclng','forge\batch.cclng','forge\handoff.cclng','native\session.cclng','cell\gate.cclng','examples\sensebook\main.cclng','examples\chuzhi\desk.cclng','forge\inspect.cclng','forge\join.cclng','turn\stream.cclng','turn\desk.cclng','suite\profile.cclng','suite\target.cclng','suite\build.cclng','start.exe','build.exe','view.exe','observe.exe','forge.exe','relay.exe','desk.exe','inspect.exe','join.exe','turn.exe','keep.exe','compile.exe')
$utf8=[Text.UTF8Encoding]::new($false,$true)
$direct=Get-Content 'docs/evidence/direct/v01/result.json' -Raw|ConvertFrom-Json -AsHashtable
$turn=Get-Content 'docs/evidence/turn/t03/result.json' -Raw|ConvertFrom-Json -AsHashtable
function Open-Suite($name,$count,$rebuilds){
    Confirm-Condition ($name -cmatch '^[bv][0-9]{2}$') 'name'
    $script:out="$homeDir\target\suite\$name"
    $script:ev="$homeDir\docs\evidence\suite\$name"
    Confirm-Condition (!(Test-Path -LiteralPath $out) -and !(Test-Path -LiteralPath $ev)) 'use new batch'
    $script:used=0;$script:spent=0;$script:builds=0
    foreach($old in Get-ChildItem docs/evidence/suite/*/result.json -ErrorAction SilentlyContinue){
        $r=Get-Content -Raw -LiteralPath $old.FullName|ConvertFrom-Json -AsHashtable
        $script:used+=$r.calls.Count+$r.dialogues.Count
        $script:spent+=$r.wall_ms
        $script:builds+=@($r.calls.Values|Where-Object{$_.exe -in 'start.exe','build.exe'}).Count
    }
    Confirm-Condition ($used+$count -le 180 -and $spent -lt 275000 -and $builds+$rebuilds -le 12) 'budget'
    $script:log=[ordered]@{run=$name;os=[Environment]::OSVersion.VersionString;path='';calls=[ordered]@{};dialogues=[ordered]@{};ok=$false}
    New-Folder $out;New-Folder $ev
    foreach($file in Get-ChildItem experiments/suite/*,suite/* -File){Copy-Input $file.DirectoryName "$ev/source" $file.Name}
}
function Read-Imports($path){
    $b=[IO.File]::ReadAllBytes($path)
    function Get-Word32($n){[BitConverter]::ToUInt32($b,$n)}
    function Get-Name($n){[Text.Encoding]::ASCII.GetString($b,$n,[Array]::IndexOf($b,[byte]0,$n)-$n)}
    $offset=(Get-Word32 444)-(Get-Word32 452)
    $base=(Get-Word32 272)-$offset
    Confirm-Condition ((Get-Word32 128) -eq 17744 -and (Get-Word32 132) -eq 0x28664 -and (Get-Word32 276) -in 40,60) 'PE'
    $all=@()
    for($d=$base;$d -lt $base+(Get-Word32 276)-20;$d+=20){
        $dll=Get-Name ((Get-Word32 ($d+12))-$offset)
        $names=(Get-Word32 $d)-$offset
        $iat=(Get-Word32 ($d+16))-$offset
        for($i=0;$i -lt 14;$i++){
            $v=[BitConverter]::ToInt64($b,($names+8*$i))
            Confirm-Condition ($v -eq [BitConverter]::ToInt64($b,($iat+8*$i))) 'iat'
            if(!$v){break}
            $all+=$dll+'/'+(Get-Name ($v-$offset+2))
        }
    }
    Confirm-Condition (!(Get-Word32 $d)) 'extra imports'
    return $all
}
function Test-Tools($dir){
    $all=[ordered]@{}
    foreach($i in 21..31){
        $f=$files[$i];$sha=Get-Identity "$dir\$f"
        if($i -eq 21){Confirm-Condition ($sha -eq (Get-Identity "$dir\start.exe")) 'rebuild'}
        if($i -in 22..28){Confirm-Condition ($sha -eq $direct.first[$f].sha) $f}
        if($i -eq 29){Confirm-Condition ($sha -eq $turn.files[$f]) $f}
        $imports=@(Read-Imports "$dir\$f")
        $count=if($i -in 21,22,23,30,31){12}else{5}
        $expected=@($apiNames[0..($count-1)]|ForEach-Object{"KERNEL32.dll/$_"})
        if($i -in 29,30){$expected+='bcrypt.dll/BCryptGenRandom'}
        Confirm-Condition (($imports -join ',') -ceq ($expected -join ',')) "$f $imports"
        $all[$f]=@{sha=$sha;size=(Get-Item "$dir\$f").Length;imports=$imports}
    }
    return $all
}
function Get-Inventory($dir){
    $table=[ordered]@{}
    foreach($f in Get-ChildItem $dir -File -Recurse|Sort-Object FullName){
        $table[[IO.Path]::GetRelativePath($dir,$f.FullName).Replace('\','/')]=Get-Identity $f.FullName
    }
    return $table
}
