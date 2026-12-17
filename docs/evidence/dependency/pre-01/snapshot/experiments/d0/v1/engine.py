"""Bounded local CCL bridge. No user-selected paths or code."""
import base64
import hashlib
import json
import subprocess
import tempfile
import time
from pathlib import Path

ROOT = Path(__file__).resolve().parents[3]
BIN = ROOT/'target/release/ccl.exe'
E1 = ROOT/'examples/e1/lineage.cclng'
Q = ROOT/'examples/d0/quantity.cclng'
FIELDS = 'kind slot version source world begin end prop sign a b'.split()

def digest(data):
    return hashlib.sha256(data).hexdigest()

def packed(value):
    return json.dumps(value, ensure_ascii=False, sort_keys=True, separators=(',', ':')).encode()

class Failure(Exception):
    pass

class Bridge:
    def __init__(self, sample=None):
        self.sample = sample
        self.calls = []
        self.binary = digest(BIN.read_bytes())
        self.sources = {str(p.relative_to(ROOT)): digest(p.read_bytes()) for p in (E1,Q)}
        if self.sources[str(E1.relative_to(ROOT))] != '6d9fcd05b463ea2f99a74336ff32bf17a03eaa227563e0bc2f02da0fee1e1452':
            raise Failure('E1 源文件与已验版本不符')

    def run(self, program, values, fault=False):
        data = ''.join(str(i)+'\n' for i in values).encode('ascii')
        name = str(program.relative_to(ROOT))
        if digest(program.read_bytes()) != self.sources[name] or digest(BIN.read_bytes()) != self.binary:
            raise Failure('运行文件身份变化')
        with tempfile.TemporaryDirectory(prefix='d0-') as tmp:
            path = Path(tmp)/'frame.txt'
            path.write_bytes(data)
            cmd = [str(BIN),'run',str(program),'--no-project','--input',str(path),
                   '--steps','1' if fault else '2000000','--output-bytes','65536','--json']
            item = dict(program=name, cmd=cmd, source_sha=self.sources[name], binary=self.binary,
                        input=values, sha=digest(data), timeout=False)
            self.calls.append(item)
            start = time.perf_counter()
            before = self.sample() if self.sample else None
            try:
                proc = subprocess.run(cmd, capture_output=True, timeout=5, cwd=ROOT)
                out, err = proc.stdout, proc.stderr
                item['exit'] = proc.returncode
            except subprocess.TimeoutExpired as exc:
                out, err = exc.stdout or b'', exc.stderr or b''
                item.update(exit=None, timeout=True)
            item.update(stdout64=base64.b64encode(out).decode(), stderr64=base64.b64encode(err).decode(),
                        wall=time.perf_counter()-start)
            if before:
                item['job_cpu'] = self.sample()['cpu']-before['cpu']
            if item['timeout']:
                raise Failure('timeout')
            raw = json.loads(out)
            if item['exit'] != 0 or err or raw.get('fault'):
                raise Failure((raw.get('fault') or {}).get('code','process'))
            if raw['stats']['live_buffers'] or raw['stats']['live_bytes']:
                raise Failure('资源未释放')
            return raw['output']

    def evidence(self, rows, prop, cap=16):
        head = [len(rows),1,5,prop,cap,0,0,0]
        lines = self.run(E1,head+[e[f] for e in rows for f in FIELDS])
        if lines == ['900']:
            raise Failure('E1 拒绝事件序列')
        nodes, roots = [], {}
        while lines and lines[0] == '110':
            node = list(map(int,lines[1:10]))
            i,slot,v,src,k,q,sign,a,b = node
            fact = rows[i-1]
            if [slot,v,src,k,q] != [fact[f] for f in ('slot','version','source','kind','prop')]:
                raise Failure('来源不匹配')
            roots[i] = sorted(set(roots.get(a,[])+roots.get(b,[]))) if a else [i]
            nodes.append(node)
            lines = lines[10:]
        if len(lines)!=8 or lines[:4]!=['200','1','5',str(prop)]:
            raise Failure('E1 响应格式')
        state,cut,license = map(int,lines[4:7])
        card = dict(nodes=nodes, roots=roots, answer=[1,5,prop,state,cut,license],
                    text=lines[7], frame=self.calls[-1]['sha'])
        self.calls[-1]['card'] = card
        return card

    def quantity(self, nums, add=False, fault=False):
        response = list(map(int,self.run(Q,[1 if add else 2,*nums],fault)))
        if response in ([0],[3]) and not add:
            return ('unknown' if response==[0] else 'conflict'),None
        if len(response)!=2 or response[0]!=1:
            raise Failure('数量无效')
        return 'known',response[1]
