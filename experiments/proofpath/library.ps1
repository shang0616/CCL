function Build-Codec($dir){
    Run-Image codec-make $prep $dir ([IO.File]::ReadAllText("$dir\make.ints"))
    Run-Image codec-check $prep $dir ([IO.File]::ReadAllText("$dir\check.ints")) 0 $log.calls.'codec-make'.stdout
    Run-Image codec-build $cc $dir
    $log.images.codec=Get-Identity "$dir\linked.exe"
    $expected=@($apiNames|ForEach-Object{"KERNEL32.dll/$_"})+'bcrypt.dll/BCryptGenRandom'
    Confirm-Condition ((@(Read-Imports "$dir\linked.exe") -join ',') -ceq ($expected -join ',')) 'codec imports'
}
function Set-Block($dir){
    New-View $dir
    New-Folder "$dir\packed"
    $all=[IO.File]::ReadAllText("$homeDir\tally\main.cclng")
    $text=$all.Substring($all.IndexOf('fn main()'))
    Confirm-Condition ($utf8.GetByteCount($text) -eq 379) 'literal identity'
    [IO.File]::WriteAllText("$dir\block",$text)
    $j=0
    foreach($path in 'pulse/loop.cclng','tally/meter.cclng','stride/main.cclng','weave/main.cclng'){
        Copy-Input $homeDir $dir $path ('lib/{0:d3}' -f $j)
        $j++
    }
    $masks=0,1,2,4,8,12,15
    for($i=0;$i -lt 7;$i++){
        Epoch $dir $i ([int]($i -eq 0)) $masks[$i] $null '1 1 1 1' 1 '0 15'
    }
}
