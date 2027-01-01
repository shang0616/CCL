param([Parameter(Mandatory)][string]$Run,[ValidateSet('generate','compile','execute')][string]$Stage,
      [string]$Build='b01',[string]$From)
. "$PSScriptRoot\support.ps1"
function Confirm-Unit([byte[]]$bytes,$family){
    # Only a closed grammar of ordinary constant functions and arithmetic.
    $text=[Text.Encoding]::ASCII.GetString($bytes)
    $rule=if($family -eq 'digits'){'[xyz]'}else{'[skp]'}
    $pat="fn ($rule)\(\) -> I64:\n    return [1239]\n"
    $body=if($family -eq 'digits'){'100\*\1\(\)\+10\*\2\(\)\+\3\(\)'}else{'\1\(\)\+\2\(\)\+\3\(\)'}
    Confirm-Condition ($text -cmatch ("\A"+$pat*3+"fn main\(\):\n    print\("+$body+"\)\n\z")) 'grammar'
    Confirm-Condition ($Matches[1] -cne $Matches[2] -and $Matches[2] -cne $Matches[3] -and $Matches[1] -cne $Matches[3]) 'names'
}
Open-Rebind $Run
try{
    $log.stage=$Stage
    $root="$homeDir\target\rebind"
    $built=Get-Content "$repo\$Build\result.json" -Raw|ConvertFrom-Json -AsHashtable
    $actor="$root\$Build\lab\linked.exe"
    $cc="$root\$Build\seed\bin\ccl.exe"
    Confirm-Condition ($built.ok -and (Get-Identity $actor) -ceq $built.images.lab -and (Get-Identity $cc) -ceq $base.station['ccl.exe']) 'build'
    if($Stage -ne 'generate'){
        $origin=Get-Content "$repo\$From\result.json" -Raw|ConvertFrom-Json -AsHashtable
        Confirm-Condition ($origin.ok -and $From -cmatch '^v[0-9]{2}$') 'parent'
    }else{
        # The ABI distinguishes an absent row from an absent directory.
        New-Folder "$out\empty\item"
        Run-Image absent $actor "$out\empty" "741`n6`n" 0 "745`n"
        Run-Image invalid $actor "$out\empty" "742`n7`n" 0 "745`n"
    }
    foreach($family in 'digits','sum'){
        $d="$out\$family"
        New-Folder $d
        if($Stage -eq 'generate'){
            Copy-Input rebind $d "$family.cclng" sample
            Run-Image $family $actor $d "740`n6`n"
            $wire=[int[]]($log.calls[$family].stdout.TrimEnd().Split("`n"))
            Confirm-Condition ($wire[0] -eq 743) 'frame'
            $at=1
            foreach($i in 0..23){
                $n=$wire[$at];$at++
                Confirm-Condition ($n -gt 0 -and $n -lt 512 -and $at+$n -le $wire.Count) 'length'
                $src=[byte[]]$wire[$at..($at+$n-1)]
                Confirm-Unit $src $family
                $at+=$n
                $name='{0:d3}' -f $i
                New-Folder "$out\units\$family\$name"
                [IO.File]::WriteAllBytes("$out\units\$family\$name\a",$src)
            }
            Confirm-Condition ($at -eq $wire.Count) 'end'
            $log.states[$family]=Get-Inventory "$out\units\$family"
            continue
        }
        New-Folder "$d\item"
        if($Stage -eq 'compile'){
            $units="$root\$From\units\$family"
            Check-Set (Get-Inventory $units) $origin.states[$family] 'source units'
            foreach($i in 0..23){
                $name='{0:d3}' -f $i
                $project="$out\work\$family\$name"
                Copy-Input "$units\$name" $project a
                Confirm-Unit ([IO.File]::ReadAllBytes("$project\a")) $family
                [IO.File]::WriteAllText("$project\plan","0 1`n")
                Run-Image "$family-$name" $cc $project
                Copy-Input $project "$d\item" linked.exe $name
            }
            $op=741
            Run-Image "$family-cut" $actor $d "741`n2`n"
        }else{
            $units="$root\$From\$family"
            Check-Set (Get-Inventory $units) $origin.states[$family] 'compiled images'
            foreach($i in 0..23){
                $name='{0:d3}' -f $i
                $project="$out\work\$family\$name"
                Copy-Input "$units\item" $project $name linked.exe
                $tag="$family-$name"
                Run-Image $tag "$project\linked.exe" $project
                $word=$log.calls[$tag].stdout
                Confirm-Condition ($word -cmatch '\A[0-9]+\n\z') 'integer'
                [IO.File]::WriteAllText("$d\item\$name",$word)
            }
            $op=742
        }
        $log.states[$family]=Get-Inventory $d
        Run-Image $family $actor $d "$op`n6`n"
        Check-Set (Get-Inventory $d) $log.states[$family] 'immutable'
    }
    $log.ok=$true
}catch{$log.failure=$_.Exception.Message;$log.where=$_.ScriptStackTrace;throw}finally{Close-Run}
