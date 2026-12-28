"""Three bounded public stages. Programs run only in the transcript driver."""
import json
import re
from pathlib import Path
from hashlib import sha256
from time import perf_counter_ns

from experiments.b18.link import need,once
from experiments.b16.review import decode as old_decode
from experiments.b25.review import oracle,binding,whole
from experiments.b25.integration import watched,samples,strip

HERE = Path(__file__).resolve().parent
EX = HERE.parents[1]/'examples'
C = json.loads((HERE/'cases.json').read_bytes())
TOOLS = {k:EX/(p+'.cclng') for k,(p,_) in C['tools'].items()}


def unit(part):
    return (EX/'b25'/(part+'.cclng')).read_bytes()


def fixture(name,names,expr):
    need(all(re.fullmatch('[a-z]{1,16}',s) for s in [name,*names]) and
         re.fullmatch(r'[a-z0-9+*()\[\] -]+',expr) and 2<=len(names)<=4,'unsupported independent source')
    tail = ''.join(', '+s+': I64' for s in names[1:])
    return (f'#!ccl locale=en\n# fn {name}(\nfn {name}({names[0]}: Array<I64>{tail}) -> I64:\n'
            f'    return {expr}\n\n').encode(),name


def request(src,name):
    return [len(name),*name.encode(),*src]


def harness(src,name,n):
    p = src.split(b'fn main():')[0]
    args = ''.join(',v['+str(k)+']' for k in range(n))
    return p+f"""
fn main():
    let v = read_ints()
    let n = len(v)-{n}
    var d = 0..n
    var j = 0
    while j < n:
        set(mut d,j,v[j+{n}])
        j = j+1
    print({name}(d{args}))
""".encode()


def tasks():
    return {**{k:(p.read_bytes(),C['tools'][k][1]) for k,p in TOOLS.items()},
            **{k:fixture(*C['fixtures'][k]) for k in ('swap','same')}}


def receive(log,items):
    # Only previously executed CCL outputs. Rebind each to its actual input,
    # result, immutable program and independent checker receipt.
    bank = {}
    for k,(src,name) in items.items():
        frame = request(src,name)
        init = log['lower/'+k]
        words = list(map(int,init[3]))
        need(init==(unit('header')+unit('lower'),frame,'OK',list(map(str,words))) and
             log['verify/'+k]==(unit('check'),[len(words),*words,*frame],'OK',['1']) and
             oracle(src,name)==words,'untrusted upstream',k)
        bank[k] = (src,name,tuple(words))
    return bank


class Batch:
    def __init__(self,call):
        self.call = call
        self.rows = {}
        self.ns = {}

    def timed(self,k,fn,*args):
        tick = perf_counter_ns()
        r = fn(*args)
        self.ns[k] = perf_counter_ns()-tick
        return r

    def ok(self,tag,code,frame):
        status,out = self.call(tag,code,frame)
        need(status=='OK','unexpected Fault',tag,status)
        return out

    def nums(self,*args):
        return list(map(int,self.ok(*args)))

    def compile(self,k,src,name,legacy=False):
        frame = request(src,name)
        words = self.nums('lower/'+k,unit('header')+unit('lower'),frame)
        need(words[0]==2,'lower',k,words[:6])
        check = self.nums('verify/'+k,unit('check'),[len(words),*words,*frame])
        need(check==[1] and words==self.timed('reference/'+k,oracle,src,name),'translation',k,check)
        entry = self.rows[k] = dict(table=words,source=sha256(src).hexdigest(),name=name)
        if legacy:
            old = self.nums('legacy/'+k,(EX/'b16/lower.cclng').read_bytes(),frame)
            if words[1]==1:
                need(old==[1,*words[2:]]==old_decode(src,name),'B16',k)
            else:
                need(old[0]<0,'extended legacy?',k)
            entry['legacy'] = old[0]
        return src,name,tuple(words)

    def refuse(self,k,task,other,want=0):
        reply = self.nums('reject/'+k,unit('check'),[len(other),*other,*request(*task)])
        need(reply==[want],'wrong rejection',k,reply)
        self.rows['reject/'+k] = want

    def evaluate(self,k,receipt,args,data,hand=None):
        src,name,code = receipt
        result,indices,count = self.timed('oracle/'+k,oracle,src,name,args,data)
        if hand is not None:
            need(hand==[result,indices],'independent label',k,hand,[result,indices])
        status = result if isinstance(result,str) else 'OK'
        direct = harness(src,name,len(args))
        base,answer = self.call('direct/'+k,direct,[*args,*data])
        need((base,answer)==(status,[] if status!='OK' else [str(result)]),'direct',k,base,answer)
        vm = b'#!ccl locale=en\n'+unit('reader')+b'\n'+unit('apply')
        state,trace = self.call('apply/'+k,vm,[len(code),*code,*args,*data])
        tail = [] if status!='OK' else trace[-1:]
        clean,steps,reads = strip(trace if not tail else trace[:-1])
        need(state==status and tail==answer and not clean and steps==list(range(1,count+1))
             and indices==reads,'table execution',k,state,trace[:14])
        self.rows['use/'+k] = dict(result=result,reads=reads,steps=count)

    def link(self,k,receipt,trace):
        src,name,code = receipt
        lib = unit('reader')
        if not trace:
            lib = re.sub(rb'^ +print\(.*\)\n',b'',lib,flags=re.M)
        tag = k+('/trace' if trace else '/silent')
        frame = [len(code),*code,len(lib),*lib,*request(src,name)]
        out = self.nums('link/'+tag,unit('header')+unit('link'),frame)
        need(out and min(out)>=0 and max(out)<=255,'no linked program',tag,out[:8])
        image = bytes(out)
        need(self.timed('permit/'+tag,whole,src,name,list(code),lib,image,receipt)=='allow','linkage',tag)
        self.rows['link/'+tag] = dict(bytes=len(image),image=sha256(image).hexdigest())
        return lib,image

    def precheck(self):
        src,name = fixture(*C['fixtures']['pre'])
        a = self.compile('base',src,name)
        b = self.compile('small',*fixture(*C['fixtures']['small']),legacy=True)
        self.refuse('shape',a[:2],b[2])
        self.evaluate('clean',a,[0,1],[17,4],[5,[0,1]])
        self.evaluate('fail',a,[1,0],[1],['E_BOUNDS',[1]])
        self.evaluate('overflow',a,[0,1],[1,2**62],['E_OVERFLOW',[0,1]])
        packed = harness(src,name,2)
        # A different whole file needs a fresh, bound receipt.
        rec = self.compile('app',packed,name)
        _,image = self.link('app',rec,False)
        need(self.ok('check/app',image,[0,1,17,4])==['5'],'precheck link')

    def translation(self):
        corpus = tasks()
        bank = {k:self.compile(k,*t,legacy=k in TOOLS) for k,t in corpus.items()}
        for left,right in (('flat','nested'),('nested','flat'),('col','swap'),('swap','col')):
            self.refuse(left,corpus[left],bank[right][2])
        t = bank['col'][2]
        for kind,bad in [('suffix',(*t,0,0)),('arity',(2,1,*t[2:])),('argument',(*t[:-1],1))]:
            self.refuse(kind,corpus['col'],bad)
        src,name = corpus['col']
        self.refuse('duplicate',(src+b'\n'+src,name),t,-3)
        self.refuse('absent',(src,'absent'),t,-2)
        self.refuse('extra',(once(src,b' + k]\n',b' + k]\n    return 1\n'),name),t,-4)
        deep = fixture('depth',['a','i'],'('*34+'a[i]'+')'*34)
        self.refuse('depth',deep,[2,1,2,1,0,2,0],-5)
        need(t==bank['same'][2] and binding(src,name,list(t),bank['same'])=='source','identity')
        self.rows['alias'] = dict(same_table=True,gate='source')

    def transfer(self,log):
        bank = self.timed('receipt',receive,log,tasks())
        external = json.loads((HERE/'external.json').read_bytes())
        need(len(external)==2,'independent count')
        for i,item in enumerate(external):
            k = 'new'+str(i)
            src,name = fixture(item['name'],item['args'],item['expr'])
            need(len(item['tests'])==3 and src not in {r[0] for r in bank.values()},'sample')
            receipt = self.compile(k,src,name)
            need(receipt not in bank.values(),'exact list unexpectedly covered new file')
            self.rows[k]['known_table'] = receipt[2] in {r[2] for r in bank.values()}
            self.refuse(k,(src,name),bank['col'][2] if receipt[2]!=bank['col'][2] else bank['flat'][2])
            for j,(args,data,result,indices) in enumerate(item['tests']):
                self.evaluate(k+'/'+str(j),receipt,args,data,[result,indices])
        for k,tests in C['values'].items():
            for j,(args,data) in enumerate(tests):
                self.evaluate(k+'/'+str(j),bank[k],args,data)
        row = lambda k:self.rows['use/'+k]
        need(row('flat/0')['result']==row('nested/0')['result'] and
             row('flat/1')['result']=='E_OVERFLOW' and row('nested/1')['result']=='E_BOUNDS'
             and row('col/1')['result']==row('swap/1')['result'] and
             row('col/1')['reads']!=row('swap/1')['reads'] and
             row('col/0')['result']!=row('swap/0')['result'],'weak counterexamples')

    def integration(self,log):
        bank = self.timed('receipt',receive,log,tasks())
        for k in ('nested','col'):
            receipt = bank[k]
            src,name,code = receipt
            lib,silent = self.link(k,receipt,False)
            detailed,trace = self.link(k,receipt,True)
            need(b'print(' not in lib and b'print(' in detailed,'mode')
            names = b'b,[i]' if k=='nested' else b'd,[i,k]'
            changed = once(silent,b'],%s)'%names,b'],b,[0])' if k=='nested' else b'],d,[k,i])')
            wrong = bank['flat' if k=='nested' else 'same']
            for fault,actual,submitted,expected in [
                    ('role',changed,receipt,'binding'),('library',trace,receipt,'outer'),
                    ('source',silent,wrong,'source'),('tail',silent+b'\n',receipt,'outer')]:
                gate = whole(src,name,list(code),lib,actual,submitted)
                need(gate==expected,'fault',k,fault,gate)
                self.rows['fault/'+k+'/'+fault] = gate
            watch = watched(src,name)
            for label,frame,want in samples(k):
                task = k+'/'+label
                a = self.ok('original/'+task,src,frame)
                b = self.ok('silent/'+task,silent,frame)
                c,_,reads = strip(self.ok('watch/'+task,watch,frame))
                d,events,ind = strip(self.ok('trace/'+task,trace,frame))
                need(a==b==c==d==want and reads==ind,'application',task,a,b,c,d,want)
                count = events.count(1)
                need(len(ind)==count*(4 if k=='nested' else 1) and
                     events==list(range(1,code[2]+1))*count,'adoption',task)
                if k=='nested':
                    need(ind=={'short':[],'badret':[3,4,5,6]}.get(label,[3,4,5,6,13,14,15,16]),'guards')
                else:
                    need(count>0,'no evidence reads')
                self.rows['app/'+task] = dict(calls=count,reads=reads,answer=a)
