param([Parameter(Mandatory)][string]$Run)
. "$PSScriptRoot\support.ps1"
Open-Suite $Run 12 2
function Join-Program($tag,$parts){
    $buf=[IO.MemoryStream]::new()
    foreach($f in $parts){$buf.Write([IO.File]::ReadAllBytes("$homeDir\$f"))}
    $src=Invoke-Native "$kit\join.exe" $out $tag $buf.ToArray() binary
    [IO.File]::WriteAllBytes("$out\$tag.cclng",$src)
    return ,$src
}
try{
    $kit="$out\origin"
    $zip="$homeDir\docs\evidence\direct\v01\CCL-Direct-1.zip"
    $log.origin=Get-Identity $zip
    Confirm-Condition ($log.origin -eq $direct.archive) 'origin'
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$kit)
    $null=Invoke-Native "$kit\start.exe" $kit original
    $null=Get-Products $kit
    $head=@('forge/compiler.cclng','forge/main.cut','native/port.cclng')
    $prime=Join-Program prime ($head+@('suite/target.cclng','suite/prime.cclng'))
    $cross=Invoke-Native "$kit\forge.exe" $out bridge $prime binary
    [IO.File]::WriteAllBytes("$out\bridge.exe",$cross)
    $log.bridge=Test-Image "$out\bridge.exe" $false
    $body=Join-Program body ($head+@('native/make.cclng','suite/make.cut','turn/stream.cclng','forge/main.cut','suite/target.cclng','forge/main.cut','suite/build.cclng'))
    $start=Invoke-Native "$out\bridge.exe" $out seed $body binary
    $stage="$out\source"
    foreach($p in $files[0..19]+@('suite\sample.cclng','forge\demo\open.ints','forge\demo\late.ints','examples\relay\start.ints')){
        Copy-Input $homeDir $stage $p
    }
    Copy-Input $homeDir $stage 'suite\使用说明.txt' '使用说明.txt'
    Copy-Input $homeDir $stage 'native\使用说明.txt' 'Direct.txt'
    Copy-Input $homeDir $stage 'cell\zero.ints' 'w\000'
    Copy-Input $homeDir $stage 'suite\zero' 'p\000'
    [IO.File]::WriteAllBytes("$stage\start.exe",$start)
    $log.root=Test-Image "$stage\start.exe" $true
    $log.sources=Get-Inventory $stage
    $archive="$out\CCL-Suite-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($stage,$archive)
    $log.archive=Get-Identity $archive
    $ready="$out\ready"
    [IO.Compression.ZipFile]::ExtractToDirectory($archive,$ready)
    $null=Invoke-Native "$ready\start.exe" $ready generate
    $log.products=Test-Tools $ready
    $log.ok=$true
}catch{
    $log.failure="$($_.Exception.Message) $($_.ScriptStackTrace)"
    throw
}finally{Close-Run}
