"""Read-only audit of a B1 public batch. No runner, executable or generated decoder is imported."""
from base64 import b64decode
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import gzip
import json
import sys


def require(condition, *why):
    if not condition:
        raise ValueError(why)


def words(blob):
    return [int(v) for v in blob.splitlines()]


def well_formed(body):
    """Match operand roles, including unused fields in unexecuted instructions."""
    if len(body) not in range(4, 513, 4) or body[-4] != 4:
        return False
    domains = {'r':range(16), 'i':range(-2**31, 2**31), 't':range(len(body)//4), 'z':(0,)}
    roles = {0:'riz', 1:'rrz', 2:'rrr', 3:'rrt', 4:'rzz'}
    for k in range(0, len(body), 4):
        op = body[k]
        if op not in roles or any(body[k+j] not in domains[rule]
                                  for j, rule in enumerate(roles[op], 1)):
            return False
    return True


def explain(frame, path, ops):
    # Check each recorded transition, without using either executable as an oracle.
    if (len(frame) < 3 or frame[0] != 3 or frame[1] not in range(8193)
            or frame[2] < 0 or len(frame)-3-frame[2] not in range(601)
            or any(v not in range(-2**31, 2**31) for v in frame[3:])):
        return [1, 0, -1, 0]
    _, fuel, length, *words_ = frame
    body, data = words_[:length], words_[length:]
    if not well_formed(body):
        return [2, 0, -1, 0]
    regs = [len(data)] + [0]*15
    want = 0
    for tick, pc in enumerate(path, 1):
        require(tick <= fuel and pc == want, 'fetch', tick, pc, want)
        op, a, b, c = body[4*pc:4*pc+4]
        ops[op] += 1
        want = pc + 1
        if op == 4:
            return [0, regs[a], pc, tick]
        if op == 3:
            if regs[b] > regs[a]:
                want = c
        elif op == 1:
            if regs[b] not in range(len(data)):
                return [3, 0, pc, tick]
            regs[a] = data[regs[b]]
        elif op == 0:
            regs[a] = b
        else:
            regs[a] = sum(regs[k] for k in (b,c))
            if regs[a] not in range(-2**31, 2**31):
                return [4, 0, pc, tick]
    require(len(path) == fuel, 'premature stop')
    return [5, 0, want, fuel]


def audit(location):
    folder = Path(location)
    for name, expected in json.loads((folder/'inputs.json').read_bytes()).items():
        require(sha256((folder/'snapshot'/(Path(name).name+'.txt')).read_bytes()).hexdigest()
                == expected, 'snapshot', name)
    rows = json.loads((folder/'rows.json').read_bytes())
    book = {r['name']:r for r in rows}
    require(len(book) == len(rows), 'duplicate')
    groups = defaultdict(list)
    roles, status, ops, check, wall = (Counter() for _ in range(5))
    for seq, line in enumerate(gzip.open(folder/'processes.jsonl.gz'), 1):
        r = json.loads(line)
        require(r['seq']==seq and r['code']==0, 'process', seq)
        for key in ('input','stdout','stderr'):
            r[key] = b64decode(r[key], validate=True)
        roles[r['role']] += 1
        wall[r['role']] += r['wall_ns']
        groups[r['name']].append(r)
    require([r['role'] for r in groups.pop('gcc')]==['version','compile'], 'build')
    baseline = words((folder/'self-frame.txt').read_bytes())
    checker = baseline[3:3+baseline[2]]
    require(checker==baseline[3+baseline[2]:] and well_formed(checker), 'self copy')
    pairs = {}
    built = refused = fetched = 0
    witnessed = set()
    for name, group in groups.items():
        req = None
        if group[0]['role']=='builder':
            a,b,*group = group
            require(a['dir']!=b['dir'] and a['input']==b['input'] and a['stdout']==b['stdout']
                    and all(t['role']=='builder' and b'live_buffers=0, live_bytes=0' in t['stderr']
                            for t in (a,b)), name,'generation')
            req = words(a['input'])
            if not group:
                require(name.startswith('bad-request-') and words(a['stdout'])==[1,0,-1,0],
                        name, 'refusal')
                refused += 1
                continue
            require(a['stdout']==group[0]['input'],name,'forwarding')
            built += 1
        require([t['role'] for t in group]==['interpreter','interpreter','independent']
                and len({t['input'] for t in group})==1 and len({t['dir'] for t in group})==3
                and group[-1]['empty_path'], name,'execution')
        trace = words(group[-1]['stdout'])
        for r in group[:2]:
            receipt = json.loads(r['stdout'])
            require(receipt['fault'] is None and receipt['stats']['live_buffers']==0
                    and receipt['stats']['live_bytes']==0 and list(map(int,receipt['output']))==trace,
                    name,'cross-check')
        path, tail = trace[:-4], trace[-4:]
        raw = group[0]['input']
        frame = words(raw)
        require(explain(frame,path,ops)==tail and len(path)==tail[-1],name,'trace')
        rec = book[name]
        witnessed.add(name)
        require(sha256(raw).hexdigest()==rec['frame_sha256']
                and rec['code_words']==(frame[2] if len(frame)>2 else None)
                and [rec[k] for k in ('status','value','pc','steps')]==tail, name,'table')
        status[tail[0]] += 1
        fetched += len(path)
        kind = rec['group']
        if kind in ('self','check','negative-control','loop','unroll'):
            n = frame[2]
            body, data = frame[3:n+3], frame[n+3:]
            require(frame[:2]==[3,8192] and well_formed(body),name,'frame')
            if kind=='negative-control':
                diff = [i for i in range(n) if body[i]!=checker[i]]
                require(len(diff)==1 and diff[0]%4==1 and body[diff[0]-1]==4
                        and tail[:2]==[0,1-int(well_formed(data))],name,'false verdict')
            elif kind in ('self','check'):
                require(body==checker and tail[:2]==[0,int(well_formed(data))], name,'predicate')
                if kind=='self':
                    require(req==[1] and raw==(folder/'self-frame.txt').read_bytes(),name)
                else:
                    require(req==[4,*data],name,'data')
                    check[tail[1]] += 1
            else:
                ix = req[2:req[1]+2] if kind=='unroll' else list(range(len(data)))
                require(req==([2,len(ix),*ix,*data] if kind=='unroll' else [5,*data]), name)
                s = 0
                result = [0,0]
                for i in ix:
                    if i not in range(len(data)):
                        result = [3,0]
                        break
                    s += data[i]
                    if s not in range(-2**31,2**31):
                        result = [4,0]
                        break
                    result = [0,s]
                require(tail[:2]==result,name,'ordered prefix')
                key = name.split('-',1)[1]
                if 'loop-'+key in book:
                    pair = pairs.setdefault(key,dict(data=data,result=result))
                    require(pair['data']==data and pair['result']==result and ix==list(range(len(data))),name)
                    pair[kind] = dict(words=n,steps=len(path),bytes=len(raw),
                                      s0_steps=receipt['stats']['steps'])
        else:
            require(kind=='direct' and req is None, name,'case type')
    summary = json.loads((folder/'final.json').read_bytes())
    require(summary['verdict']=='public-complete' and witnessed==set(book)
            and summary['ccl_calls']==roles['builder']+roles['interpreter']
            and (built,refused,len(book),len(pairs))==(52,9,91,7)
            and all('loop' in p and 'unroll' in p for p in pairs.values())
            and set(ops)==set(range(5)) and set(status)==set(range(6)), 'coverage')
    return dict(batch=folder.name, processes=roles, elapsed_ns_by_role=wall, generated=built,
                rejected_requests=refused, frames=len(rows), groups=Counter(r['group'] for r in rows),
                checked_verdicts=check, exit_status=status, instructions=ops, total_steps=fetched,
                self_check=book['self'], paired=pairs)


if __name__=='__main__':
    print(json.dumps(audit(sys.argv[1]),indent=2))
