# One shared present. The source of historical positive support varies.
# Capture before introducing current changes. The claimant gets no past
# position label, and final support alone cannot distinguish the eight cases.
function Set-History($d,$name){
    New-Folder "$d\now"
    $path=4,1,7,3,0,6,5,2
    Set-Permit $d 8 3 2
    $level=if($name -eq 'link'){1}else{0}
    [IO.File]::WriteAllBytes("$d\job",[byte[]]@(4,0,$level))
    foreach($i in 0..7){
        $sign=0
        if($name -eq "past$i" -or ($name -eq 'link' -and $i -eq 5)){$sign=1}
        if($name -eq 'mask' -and $i -in 1,3){$sign=1}
        if($name -eq 'double' -and $i -in 2,6){$sign=if($i -eq 2){1}else{2}}
        $next=if($i -eq 7){16}else{$path[$i+1]}
        [IO.File]::WriteAllBytes(("$d\now\{0:d3}" -f $path[$i]),[byte[]]@($sign,$next,0,16))
    }
}
function Set-Present($d,$name,$origin){
    $key=if($name -in 'jump','stop'){'past5'}else{$name}
    $src="$origin\$key"
    New-Folder "$d\now"
    Set-Permit $d 8
    foreach($k in 'job','gold'){Copy-Input $src $d $k}
    foreach($i in 0..7){
        $id='{0:d3}' -f $i
        Copy-Input $src $d "now/$id" "copy/$id"
        $v=[IO.File]::ReadAllBytes("$src\now\$id")
        if($name -in 'jump','link','stop'){
            if($i -eq 1){$v[1]=if($name -eq 'stop'){16}else{6}}
        }elseif($name -ne 'mask' -or $i -eq 1){$v[0]=0}
        [IO.File]::WriteAllBytes("$d\now\$id",$v)
    }
}
