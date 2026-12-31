param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\material.ps1"
. "$PSScriptRoot\history.ps1"
Open-FirstCut $Run
try{
    $built=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $root="$homeDir\target\firstcut"
    $seed="$root\$Build\seed"
    $dir="$out\archive"
    foreach($file in 'station.exe','source','prep/a','prep/plan'){Copy-Input $seed $dir $file}
    New-Folder "$dir\bin"
    Copy-Input firstcut $dir 使用说明.txt
    $cases=@{build=@('v02','site5-2');capture=@('v03','link');trail=@('v04','link-2')}
    foreach($kind in 'build','capture','trail'){
        foreach($p in 'recipe','add/000','add/001','make.ints'){
            Copy-Input "$root\$Build\$kind" "$dir\$kind" $p
        }
        $q=if($kind -eq 'capture'){"704`n11`n"}else{"701`n11`n2`n8`n"}
        [IO.File]::WriteAllText("$dir\$kind\query.ints",$q)
    }
    Set-Project "$dir\build" 5
    Copy-Input "$root\v01\stock-meter" "$dir\build" linked.exe gold
    Set-History "$dir\capture" 'link'
    foreach($p in (Get-Inventory "$root\v04\link").Keys){
        if($p -ne 'gold'){Copy-Input "$root\v04\link" "$dir\trail" $p}
    }
    $zip="$ev\CCL-FirstCut-1.zip"
    [IO.Compression.ZipFile]::CreateFromDirectory($dir,$zip)
    $log.zip=Get-Identity $zip
    $log.files=Get-Inventory $dir
    $cold="$out\cold"
    [IO.Compression.ZipFile]::ExtractToDirectory($zip,$cold)
    Check-Set (Get-Inventory $cold) $log.files 'archive'
    Run-Image build "$cold\station.exe" $cold "1`n" 0 $sequence
    Run-Image verify "$cold\station.exe" $cold "0`n" 0 $sequence
    Check-Set (Get-Products "$cold\bin") $base.station 'generation'
    $cc="$cold\bin\ccl.exe"
    Run-Image prep $cc "$cold\prep"
    $prep="$cold\prep\linked.exe"
    Confirm-Condition ((Get-Identity $prep) -ceq $base.loader) 'loader'
    foreach($kind in 'build','capture','trail'){
        $d="$cold\$kind"
        Copy-Input $cold $d source
        Run-Image "$kind-make" $prep $d ([IO.File]::ReadAllText("$d\make.ints")) 0 $built.calls["$kind-make"].stdout
        Run-Image "$kind-build" $cc $d
        $log.images[$kind]=Get-Identity "$d\linked.exe"
        Confirm-Condition ($log.images[$kind] -ceq $built.images[$kind]) 'cold image'
        if($kind -eq 'trail'){Copy-Input "$cold\capture" $d gold}
        $case=$cases[$kind]
        $prior=Get-Content "$repo\$($case[0])\result.json" -Raw|ConvertFrom-Json -AsHashtable
        Remember-World "$kind-before" $d
        Run-Image "$kind-demo" "$d\linked.exe" $d ([IO.File]::ReadAllText("$d\query.ints")) 0 $prior.calls[$case[1]].stdout
        Remember-World "$kind-after" $d
        $expected=@{}+$log.states["$kind-before"]
        if($kind -eq 'capture'){
            Confirm-Condition ([Convert]::ToHexString([IO.File]::ReadAllBytes("$d\gold")) -ceq $prior.tapes.link) 'history'
            $expected['gold']=Get-Identity "$d\gold"
        }
        Check-Set $expected $log.states["$kind-after"] $kind
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
