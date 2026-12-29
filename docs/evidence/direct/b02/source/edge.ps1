param([Parameter(Mandatory)][string]$Run,[string]$Verified='v01')
. "$PSScriptRoot/audit.ps1"
Open-Run $Run
function Save-Compressed($path,[byte[]]$data){
    $stream=[IO.Compression.GZipStream]::new([IO.File]::Open($path,[IO.FileMode]::CreateNew),[IO.Compression.CompressionLevel]::Optimal)
    try{$stream.Write($data)}finally{$stream.Dispose()}
}
function Test-Decode($file){
    $tag=$file.Split('.')[0]
    $image=[IO.File]::ReadAllBytes("$kit\$file")
    $data=Invoke-Native "$out\review.exe" $out "decode-$tag" $image binary
    Save-Compressed "$ev/$tag.bin.gz" $data
    $watch=[Diagnostics.Stopwatch]::StartNew()
    $all=& $tool -d -w "$kit\$file"
    Confirm-Condition ($LASTEXITCODE -eq 0) 'objdump'
    $script:used++
    $log.external[$file]=@{wall_ms=$watch.ElapsedMilliseconds}
    Save-Compressed "$ev/$tag.txt.gz" ([Text.Encoding]::UTF8.GetBytes(($all -join "`n").Replace($kit,'KIT')))
    $n=0;$edge=0;$api=0
    foreach($line in $all){
        if($line -notmatch '^\s*([0-9a-f]+):\s+((?:[0-9a-f]{2}\s+)+)\s*(.+)$'){continue}
        $offset=[Convert]::ToInt64($Matches[1],16)-0x140000e00L
        $asm=$Matches[3].Trim()
        $to=0
        if($asm -match '^(?:j[a-z]+|call)\s+0x([0-9a-f]+)'){
            $to=[Convert]::ToInt64($Matches[1],16)-0x140000e00L
            $edge++
        }elseif($asm -match '^call\s+\*'){$api++}
        Confirm-Condition ($asm -notmatch '\(bad\)|\.byte' -and $offset -eq [BitConverter]::ToUInt32($data,8*$n) -and $to -eq [BitConverter]::ToUInt32($data,8*$n+4)) "$file $n $offset $asm"
        $n++
    }
    $counts=foreach($i in 0..2){[BitConverter]::ToUInt32($data,(8*$n+4*$i))}
    Confirm-Condition ($data.Length -eq 8*$n+12 -and ($counts -join ',') -ceq "$n,$edge,$api") "$file counts"
    $log.external[$file].counts=$counts
    $base=$image.Length-4096
    foreach($change in 'iat','api','slot','edge','fuel'){
        $mut=$image.Clone()
        $fail=2
        $point=switch($change){
            iat {$base+128}
            api {$base+1186}
            slot {$base+2049}
            edge {546}
            fuel {$fail=0;535}
        }
        $mut[$point]=$mut[$point] -bxor 1
        $answer=Invoke-Native "$out\review.exe" $out "$tag-$change" $mut binary @($fail)
        if($fail){Confirm-Condition (!$answer.Length) 'unexpected output'}
        else{Confirm-Condition ((Get-Digest $data) -eq (Get-Digest $answer)) 'fuel layout'}
    }
}
function Write-Synthetic($dir,$last){
    New-Folder "$dir\w"
    Copy-Input $kit $dir 'w\000'
    [long]$sum=0
    foreach($i in 1..$last){
        $row=@($i,1,9,$i,1,4,1,2,3,4,5,17)
        if($dir.EndsWith('invalid') -and $i -eq 2){$row=@($i,3,9,1,1,0,0,0,0,0,0,0)}
        foreach($v in $row){$sum=($sum*257+$v+2)%1000000007}
        $stream=[IO.MemoryStream]::new()
        foreach($v in (@(421)+$row+@($sum))){$stream.Write([BitConverter]::GetBytes([uint32]($v+1)))}
        [IO.File]::WriteAllBytes(('{0}\w\{1:d3}' -f $dir,$i),$stream.ToArray())
    }
}
function Get-Frame($tag,$words,$dir,$role='view',$exit=0){
    $data=[Text.Encoding]::ASCII.GetBytes(($words.Trim() -replace '\s+', "`n")+"`n")
    $answer=Invoke-Native "$kit\$role.exe" $dir $tag $data text @($exit)
    return [Text.Encoding]::ASCII.GetString($answer)
}
try{
    $log.verified=$Verified
    $prior=Get-Content "docs/evidence/direct/$Verified/result.json" -Raw|ConvertFrom-Json -AsHashtable
    $archive="$homeDir\target\direct\$Verified\CCL-Direct-1.zip"
    Confirm-Condition ($prior.ok -and (Get-Identity $archive) -eq $prior.archive) 'source'
    $kit="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,$kit)
    foreach($name in $manifest[16..23]){
        Copy-Input "$homeDir\target\direct\$Verified\next" $kit $name
        Confirm-Condition ((Get-Identity "$kit\$name") -eq $prior.second[$name].sha) $name
    }
    $log.products=Get-Products $kit
    $tool=(Get-Command objdump.exe).Source
    $log.disassembler=Get-Identity $tool
    $log.external=[ordered]@{}
    $modules=[byte[]]([IO.File]::ReadAllBytes("$kit\forge\inspect.cclng")+[IO.File]::ReadAllBytes("$PSScriptRoot\review.cclng"))
    $src=Invoke-Native "$kit\join.exe" $kit 'review-module' $modules binary
    $checker=Invoke-Native "$kit\forge.exe" $kit 'compile-review' $src binary
    [IO.File]::WriteAllBytes("$out\review.exe",$checker)
    $log.checker=Test-Image "$out\review.exe" $false
    foreach($f in 'build.exe','view.exe','observe.exe'){Test-Decode $f}
    $log.external_processes=$log.external.Count
    $old=(Get-Content docs/evidence/forge/v01/result.json -Raw|ConvertFrom-Json -AsHashtable).calls
    $queue=[IO.File]::ReadAllBytes("$kit\examples\relay\start.ints")
    foreach($i in 1..4){
        $queue=Invoke-Native "$kit\relay.exe" $kit "relay-$i" $queue
        $expected=@($old|Where-Object{$_.case -eq "relay-$i"})
        Confirm-Condition ($expected.Count -eq 1 -and (Get-Digest $queue) -eq $expected[0].stdout) "queue $i"
    }
    $answer=Get-Frame desk '6 1 88 30002 88 124 88' $kit desk
    Confirm-Condition ($answer.Trim().Replace("`n",' ') -ceq '2 88 30002 89 124 88') 'desk'
    $small="$out\invalid"
    Write-Synthetic $small 2
    $reply=Get-Frame impossible '-1' $small observe 2
    Confirm-Condition (!$reply) 'false transition'
    $dir="$out\limit"
    Write-Synthetic $dir 239
    $base=Get-Frame at239 '-1' $dir
    $next=Get-Frame at240 "$base 12 239 1 9 240 1 4 1 2 3 4 5 17" $dir
    Confirm-Condition ($next.StartsWith("1`n240`n1`n")) '240'
    $failed=Get-Frame full "$next 12 240 1 9 241 1 4 1 2 3 4 5 17" $dir view 2
    $kept=Get-Frame intact $next $dir
    Confirm-Condition (!$failed -and $kept.StartsWith("1`n240`n11`n") -and @(Get-ChildItem "$dir\w").Count -eq 241) '241'
    $log.last=[Convert]::ToBase64String([IO.File]::ReadAllBytes("$dir\w\240"))
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
