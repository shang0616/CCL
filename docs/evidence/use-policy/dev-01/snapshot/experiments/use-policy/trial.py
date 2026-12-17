"""Only recorded history and derived public features cross the CCL boundary."""
from launch import earlier
from inputs import deck
from run import put,append,require
read=earlier('trial').read
ARMS=['random','need','split','forced','optional']

def play(s,dev):
    spent=set()
    for index,c in enumerate(deck(dev)):
        key=c['name']
        put(s.dir/(key+'.json'),c)
        ref={r[0]:i+1 for i,r in enumerate(c['fit']+c['exam']+[c['normal']]+c['offers']+c['goals'])}
        def obtain(branch,t,r):
            ev=read(s,key,branch,t,ref[r[0]],lambda:r[-1],spent)
            return [*r[:-1],ev['value']]
        def frame(exam):
            inputs=c['fit']+exam
            values=[len(exam)]
            for row in inputs:
                values.extend([ref[row[0]],*row[1:]])
            for row in c['offers']+c['goals']:
                values.extend([ref[row[0]],*row[1:-1],-1])
            return values+c['loss']
        normal=obtain('teach',15,c['normal'])
        hist=c['exam']+[normal]
        def decide(tag,observations):
            k,out=s.call('plan',key+'/'+tag,frame(observations))
            require(len(out)==197,'plan length')
            append(s.dir/'decisions.jsonl',dict(name=key,arm=tag,call=k,
                   rules=out[:49],rank=out[49:53],answers=[out[q:q+12] for q in range(53,197,12)]))
            return out
        baseline=decide('none',hist)
        # Precommit all arms from identical evidence. A post-read rank cannot purchase twice.
        choices=[c['random'],*baseline[49:53]]
        append(s.dir/'commit.jsonl',dict(name=key,choices=choices))
        for arm,num in zip(ARMS,choices):
            if num==-1 and arm=='optional':
                continue
            require(0<=num<6,'offer range')
            feedback=obtain(arm,16,c['offers'][num])
            decide(arm,hist+[feedback])
        if dev and index==0:
            require(read(s,'guard','denied',17,1,None,spent,False) is None,'no permission')
            ok,dup=s.call('duplicate',key,frame(hist+[normal]))
            bad,err=s.call('conflict',key,frame(hist+[[*normal[:-1],1-normal[-1]]]))
            require(dup==baseline and err==[900],'evidence root handling')
            put(s.dir/'guard.json',dict(repeat=ok,conflict=bad))
        if c['course']=='spread':
            print(key,s.count,flush=True)
