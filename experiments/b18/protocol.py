"""Public tasks, independently checked handoff and counterfactuals."""
from hashlib import sha256
import json
from pathlib import Path
from time import perf_counter_ns

from experiments.b16.review import decode as decode_word
from experiments.b18.link import EX, need, once, sources
from experiments.b18.review import certify

C = json.loads(Path(__file__).with_name('cases.json').read_bytes())
TOOLS = [EX/'b14/check.cclng', EX/'b10/resolve.cclng']


def request(name,source):
    return [len(name),*name.encode(),*source]


def targets():
    clean = b'#!ccl locale=en\nfn calc(a: Array<I64>, i: I64) -> I64:\n    return a[i]+7\n'
    samples = dict(real=TOOLS[0].read_bytes(), second=TOOLS[1].read_bytes(), clean=clean,
                   noise=clean+b'\n# unrelated\n',fake=once(clean,b'fn calc',b'xn calc'),
                   middle=once(clean,b'fn calc',b'fx calc'),type=once(clean,b'Array',b'Axray'),
                   last=once(clean,b'return',b'returx'))
    return {k:('word' if k in ('real','second') else 'calc',s) for k,s in samples.items()}


def split(output):
    status,ws = output
    need(status == 'OK' and -9 not in ws and ws.count(-20)==1,'worker fault or exhaustion',status,ws[-10:])
    i = ws.index(-20)
    return ws[:i],ws[i+1:]


def summarize(trace):
    need(trace and trace[0]==-10 and trace.count(-10)==trace.count(-11)+trace.count(-12),'trace delimiters')
    return dict(invocations=trace.count(-10), matches=trace.count(-11), reads=sum(x<=-100 for x in trace),
                sha256=sha256(json.dumps(trace).encode()).hexdigest())


class Batch:
    """Only receipt-bound, authorized outputs enter the interpreter. The static check cannot issue receipts."""
    def __init__(self,call):
        self.call = call
        self.inputs = sources()
        self.records = {}
        self.gates = {}
        self.costs = {}
        self.samples = targets()

    def seed(self,k):
        trace,tape = split(self.call('seed/'+k,'seed',request('prefix',self.inputs[k])))
        need(not trace and tape[0]==1,'no generated tape',k)
        self.records[k] = (k,tape)
        return tape

    def inspect(self,key,want,receipt,values):
        start = perf_counter_ns()
        source = self.inputs[want]
        record = self.records.get(receipt)
        identity = record is not None and record == (want,values)
        semantic = certify(source,values)
        self.costs[key] = perf_counter_ns()-start
        self.gates[key] = dict(source=want,source_sha256=sha256(source).hexdigest(),receipt=receipt,
                               tape=values,identity=identity,semantic=semantic)
        return identity and semantic

    def use(self,key,program,receipt,frame):
        source,tape = self.records[receipt]
        need(self.inspect(key,source,receipt,tape),'not approved',key)
        return split(self.call(key,program,[len(tape),*tape,*frame]))

    def single(self,label,kind,spec):
        p,d,key,expected,indices = spec
        frame = [p,len(d),*d,*key]
        vm = self.use('unit/'+label,'single',kind,frame)
        direct = split(self.call('unit_direct/'+label,'single_'+kind,frame))
        order = [i for k in indices for i in ([p-100-k,k] if kind=='swapped' else [k,p-100-k])]
        trace = [-10,p,len(key),*order,-11 if expected else -12]
        need(vm == direct == (trace,[expected]),'hand read',label,vm,direct)
        return trace

    def lower(self,kind,label,status,baselines=False,record=None):
        name,src = self.samples[label]
        frame = request(name,src)
        key = (record or kind)+'/'+label
        trace,value = self.use('next/'+key,'worker',record or kind,frame)
        direct = split(self.call('direct/'+key,'direct_'+kind,frame))
        need((trace,value) == direct,'downstream trace',key)
        if status == 1:
            # An altered recognizer can extract the same body from a malformed header.
            canonical = self.samples['clean'][1] if label in ('fake','middle','type') else src
            need(value == decode_word(canonical,name),'arithmetic',key)
        else:
            need(value == [status],'expected refusal',key,value)
        if baselines:
            bare = self.use('bare/'+key,'bare',kind,frame)
            plain = split(self.call('plain/'+key,'plain',frame))
            fixed = split(self.call('fixed/'+key,'fixed',frame))
            need(bare == plain == fixed == ([],value),'untraced comparison',key)
        return dict(result=value,**summarize(trace))

    def regenerate(self,k):
        frame = request('prefix',self.inputs[k])
        trace,tape = self.use('rebuild/'+k,'rebuild','exact',frame)
        direct = split(self.call('observed_seed/'+k,'observed_seed',frame))
        need((trace,tape)==direct and tape==self.records[k][1],'regeneration',k)
        tag = 'again_'+k
        self.records[tag] = (k,tape)
        need(self.inspect('verify/'+k,k,tag,tape),'rebuilt tape invalid')
        return summarize(trace)

    def deny(self):
        t = self.records['exact'][1]
        bad = t.copy()
        bad[2] = 88
        jump = t.copy()
        j = next(i for i in range(2,len(t),2) if t[i]==15)
        jump[j+1] -= 1
        trials = dict(missing=('exact',None,[]),unknown_op=('exact','exact',bad),
                      wrong_exit=('exact','exact',jump),truncated=('exact','exact',t[:-2]),
                      other_source=('exact','reverse',self.records['reverse'][1]),
                      same_words_other_record=('exact','cosmetic',self.records['cosmetic'][1]),
                      no_progress=('stalled','stalled',self.records['stalled'][1]))
        need(list(trials)==C['denials'],'denial names')
        for label,args in trials.items():
            need(not self.inspect('deny/'+label,*args),'bad handoff',label)
        same = self.gates['deny/same_words_other_record']
        stall = self.gates['deny/no_progress']
        need(same['semantic'] and not same['identity'] and stall['identity'] and not stall['semantic'],
             'identity and meaning conflated')

    def finish(self,**results):
        return dict(**results,tapes={k:v[1] for k,v in self.records.items()},
                    gates=self.gates,verification_ns=self.costs)


def hand(call):
    b = Batch(call)
    b.seed('exact')
    b.seed('skip')
    probes = {}
    for label,spec in [('empty',[1,[8],[],1,[]]),('edge',[1,[7,0,1],[0,1],1,[1,2]]),
                       ('early',[0,[3,9],[2,9],0,[0]])]:
        probes[label] = b.single(label,'exact',spec)
    b.samples['fake'] = ('calc',b'xn calc(a: Array<I64>, i: I64) -> I64:\n    return a[i]+7\n')
    reject = b.lower('exact','fake',-2)
    accept = b.lower('skip','fake',1)
    again = b.regenerate('exact')
    planned = (len(C['builds'])+1+2*len(C['direct'])+2*sum(map(len,C['next'].values()))
               +3*len(C['next']['exact'])+2*len(C['regenerate'])+2+2)
    return b.finish(planned=planned,probes=probes,reject=reject,accept=accept,again=again)


def main_batch(call):
    b = Batch(call)
    for k in C['builds']+['stalled']:
        b.seed(k)
    b.deny()
    probes = {k:b.single(k,k if k in C['builds'] else 'exact',spec) for k,spec in C['direct'].items()}
    rows = {k+'/'+label:b.lower(k,label,status,k=='exact')
            for k,labels in C['next'].items() for label,status in labels.items()}
    same,reverse = rows['exact/real'],rows['reverse/real']
    need(same['result'] == reverse['result'] and same['sha256'] != reverse['sha256'],'order')
    need(rows['exact/clean']['result']==rows['skip/fake']['result']!=rows['exact/fake']['result'],'intervention')
    again = {k:b.regenerate(k) for k in C['regenerate']}
    reused = b.lower('reverse','second',1,record='again_reverse')
    label = C['recover']
    frame = request(*b.samples[label])
    need(call('absent/'+label,'worker',[0,*frame]) == ('OK',[-9]),'silent fallback')
    trace,out = split(call('recovery/'+label,'direct_exact',frame))
    need(dict(result=out,**summarize(trace))==rows['exact/'+label],'restoration')
    return b.finish(probes=probes,downstream=rows,again=again,reused=reused,restored=label)
