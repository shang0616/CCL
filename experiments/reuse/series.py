"""The host can store, replay and authorize. It never supplies any winning row."""
import json
from bench import digest, read, write, need
from inputs import opening, continuation, challenges


def widths(rows):
    active = {}
    for k, slot, _, value, *_ in rows:
        if k == 0:
            active[slot] = value
        if k == -1:
            del active[slot]
    return list(active.values())


def proof(call, memory, key, rows):
    out = call(key,'memory',memory(rows))
    need(out[-8:-4]==['200','1','5','0'] and out[-3]=='0', key, out)
    return int(out[-4])


def allowed(token, request, enabled):
    return enabled and token == request


def stream(call, memory, key, rows, start, past):
    # Caller validates entire output before accepting even its first prefix.
    tracks = []
    for mode in range(4):
        packet = [mode]+[w for row in rows for w in row]
        out = list(map(int,call(f'{key}/path/{mode}','watch',packet)))
        need(len(out)==len(rows)*5 and out[-1]!=900, key,mode,out)
        track = [out[i:i+5] for i in range(0,len(out),5)]
        if past:
            need(track[:start]==past[mode], 'old prefix changed',key,mode)
        tracks.append(track)
    need(tracks[0]==tracks[1]==tracks[2],key,tracks)
    log = []
    for n in range(start+1,len(rows)+1):
        now = rows[:n]
        frame = widths(now)
        name = f'{key}/{n}/'
        expected = int(call(name+'num','stats',frame)[3])
        state = proof(call,memory,name+'fact',now)
        choice = tracks[2][n-1]
        need(choice[-2:]==[expected,state],name,choice)
        if n==1:
            continue
        # The only authorized effect is a pure computation on a private buffer.
        ticket = (key,n,'buffer',1)
        need(not allowed((key,n-1,'buffer',1),ticket,True)
             and not allowed((key,n,'other',1),ticket,True)
             and not allowed(ticket,ticket,False), 'permission')
        need(allowed(ticket,ticket,True),ticket)
        actual = call(name+'consume','use',[choice[4],choice[3],*frame])
        need(actual not in (['E_BOUNDS'],['900']), name)
        wrong = tracks[3][n-1]
        shadow = call(name+'shadow','use',[wrong[4],wrong[3],*frame])
        log.append(dict(ticket=ticket,actual=actual,shadow=shadow))
    return dict(rows=rows,tracks=tracks,receipts=log)


def isolate(folder,call,memory):
    results = {}
    for name,(seed,edits) in challenges().items():
        capacity = int(call(name+'/seed','stats',widths(seed))[3])
        def probe(key,mask):
            chosen = seed+[r for i,r in enumerate(edits) if mask & (1<<i)]
            state = proof(call,memory,key+'/gate',chosen)
            result = call(key+'/copy','use',[state,capacity,*widths(chosen)])
            need(result!=['900'],key)
            return int(result==['E_BOUNDS'])
        full = (1<<len(edits))-1
        need(probe(name+'/initial',full)==1 and probe(name+'/base',0)==0,'no contrast',name)
        paths = []
        for policy in (0,1):
            feedback,tests = [],[]
            for i in range(len(edits)+1):
                key = f'{name}/{policy}/{i}'
                action,mask = map(int,call(key+'/ask','ask',[policy,len(edits),*feedback]))
                need(0<=mask<=full and action==int(i<len(edits)),key)
                if action:
                    tests.append(mask)
                    feedback.append(probe(key,mask))
                else:
                    need(mask==full or any(t==mask and v for t,v in zip(tests,feedback)),key)
            paths.append(dict(tests=tests,feedback=feedback,final=mask))
        # Try the repair on the isolated witness, with the original input and current guard.
        witness = paths[0]['final']
        cut = seed+[r for i,r in enumerate(edits) if witness & (1<<i)]
        state = proof(call,memory,name+'/repair/gate',cut)
        frame = widths(cut)
        width = int(call(name+'/repair/recompute','stats',frame)[3])
        fixed = call(name+'/repair/use','use',[state,width,*frame])
        need(state==1 and fixed not in (['0'],['900'],['E_BOUNDS']),'repair',name)
        results[name] = paths
    write(folder/'result.json',results)


def run(folder,call,stage,memory):
    base = folder.parent
    previous = {'open':'pre','resume':'open','isolate':'resume','audit':'isolate'}[stage]
    history = [json.loads(s) for s in (base/'usage.jsonl').read_bytes().splitlines()]
    record = next(p for p in history if p['stage']==previous)
    need(record['passed'], 'incomplete parent')
    if stage=='audit':
        from review import audit
        write(folder/'result.json',audit(base))
    elif stage=='isolate':
        isolate(folder,call,memory)
    else:
        if stage=='open':
            data = {k:stream(call,memory,k,v,0,None) for k,v in opening().items()}
        else:
            path = base/'open/result.json'
            need(digest(path)==read(base/'open/identity.json')['sha256'],'checkpoint')
            data = {}
            for k,old in read(path).items():
                prefix = old['rows']
                data[k] = stream(call,memory,k,prefix+continuation()[k],len(prefix),old['tracks'])
        dest = folder/'result.json'
        write(dest,data)
        write(folder/'identity.json',dict(sha256=digest(dest)))
