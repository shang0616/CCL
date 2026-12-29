param([Parameter(Mandatory)][string]$Run,[string]$ForgeDir='target/cell/b03/native/build')
. "$PSScriptRoot/audit.ps1"
Open-Run $Run
try{
    $dir=(Resolve-Path $ForgeDir).Path
    foreach($image in 'join.exe','forge.exe'){
        Confirm-Condition ((Get-Identity "$dir\$image") -eq $oldForge.images[$image].sha256) "cross $image"
    }
    $kit="$out\kit"
    foreach($file in $manifest[0..14]+@('forge\demo\open.ints','forge\demo\late.ints','examples\relay\start.ints')){
        Copy-Input $homeDir $kit $file
    }
    Copy-Input $homeDir $kit 'cell\zero.ints' 'w\000'
    if(Test-Path 'native/使用说明.txt'){Copy-Input $homeDir $kit 'native\使用说明.txt' '使用说明.txt'}
    foreach($item in 'prime','make'){
        $buf=[IO.MemoryStream]::new()
        foreach($f in 'forge/compiler.cclng','forge/main.cut','native/port.cclng',"native/$item.cclng"){
            $buf.Write([IO.File]::ReadAllBytes("$homeDir\$f"))
        }
        $src=Invoke-Native "$dir\join.exe" $out "join-$item" $buf.ToArray() 'binary'
        [IO.File]::WriteAllBytes("$out\$item.cclng",$src)
        $compiler=if($item -eq 'prime'){"$dir\forge.exe"}else{"$out\prime.exe"}
        $dest=if($item -eq 'prime'){"$out\prime.exe"}else{"$kit\start.exe"}
        $image=Invoke-Native $compiler $out $item $src 'binary'
        [IO.File]::WriteAllBytes($dest,$image)
        $log[$item]=Test-Image $dest ($item -eq 'make')
    }
    $null=Invoke-Native "$kit\start.exe" $kit 'initial'
    $log.products=Get-Products $kit
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
