param([Parameter(Mandatory)][string]$Run,[string]$Build='b01')
. "$PSScriptRoot/audit.ps1"
Open-Run $Run
function New-World($name,[int[]]$rows){
    $path="$out\$name"
    foreach($n in $rows){Copy-Input $kit $path ('w\{0:d3}' -f $n)}
    return $path
}
function Convert-Frame([string]$words){
    return ,[Text.Encoding]::ASCII.GetBytes(($words.Trim() -replace '\s+', "`n")+"`n")
}
function Invoke-Frame($tag,$words,$code,$role='view',$dir=$kit,$refName=''){
    $data=Convert-Frame $words
    $bytes=Invoke-Native "$kit\$role.exe" $dir $tag $data
    $reply=[Text.Encoding]::ASCII.GetString($bytes)
    $fields=$reply.Trim().Split("`n")
    Confirm-Condition ($fields[0] -eq '1' -and [int]$fields[2] -eq $code) "$tag status $($fields[2])"
    if($refName){Confirm-Condition ($reply -ceq $reference.calls[$refName].stdout) "$tag H01"}
    return $reply
}
function Test-FileSet($dir){
    $set=[ordered]@{}
    foreach($file in Get-ChildItem $dir -File -Recurse){
        $set[[IO.Path]::GetRelativePath($dir,$file.FullName).Replace('\','/')]=Get-Identity $file.FullName
    }
    return $set
}
function Get-Records($dir,$n,$response){
    $list=@()
    [long]$acc=0
    foreach($i in 1..$n){
        $b=[IO.File]::ReadAllBytes(('{0}\w\{1:d3}' -f $dir,$i))
        Confirm-Condition ($b.Length -eq 56) 'size'
        $x=foreach($k in 0..13){[long][BitConverter]::ToUInt32($b,(4*$k))-1}
        Confirm-Condition ($x[0] -eq 421 -and $x[1] -eq $i) 'record'
        foreach($field in $x[1..12]){$acc=(257*$acc+2+$field)%1000000007}
        Confirm-Condition ($acc -eq $x[13]) 'chain'
        $list+=$x[2..12]
        if($n -le 4){$log.rows["$i"]=[Convert]::ToBase64String($b)}
    }
    $words=$response.Trim().Split("`n")
    Confirm-Condition ($words[14] -eq "$n" -and ($words[15..($words.Length-2)] -join ' ') -eq ($list -join ' ')) 'readback'
}
try{
    $reference=Get-Content docs/evidence/forge/h01/result.json -Raw|ConvertFrom-Json -AsHashtable
    $cross=Get-Content "docs/evidence/direct/$Build/result.json" -Raw|ConvertFrom-Json -AsHashtable
    $log.build=$Build
    $stage="$out\source"
    foreach($f in $manifest[0..14]+@('forge\demo\open.ints','forge\demo\late.ints','examples\relay\start.ints')){
        Copy-Input $homeDir $stage $f
    }
    Copy-Input $homeDir $stage 'cell\zero.ints' 'w\000'
    Copy-Input $homeDir $stage 'native\使用说明.txt' '使用说明.txt'
    Copy-Input "$homeDir\target\direct\$Build\kit" $stage 'start.exe'
    Confirm-Condition ($cross.ok -and (Get-Identity "$stage\start.exe") -eq $cross.make.sha) 'seed'
    $log.sources=Test-FileSet $stage
    $kit="$out\clean kit"
    $archive="$out\CCL-Direct-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($stage,$archive)
    $log.archive=Get-Identity $archive
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,$kit)
    $null=Invoke-Native "$kit\start.exe" $kit 'clean'
    $log.first=Get-Products $kit
    $next="$out\next"
    foreach($f in $manifest[0..14]){Copy-Input $kit $next $f}
    Copy-Input $kit $next 'build.exe' 'start.exe'
    $null=Invoke-Native "$next\start.exe" $next 'second'
    $log.second=Get-Products $next
    $null=Invoke-Native "$next\build.exe" $next 'recheck'
    $log.recheck=Test-FileSet $next
    foreach($f in $manifest[16..23]){
        $expected=$cross.products[$f].sha
        Confirm-Condition ($log.first[$f].sha -eq $expected -and $log.second[$f].sha -eq $expected -and $log.recheck[$f] -eq $expected) "$f differs"
    }
    foreach($id in 'damaged','occupied'){
        $path="$out\$id"
        foreach($f in $manifest[0..15]){Copy-Input $kit $path $f}
        if($id -eq 'damaged'){[IO.File]::AppendAllText("$path\native\make.cclng","!!`n")}
        else{[IO.File]::WriteAllText("$path\build.exe",'BAD')}
        $before=Test-FileSet $path
        $null=Invoke-Native "$path\start.exe" $path $id @() text @(2)
        $after=Test-FileSet $path
        Confirm-Condition (($before|ConvertTo-Json) -ceq ($after|ConvertTo-Json)) $id
        $log[$id]=@{before=$before;after=$after}
    }
    $bin=Invoke-Native "$kit\forge.exe" $kit 'ordinary' ([IO.File]::ReadAllBytes("$kit\forge\compiler.cclng")) binary
    Confirm-Condition ((Get-Digest $bin) -eq $oldForge.images['forge.exe'].sha256) 'plain compiler'
    $null=Invoke-Native "$kit\inspect.exe" $kit 'inspect' $bin binary
    $null=Invoke-Native "$kit\relay.exe" $kit 'queue' ([IO.File]::ReadAllBytes("$kit\examples\relay\start.ints"))
    $log.rows=[ordered]@{}
    $open='0 0 12 0 1 9 1 1 4 1 2 3 4 5 17'
    $q='11 1 2 9 1 1 1 2 3 4 5 17'
    $alt='11 1 2 9 1 1 1 2 3 4 5 7'
    $extra='11 2 2 9 1 2 1 2 3 4 5 17'
    $undo='5 3 3 9 1 1'
    $a=Invoke-Frame open $open 1 view $kit open
    $null=Invoke-Frame denied "$a $q" 4 view $kit no-grant
    Confirm-Condition (!(Test-Path "$kit\w\002")) 'denied wrote'
    $b=Invoke-Frame first "$a $q" 1 observe $kit before-write
    $null=Invoke-Frame retry "$a $q" 9 observe $kit lost-after
    $null=Invoke-Frame equal $b 11
    $null=Invoke-Frame extension $a 12
    $fork=New-World divergent (0..1)
    $different=Invoke-Frame alt "$a $alt" 1 observe $fork other-branch
    $null=Invoke-Frame fork $b 14 view $fork
    $null=Invoke-Frame fork-write "$different $extra" 14 observe
    Confirm-Condition (!(Test-Path "$kit\w\003")) 'fork wrote'
    $c=Invoke-Frame corroborate "$b $extra" 1 observe $kit corroborate
    $d=Invoke-Frame withdraw "$c $undo" 1 observe $kit withdraw
    $null=Invoke-Frame stale "$a $q" 3 observe
    $null=Invoke-Frame query "$d 4 4 0 9 1" 0 view $kit query
    Get-Records $kit 4 $d
    $short=New-World rollback (0..1)
    $null=Invoke-Frame rollback $d 13 view $short
    $null=Invoke-Frame rollback-write "$d 5 4 4 9 1 1" 13 observe $short
    $null=Invoke-Frame no-witness '-1' 10 view $short
    Confirm-Condition (!(Test-Path "$short\w\002")) 'rollback wrote'
    foreach($id in 'bad-stamp','gap','oversize','absent','malformed'){
        $path=if($id -eq 'gap'){New-World $id @(0,2)}elseif($id -eq 'absent'){New-World $id @(1)}else{New-World $id @(0,1)}
        $f="$path\w\001"
        if($id -eq 'bad-stamp'){$raw=[IO.File]::ReadAllBytes($f);$raw[52]=$raw[52] -bxor 1;[IO.File]::WriteAllBytes($f,$raw)}
        if($id -eq 'oversize'){[IO.File]::AppendAllText($f,'x')}
        $request=if($id -eq 'malformed'){"$a $q 1"}else{'-1'}
        $record=Test-FileSet $path
        $bytes=Invoke-Native "$kit\observe.exe" $path $id (Convert-Frame $request) text @(2,9)
        Confirm-Condition (!$bytes.Length -and ($record|ConvertTo-Json) -ceq ((Test-FileSet $path)|ConvertTo-Json)) $id
    }
    $race=New-World competing (0..1)
    $p=New-Native "$kit\observe.exe" $race
    $r=New-Native "$kit\observe.exe" $race
    $x=Convert-Frame "$a $q";$y=Convert-Frame "$a $alt"
    Send-Bytes $p $x;Send-Bytes $r $y
    $null=Complete-Call $p left $x
    $null=Complete-Call $r right $y
    $winner=Invoke-Frame result $a 12 view $race
    $published=0
    foreach($id in 'left','right'){
        $call=$log.calls[$id]
        if($call.exit -eq 9){Confirm-Condition (!$call.stdout) 'loser'; continue}
        $reply=$call.stdout.Trim().Split("`n")
        Confirm-Condition ($call.exit -eq 0 -and $reply[2] -in '1','3') $id
        if($reply[2] -eq '1'){
            $published++
            Confirm-Condition (($reply[11..($reply.Length-1)] -join ' ') -eq ($winner.Trim().Split("`n")[11..($reply.Length-1)] -join ' ')) 'winner'
        }
    }
    Confirm-Condition ($published -eq 1 -and !(Test-Path "$race\w\003")) 'race'
    $log.race=Test-FileSet $race
    $log.final=Test-FileSet $kit
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
