# External fixed environments. Quadruples encode two (report,next) pairs.
# Two distinct propagation structures. No exposure of changes to the selector.
function Set-Trail($d,$case){
    if($case -lt 4){
        # 0,1 share 4 -> 6 in lane zero. 2 -> 4 -> 7 in lane one.
        # 3 -> 5 -> 7 in lane one. The reports at 6 and 7 have different signs.
        $rows=@((0,4,0,16),(0,4,0,16),(0,16,0,4),(0,16,0,5),
                (0,6,0,7),(0,16,1,7),(1,16,0,16),(0,16,2,16))
        $jobs=@((0,0),(1,0),(2,1),(3,1))
        $truth=@((1,0),(1,0),(0,1),(1,1))
    }else{
        # Early conflict in 5 -> 1 -> 0. 6 -> 2 -> 0 and 6 -> 3 -> 7
        # use different lanes. A fourth path initially has no support.
        $rows=@((1,16,0,16),(2,0,0,16),(0,0,0,16),(0,16,0,7),
                (0,16,0,1),(1,1,0,16),(0,2,0,3),(0,16,1,16))
        $jobs=@((5,0),(6,0),(6,1),(4,1))
        $truth=@((1,1),(1,0),(1,0),(0,0))
    }
    [IO.File]::WriteAllBytes("$d\permit",[byte[]](@(69,1,9,4,8,8)+@(2)*8))
    foreach($i in 0..7){Save-Port $d copy $i $rows[$i]}
    switch($case){
        0 {$rows[4][1]=16}
        1 {$rows[7][2]=1}
        2 {$rows[2][3]=5}
        3 {$rows[0][0]=2; $rows[5][2]=0}
        4 {$rows[1][0]=0}
        5 {$rows[6][3]=1}
        6 {$rows[0][0]=2; $rows[4][2]=1}
        7 {$rows[3][2]=3}
    }
    foreach($i in 0..7){Save-Port $d now $i $rows[$i]}
    foreach($j in 0..3){
        Save-Port $d job $j $jobs[$j]
        Save-Port $d gold $j $truth[$j]
    }
}
