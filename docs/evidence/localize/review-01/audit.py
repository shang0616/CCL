"""Independent reconstruction using sets of changed positions, archived mappings and typed arrays."""
from collections import defaultdict,Counter
from itertools import product,permutations,chain
from launch import earlier,BASE,lab
from preflight import node
from run import require,get,put,rows
wire=earlier('audit')
bits=[frozenset(i for i,c in enumerate(f'{k:03b}'[::-1]) if c=='1') for k in range(8)]
methods=['unchanged','blanket','single','up','full']
def mix(r,k,x):
    return tuple(r['b'][i] if i in bits[k] else x[i] for i in range(3))

def source():
    seen=defaultdict(set)
    points=set()
    cases=[]
    for batch in ('dev-01','public-01'):
        d=BASE/batch
        for tape in rows(d/'paths.jsonl'):
            w=tape['world']
            base=get(d/('base'+w[1:w.index('m')]+'.json'))
            name=base['task']
            seen[name].update(tuple(x) for x,v in base['prefix'])
            t=[r for r in tape['trail'] if 'raw' in r]
            seen[name].update(tuple(r['output'][2:]) for r in t)
            points.update(tuple(r['output'][2:]) for r in t)
            if tape['trail'][-1]['output'][1]==3:
                anchor=base['prefix'][t[0]['output'][0]][0]
                for x,key in [(anchor,'anchor')]+[(e['output'][2:],e['receipt']) for e in t if e['raw'][0]]:
                    cases.append(dict(a=x,b=t[-1]['output'][2:],task=name,source=batch,world=w,
                                      positive=key,negative=[e['receipt'] for e in t[-2:]]))
    return cases,points,seen

def external(d,out,cases):
    data={}
    answers={}
    for name in sorted({r['task'] for r in cases}):
        a=get(d/(name+'.json'))
        data[name]={tuple(x):b for *x,b,kind in a}
        require(len(a)==len(data[name]),'duplicate')
        keys=set(data[name])
        for case in cases:
            if case['task']==name:
                keys.update(mix(case,k,case['a']) for k in range(8))
        if name=='offset':
            native=node([list(x) for x in sorted(keys)]) if d==out else get(d/'node.json')
            require(native['x']==[list(x) for x in sorted(keys)] and
                    native['sha']==get(lab.STORE/'pre-01/native.json')['sha'],'native identity')
            put(out/'node.json',native)
            truth=dict(zip(sorted(keys),native['bits']))
            require(all(truth[x]==int(x[0]+x[2]<=x[1]) for x in keys),'native disagreement')
        else:
            n=name.split('_')[1]
            table={}
            for line in (BASE/f'pre-01/tables/8859-{n}.TXT').read_bytes().splitlines():
                parts=line.partition(b'#')[0].split()
                if parts:
                    table[int(parts[0],16)]=int(parts[1],16)
            require([table.get(i) for i in range(256)]==get(BASE/f'public-01/decode{n}.json') and
                    get(BASE/'public-01/differences.json')==[],'archive cross check')
            truth={x:int(all(b in table for b in x)) for x in keys}
        require(all(v==truth[x] for x,v in data[name].items()),'common error')
        answers[name]=truth
    return data,answers

def derive(r,events):
    known={bits[0]:1,bits[7]:0}
    for e in events:
        require(bits[e['m']] not in known,'duplicate root')
        known[bits[e['m']]]=e['value']
    def priority(s):
        if len(s)==1:
            return 1
        return 3 if any(not b and z<s for z,b in known.items()) else 2
    phase,k=min([(priority(s),j) for j,s in enumerate(bits) if s not in known] or [(4,0)])
    ans=dict(mask=k,phase=phase,x=list(mix(r,k,r['a'])),facts=[known.get(s,-1) for s in bits])
    for key in ['minimum','single','up','rescue']:
        ans[key]=[]
    for s in bits:
        strict=[known.get(z,-1) for z in bits if z<s]
        minimum=0 if known.get(s)==1 or 0 in strict else (-1 if -1 in strict or s not in known else 1)
        ans['minimum'].append(minimum)
        for key in ('single','up'):
            cert=[known.get(z,-1) for z in bits if z<=s and (key=='up' or len(z)==1)]
            ans[key].append(0 if 0 in cert else (-1 if -1 in cert else 1))
        ans['rescue'].append(sum((2**i) for i in range(3) if i not in s and known.get(s)==0
                                  and known.get(s|{i})==1))
    return ans

def same(tape,result,call,key,item,hist):
    kind,name,v,lines,_=tape.pop(call)
    frame=[*item['a'],*item['b'],len(hist),*chain.from_iterable((e['m'],e['value']) for e in hist)]
    a=derive(item,hist)
    fields=['x','facts','minimum','single','up','rescue']
    values=[a['mask'],a['phase'],*chain.from_iterable(a[k] for k in fields)]
    require(name==key and kind=='locate' and v==frame and list(map(int,lines))==values and
            result==dict(a,call=call),'decision or state')

def score(name,patterns,targets):
    return {m:dict(tp=sum(not y and not patterns[m][k] for k,y in targets),
                   harm=sum(y and not patterns[m][k] for k,y in targets),
                   miss=sum(not y and patterns[m][k] for k,y in targets),
                   kept=sum(y and patterns[m][k] for k,y in targets)) for m in methods}

def review(d,out,dev):
    calls=wire.wires(d)
    ledger,tokens=wire.facts(d,calls)
    changes=rows(d/'changes.jsonl')
    rev=rows(d/'revisions.jsonl')
    cases=get(d/'cases.json')
    if not dev:
        original,points,past=source()
        require(cases==original and len(cases)==25,'cohort')
        data,answers=external(d,out,cases)
        pool={x for orig in points for x in permutations(orig)}
        for r in cases:
            past[r['task']].update(mix(r,k,r['a']) for k in range(8))
    else:
        answers={'relay':{x:int(x[0]<=x[1]<=x[2]) for r in cases
                          for x in (mix(r,k,r['a']) for k in range(8))}}
    groups=defaultdict(lambda:defaultdict(lambda:defaultdict(Counter)))
    report=[]
    for i,r in enumerate(cases):
        w=f'p{i}'
        task=r['task']
        family='write' if task in ('offset','relay') else 'decode'
        saved=get(d/(w+'.json'))
        require(saved['task']==r and len(saved['book'])==6,'lineage')
        hist=saved['book']
        allsteps=[e['plan'] for e in hist]+[saved['final']]
        actual=[answers[task][mix(r,k,r['a'])] for k in range(8)]
        for j,step in enumerate(allsteps,1):
            same(calls,step,step['call'],w+'/step'+str(j),r,hist[:j-1])
            if j==7:
                break
            e=hist[j-1]
            m=e['m']
            x=mix(r,m,r['a'])
            name=f'{w}/teach/{j}'
            require(step['mask']==m and list(x)==step['x'] and e['root']==name and e['value']==e['raw'][0]==actual[m]
                    and ledger.pop(name)==[j,x[0]*65536+x[1]*256+x[2],actual[m]]
                    and tokens.pop(name)['ticket'] and changes.pop(0)==dict(case=i,version=j,entry=e),'root')
        final=allsteps[-1]
        require(actual==final['facts'],'local outcome')
        lost=0
        for e in hist:
            row=rev.pop(0)
            b=row['state']
            require(row['case']==i and row['withdraw']==e['root'],'withdrawal')
            same(calls,b,b['call'],w+'/revoke'+str(e['m']),r,[h for h in hist if h!=e])
            require(b['facts'][e['m']]==-1 and all(b['facts'][k]==actual[k] for k in range(8) if k!=e['m']),
                    'collateral loss')
            lost+=sum(a==1 and v!=1 for a,v in zip(final['minimum'],b['minimum']))
        back=rev.pop(0)
        same(calls,back['restore'],back['restore']['call'],w+'/recover',r,hist)
        require(back['case']==i and dict(back['restore'],call=final['call'])==final,'recovery')
        cheap=next(k for k,v in enumerate(allsteps) if v['phase']>=3)
        patterns=dict(unchanged=[1]*8,blanket=[0]*8,single=allsteps[3]['single'],up=allsteps[cheap]['up'],
                      full=final['facts'])
        require(all(v in (0,1) for q in patterns.values() for v in q),'unknown')
        local=score(task,patterns,[(k,actual[k]) for k in range(1,7)])
        targets={}
        if not dev:
            table=data[task]
            for bg in pool:
                if not table[bg] or any(x==y or x==z for x,y,z in zip(bg,r['a'],r['b'])):
                    continue
                for k in range(1,7):
                    new=mix(r,k,bg)
                    if new not in past[task]:
                        targets[new]=(k,table[new])
            require(targets,'no transfer cases')
        transfer=score(task,patterns,list(targets.values()))
        costs=dict(unchanged=0,blanket=0,single=3,up=cheap,full=6)
        for group in (family,'all'):
            for m in methods:
                for key,metric in [('local',local),('transfer',transfer)]:
                    groups[group][key][m].update(metric[m],cost=costs[m])
        report.append(dict(task=task,i=i,minimum=[j for j,b in enumerate(final['minimum']) if b],
              reverse=sum(n.bit_count() for n in final['rescue']),local=local,transfer=transfer,
              up_cost=cheap,lost=lost,targets=len(targets)))
    require(not any([ledger,tokens,calls,changes,rev]),'coverage')
    keep=not dev and any(r['local']['single']['miss'] for r in report) and any(r['reverse'] for r in report)
    promotion={} if dev else {m:all(g['transfer'][m]['harm']==g['transfer'][m]['miss']==0 and
                        g['transfer'][m]['tp'] for g in groups.values()) for m in ['single','up','full']}
    put(out/'score.json',dict(groups=groups,cases=report,local=keep,transfer=promotion))
    if out!=d:
        require((out/'score.json').read_bytes()==(d/'score.json').read_bytes(),'drift')
