"""Sidecar oracle. Never imported by the planner. Uses archived data and a separate native tool."""
import subprocess
from pathlib import Path
from run import append,require,digest,get,rows,put
from launch import lab

def mapping(p):
    table={}
    for line in p.read_bytes().splitlines():
        tokens=line.split(b'#')[0].split()
        if not tokens:
            continue
        require(len(tokens)==2,'unexpected mapping')
        k,v=[int(t,16) for t in tokens]
        require(0<=k<256 and k not in table and 0<=v<=0x10ffff,'mapping bounds')
        table[k]=v
    return table

def cross(d,out):
    folder=lab.STORE/'pre-01'
    g=get(folder/'gate.json')
    for path,h in g['tools'].items():
        require(digest(Path(path).read_bytes())==h,'external tool')
    exe=next(k for k in g['tools'] if k.lower().endswith('.exe'))
    evidence=d/'iconv.jsonl'
    replay=iter(rows(evidence)) if d!=out else None
    result={}
    errors=[]
    for file,h in g['manifest'].items():
        p=folder/'tables'/file
        require(digest(p.read_bytes())==h,'external table')
        table=mapping(p)
        n=int(file[5:-4])
        allowed=sorted(table)
        missing=sorted(set(range(256))-table.keys())
        for values in [allowed]+[[x] for x in missing]:
            cmd=[exe,'-f',f'ISO-8859-{n}','-t','UTF-32LE']
            if replay is None:
                r=subprocess.run(cmd,input=bytes(values),capture_output=True,timeout=3)
                row=dict(cmd=cmd,src=values,status=r.returncode,out=r.stdout.hex(),err=r.stderr.hex())
                append(evidence,row)
            else:
                row=next(replay)
                require(row['cmd']==cmd and row['src']==values,'native transcript')
            if values==allowed:
                ok=row['status']==0 and row['out']==b''.join(table[x].to_bytes(4,'little') for x in values).hex()
            else:
                ok=row['status']!=0 and not row['out'] and bool(row['err'])
            if not ok:
                errors.append([n,'defined' if values==allowed else values])
        # Actual CPython decoder on the complete single-byte alphabet, after all interactions.
        observed=[]
        for x in range(256):
            try:
                actual=ord(bytes([x]).decode('iso8859_'+str(n)))
            except UnicodeDecodeError:
                actual=None
            if actual!=table.get(x):
                errors.append([n,x,actual,table.get(x)])
            observed.append(actual)
        put(out/f'decode{n}.json',observed)
        result[n]=table
    require(replay is None or next(replay,None) is None,'extra evidence')
    put(out/'differences.json',errors)
    require(not errors and len(result)==15,'native disagreement')
    return result

def verdict(table,x,raw,claim):
    if table is None or not raw or len(x)!=3:
        return False
    expected=[table.get(a) for a in x]
    ok=int(None not in expected)
    return raw[0]==ok==claim and (raw[1]==expected if ok else raw[1:3]==[expected.index(None),expected.index(None)+1])
