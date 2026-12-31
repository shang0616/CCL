param([string]$Run,[string]$Build)
. "$PSScriptRoot\support.ps1"
. "$PSScriptRoot\fixture.ps1"
function Alter-Last([byte[]]$data){
    $marker=$utf8.GetBytes('require(lines<32)')
    $pos=[Text.Encoding]::ASCII.GetString($data).LastIndexOf('require(lines<32)')
    Confirm-Condition ($pos -gt 0) 'controlled counterexample'
    $data[$pos+$marker.Length-3]=50
    $data[$pos+$marker.Length-2]=51
}
function Check-Fixture($name,$op,$code,$id=1,$epoch=7,$fault=0,$kind=''){
    $dir="$out\$name"
    New-Folder "$dir\add"
    $archive=New-ArchiveBytes $id
    $grant=[byte[]]@(76,71,49,$id,2,7,15)
    $inputBytes=[IO.File]::ReadAllBytes("$homeDir\tally\main.cclng")
    switch($name){
        stale {$grant[5]=6}
        wrong {$archive[4]=1}
        partial {$archive=[byte[]]$archive[0..($archive.Length-2)]}
        disabled {$grant[6]=13}
        onlyInput {$grant[6]=3}
        onlyBuild {$grant[6]=4}
        old {$inputBytes=Read-Old}
        short {$inputBytes=[byte[]]$inputBytes[0..($inputBytes.Length-2)]}
        changed {Alter-Last $inputBytes}
        blind {Alter-Last $inputBytes;Alter-Last $archive}
        divergent {[IO.File]::WriteAllBytes("$dir\built",[byte[]]@(1,2,3,4))}
        badpe {
            $pe=[Convert]::FromBase64String($comparison.product1)
            $pe[512]=$pe[512] -bxor 1
            [IO.File]::WriteAllBytes("$dir\built",$pe)
        }
    }
    if($name -ne 'unlicensed'){[IO.File]::WriteAllBytes("$dir\grant",$grant)}
    if($name -ne 'noarchive'){[IO.File]::WriteAllBytes("$dir\archive",$archive)}
    if($name -ne 'missing'){[IO.File]::WriteAllBytes("$dir\add\003",$inputBytes)}
    if($name -in 'swap','revoke'){
        Invoke-Decision $dir "$name-ok" 0 0 $id
        if($name -eq 'swap'){
            Alter-Last $inputBytes
            [IO.File]::WriteAllBytes("$dir\add\003",$inputBytes)
        }else{
            $grant[6]=1
            [IO.File]::WriteAllBytes("$dir\grant",$grant)
        }
    }
    Invoke-Decision $dir $name $op $code $id $epoch $fault $kind
    if($name -eq 'blind'){
        Confirm-Condition ((Get-Identity "$dir\built") -ceq $target.images.meter) 'dead range'
    }
}
Open-Latch $Run
try{
    Use-Stage $Build
    $comparison=Get-Content "$repo\v01\result.json" -Raw|ConvertFrom-Json -AsHashtable
    Check-Fixture unlicensed 1 1
    Check-Fixture stale 1 2
    Check-Fixture disabled 1 3
    Check-Fixture onlyInput 2 3
    Check-Fixture onlyBuild 0 3
    Check-Fixture noarchive 1 4
    Check-Fixture wrong 1 5
    Check-Fixture missing 1 6
    Check-Fixture old 1 7
    Check-Fixture short 1 7
    Check-Fixture changed 1 7 2
    Check-Fixture swap 1 7
    Check-Fixture revoke 1 3
    Check-Fixture partial 1 -1 1 7 2
    Check-Fixture readonly 1 -1 1 7 9 reader
    Check-Fixture divergent 1 8
    Check-Fixture badpe 3 8
    Check-Fixture absent 3 9
    # Deliberate trust boundary failure. Changed text outside meter's slice.
    Check-Fixture blind 1 11 2
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
