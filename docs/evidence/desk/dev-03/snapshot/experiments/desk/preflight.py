from launch import parent,lab
from run import put,get,require,digest

def check(d):
    base=parent()
    require(base['passed'] and base['silent_side_change_errors'],'guard motivation')
    checked=get(lab.ROOT/'docs/evidence/sensebook/public-01/start.json')['files']
    require(digest(lab.APP.read_bytes())==checked['examples/sensebook/main.cclng'],'same core')
    cases=[['X甲X|X乙X','X甲Y|X乙X','X甲X|Y乙X'],['|XX','|XY','|XY'],['|XXX','|XYX','|XXY']]
    for text,*targets in cases:
        for y in targets:
            require(y.replace('Y','X')==text and y.count('Y')==1,'witness')
    put(d/'witness.json',cases)
