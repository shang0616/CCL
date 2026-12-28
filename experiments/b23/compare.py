"""Offline pairing. Read recorded executable inputs and outputs, no generation."""
from experiments.b18.link import need
from experiments.b22.compare import logs,totals
from experiments.b23.protocol import PROGRAM,STAGED,CASES,VM


def compare(folder,pre):
    log = logs(folder/'raw.jsonl.gz')
    accepted,staged,denied,early,failed = [],[],[],[],[]
    vm = VM.read_bytes()
    for key,_,_,_,_,gate in CASES['pre' if pre else 'main']:
        g = log['generate/'+key]
        frame,out = g[:2]
        need(g[2]==PROGRAM.read_bytes() and frame[:1+len(vm)]==[len(vm),*vm],'generator identity')
        raw = frame[1+len(vm):]
        if gate.startswith('-'):
            need(out==[int(gate)],'rejection')
            failed.append(g)
            continue
        seed = log['seed/'+key]
        need(seed[0]==[6,*b'prefix',*raw] and seed[1][0]==-20,'baseline input')
        if gate!='allow':
            denied.append(g)
            early.append(seed)
            need('use/'+key not in log and 'assemble/'+key not in log,'denial')
            continue
        packed = log['assemble/'+key]
        consumer = log['use/'+key]
        direct = log['direct/'+key]
        plain = log['plain/'+key]
        need(packed[2]==STAGED.read_bytes() and packed[0]==seed[1][1:]+frame and packed[1]==out,
             'staged assembly')
        need(consumer[2]==bytes(out[4+2*out[3]:]) and consumer[:2]==direct[:2] and
             plain[2]==bytes(raw) and plain[0]==consumer[0],'execution')
        accepted.append(g)
        staged.extend((seed,packed))
    return {name:totals(v) for name,v in [('single',accepted),('two',staged),('late',denied),
            ('early',early),('failed',failed),('all_single',accepted+denied),('all_two',staged+early)]}
