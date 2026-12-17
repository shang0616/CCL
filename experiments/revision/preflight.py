from launch import BASE
from run import get,rows,require,digest,put,check_seal
from operations import perform,relay,at

def historical():
    require(digest((BASE/'seal.json').read_bytes())=='b1dc4901bb688aba0f3bd2e7e42d45ba1eadf7d079565b5cfb7d21392bf34516','parent')
    check_seal(BASE)
    data=get(BASE/'draw.json')
    trace=rows(BASE/'trace.jsonl')
    runs=rows(BASE/'calls.jsonl')
    paths=[]
    temporal=[]
    for i,case in enumerate(data):
        raw=case['raw']
        rec=[x for x in trace if x['world']=='c'+str(i)][-1]
        state,index,*_=rec['choice']
        if case['family']=='calendar' and len(raw['rules'])>6 and state==1:
            def minutes(j):
                k=raw['domains'][j][index//(3**j)%3]
                return int(raw['entities'][str(k)][1:-2])
            temporal.append([i,minutes(0),minutes(1)])
        if case['family']=='new' and state==4:
            import base64,json
            call=runs[rec['call']-1]['raw'][0]
            bits=list(map(int,json.loads(base64.b64decode(call['stdout64']))['output']))
            gaps=[]
            for _ in range(27):
                n=bits.pop(0)
                if n>=0:
                    gaps.append(bits[:n])
                    del bits[:n]
            require(len(gaps)==1 and len(gaps[0])==2 and bits==rec['choice'],'private branch')
            paths.append(dict(i=i,needs=gaps[0],directory=raw['registry'],reality=raw['reality']))
    return temporal,paths

def check(d):
    temporal,paths=historical()
    readings=[]
    for row in paths:
        visible=[(p*1024+x*32+y,b) for p,x,y,b in row['reality']
                 if p*1024+x*32+y in row['needs'] and any(a==p and left in (0,x) and ok
                    for a,left,o,ok in row['directory'])]
        require(len(visible)==1,'partial')
        readings.append(visible[0][1])
    checkcases=[[2,2,1],[1,1,1],[1,2,1],[1,2,2]]
    products=[[v,perform(at,v),perform(relay,v)] for v in checkcases]
    put(d/'gate.json',dict(times=temporal,paths=paths,checks=products,visible=readings))
    require(len(temporal)==13 and sum(a>=b for i,a,b in temporal)==3,'order')
    require(sorted(readings)==[0,0,0,1,1,1],'coverage')
    require([(u[0],v[0]) for _,u,v in products]==[(0,0),(0,1),(1,0),(1,1)],'discrimination')
