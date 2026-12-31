# Read the previous generation only through approved paths. No candidate is
# used to check its own initial acceptability.
$prior=Get-Content "$repo\b03\result.json" -Raw|ConvertFrom-Json -AsHashtable
$known="$homeDir\target\station\b03\first"
$auditor="$known\bin\audit.exe"
$exported=(13..40|ForEach-Object {"$_`n"}) -join ''
function Test-Same($a,$b,$why){
    Confirm-Condition ($a.Count -eq $b.Count) "$why count"
    foreach($key in $a.Keys){Confirm-Condition ($a[$key] -ceq $b[$key]) "$why $key"}
}
function New-Parent($label){
    $dest="$out\$label"
    foreach($k in $prior.initial.Keys){Copy-Input $known $dest $k}
    Test-Same (Get-Inventory $dest) $prior.initial 'parent'
    foreach($sub in 'bin','src','try'){New-Folder "$dest\$sub"}
    return $dest
}
function Test-Authority{
    Test-Same (Get-Products "$known\bin") $prior.products 'accepted tools'
    $a=[IO.File]::ReadAllBytes("$known\bin\station.exe")
    $b=[IO.File]::ReadAllBytes($auditor)
    $site=-1
    Confirm-Condition ($a.Length -eq $b.Length) 'pair sizes'
    for($i=0;$i -lt $a.Length;$i++){
        if($a[$i] -ne $b[$i]){
            Confirm-Condition ($site -lt 0 -and $a[$i] -eq 2 -and $b[$i] -eq 43) 'unexpected ABI delta'
            $site=$i
        }
    }
    Confirm-Condition ($site -gt 512 -and [Convert]::ToHexString($a[($site-5)..($site-1)]) -ceq '48817C2418') 'missing grant'
    $log.grant=[ordered]@{site=$site;parent=[Convert]::ToHexString($a[($site-5)..($site+5)]);audit=[Convert]::ToHexString($b[($site-5)..($site+5)])}
    $log.reads=[ordered]@{}
}
function Test-Closed($tag,$dir,$cmd,$code,$expected=$null,$exe=$auditor){
    $before=Get-Inventory $dir
    Invoke-Probe $tag $exe $dir "$cmd`n" $code $expected
    $after=Get-Inventory $dir
    $log.reads[$tag]=@{before=$before;after=$after}
    Test-Same $before $after "changed $tag"
}
function Test-Export($dir,$name){
    Invoke-Probe $name "$dir\station.exe" $dir "2`n" 0 $exported
    Test-Same (Get-Inventory "$dir\src") $prior.units 'export'
    Test-Capsule "$dir\source" "$dir\src"
}
