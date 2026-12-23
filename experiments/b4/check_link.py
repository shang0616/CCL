"""Reconstruct the source and the image handed between processes from saved bytes."""
import json
import sys
from review import BASE, ROOT, classify, inputs, numbers, oracle, parts, read, require, unpack


def verify():
    d = BASE/'link-01'
    states = read(d/'rows.json')
    calls = {}
    direct = {}
    native = {}
    for row in inputs(d):
        name = row['name'].split('/')[1]
        raw = unpack(row)
        if row['role']=='native':
            fields = numbers(raw['stderr'])
            native[name] = (numbers(raw['image']),numbers(raw['source']),fields[:4]+numbers(raw['stdout']))
            continue
        req = numbers(raw['request.txt'])
        report = json.loads(raw['stdout'])
        out = list(map(int,report['output']))
        require(not report['fault'] and out[:4]==states[row['name']]['state'],name)
        if row['role']=='s0-machine':
            code = req[5:5+req[3]]
            data = req[5+req[3]:]
            require(out==oracle.replay(code,data,8,req[1],req[2],req[4])[0],name)
            direct[name] = (code,data,out)
        else:
            require(row['role']=='s0-checked' and classify(req)==out,name,'source execution')
            calls[name] = (*parts(req),out)
    require(len(calls)==9 and direct==native and set(native)=={'read-a','read-z'},'coverage')
    t = numbers((ROOT/'docs/evidence/b2d/public-01/table.words').read_bytes())
    src = numbers((ROOT/'examples/b2d/table.ma').read_bytes())
    edges = [('start-a','emit-a'),('start-z','emit-z'),('emit-a','read-a'),
             ('emit-z','read-z'),('start-z','mask'),('mask','masked')]
    for parent,child in edges:
        s,i,data,receipt = calls[parent]
        require(receipt[0]==0 and (data,receipt[4:])==calls[child][:2],parent,child)
    for key in ['start-a','start-z']:
        require(calls[key][:2]==(src,t),key,'initial')
    require(calls['swap'][0]==calls['emit-a'][0] and calls['swap'][1]==calls['emit-z'][1]
            and calls['swap'][3]==calls['read-z'][3]==[9,0,0,0],'rejection')
    def diff(a,b):
        return [[k,x,y] for k,(x,y) in enumerate(zip(a,b,strict=True)) if x!=y]
    deltas = [diff(calls['emit-a'][0],calls['emit-z'][0]),
              diff(calls['emit-a'][1],calls['emit-z'][1]),diff(calls['read-a'][1],calls['read-z'][1])]
    require(deltas==[[[406,2,1]],[[335,2,1]],[[3,2,4]]],'intervention',deltas)
    for key in direct:
        require(direct[key][:2]==calls[key][1:3] and direct[key][2][0]==0,key,'comparison')
    require(calls['read-a'][3]==direct['read-a'][2]==calls['masked'][3] and
            direct['read-a'][2][4:]==[37] and direct['read-z'][2][4:]==[] and
            calls['read-a'][1]==calls['masked'][1] and calls['read-a'][0]!=calls['masked'][0],
            'hidden by name')
    return dict(edges=list(map(list,edges)),deltas=deltas,checked={k:v[3][:4] for k,v in calls.items()},
                direct={k:v[-1] for k,v in direct.items()},trusted_source_required=True)


if __name__=='__main__':
    path = BASE/'link-review.json'
    if sys.argv[1:]==['--record'] and not path.exists():
        from experiments.e1.v1.meter import Meter
        meter = Meter()
        try:
            result = verify()
            with path.open('x',encoding='utf8') as f:
                json.dump(result,f,indent=2)
                f.write('\n')
        finally:
            with (BASE/'audit-meter.jsonl').open('a',encoding='utf8') as f:
                print(json.dumps(meter.sample()),file=f)
    else:
        result = verify()
        require(read(path)==result,'drift')
    print(result)
