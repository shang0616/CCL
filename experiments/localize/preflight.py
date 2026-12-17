from pathlib import Path
from shutil import which
import subprocess,json
from launch import BASE,earlier
from run import get,put,rows,digest,check_seal,require
wire=earlier('audit')
SEALS=['6e826ae75c312b0316c000199b249a62f18668ff0389c9e3869b8cb57ff9fd0a',
       '7f94d6a5dd0ce9de0e689c10ec2811b3637b7c3507abeb57dabecc2555d01386',
       'f5eb310420158501624a7927d20115bb79fcce60d24b8d7e9f65a37dbab24038',
       '93e03834442e690e7065f50da0aa634e5d547682a865b0ac2a5474f0e72cda5b']
JS="""const fs=require('fs');
let data=JSON.parse(fs.readFileSync(0,'utf8'));
let out=data.map(([a,b,c])=>{
    try { new Uint8Array(b).set(new Uint8Array(a),c); return 1; }
    catch(e){if(e instanceof RangeError)return 0;throw e;}
});process.stdout.write(JSON.stringify(out));"""
def node(points):
    app=Path(which('node')).resolve()
    r=subprocess.run([str(app),'-e',JS],input=json.dumps(points).encode(),capture_output=True,timeout=12)
    require(r.returncode==0 and not r.stderr,'alternate writes')
    bits=json.loads(r.stdout)
    require(len(bits)==len(points) and set(bits)<={0,1},'node')
    return dict(exe=str(app),sha=digest(app.read_bytes()),source=JS,x=points,bits=bits)

def parents():
    for batch,h in zip(('pre-01','dev-01','public-01','verify-01'),SEALS):
        d=BASE/batch
        require(digest((d/'seal.json').read_bytes())==h,'parent seal')
        check_seal(d)
    pairs=[]
    stimuli=set()
    observed={}
    for mode in ['dev-01','public-01']:
        d=BASE/mode
        ledger,_=wire.facts(d,wire.wires(d))
        for row in rows(d/'paths.jsonl'):
            key=row['world']
            data=get(d/('base'+key[1:].split('m')[0]+'.json'))
            name=data['task']
            record=observed.setdefault(name,{})
            for x,r in data['prefix']:
                record[tuple(x)]=r[0]
            seen=[]
            for e in row['trail']:
                if 'value' in e:
                    x=e['output'][2:]
                    ref=ledger.pop(e['receipt'])
                    require(ref[1:]==[int.from_bytes(bytes(x),'big'),e['value']] and
                            e['value']==e['raw'][0],'old feedback')
                    stimuli.add(tuple(x))
                    require(record.setdefault(tuple(x),e['value'])==e['value'],'inconsistent history')
                    seen.append((x,e['value'],e['receipt']))
            if row['hold']:
                require(seen[-1][:2]==seen[-2][:2] and seen[-1][1]==0
                        and all(b for x,b,r in seen[:-2]),'repeat')
                bad=seen[-1][0]
                anchor=row['hold'][0]
                require(record[tuple(anchor)]==1,'old support')
                for good,_,root in [(anchor,1,'anchor')]+seen[:-2]:
                    require(all(a!=b for a,b in zip(good,bad)),'positions')
                    pairs.append(dict(task=name,source=mode,world=key,positive=root,
                              negative=[r for x,b,r in seen[-2:]],a=good,b=bad))
        require(not ledger,'unused')
    return pairs,stimuli,observed

def check(d):
    pairs,stimuli,records=parents()
    xs=[]
    for r in pairs:
        for mask in range(8):
            xs.append([r['b'][j] if mask & (1<<j) else r['a'][j] for j in range(3)])
    raw=node([x for i,x in enumerate(xs) if pairs[i//8]['task']=='offset'])
    put(d/'native.json',raw)
    other=iter(raw['bits'])
    multi=joint=suppressed=0
    for i,r in enumerate(pairs):
        if r['task']=='offset':
            bits=[next(other) for _ in range(8)]
        else:
            tab=get(BASE/'public-01'/('decode'+r['task'].split('_')[-1]+'.json'))
            bits=[int(all(tab[v] is not None for v in x)) for x in xs[i*8:i*8+8]]
        require(bits[0]==1 and bits[7]==0,'anchor validation')
        passed=sum(bits[j] for j in (1,2,4))
        joint+=int(passed==3)
        multi+=int(passed<=1)
        suppressed+=int(any(not bits[m] and bits[m|k] for m in range(8) for k in (1,2,4)))
    put(d/'gate.json',dict(count=len(pairs),distinct=len(stimuli),joint=joint,multiple=multi,suppressed=suppressed))
    require(joint and multi and suppressed,'no contrast')
