"""Post-run adversarial audit. Python replay only. No CCL invocation or score change."""
from base64 import b64decode
import gzip
import json
import sys

from probe import HERE, ROOT, CASES, budget, plan, trial_check
from binding import check_product, require, program
from review import bindings, offline, assemble

BASE = ROOT / 'docs/evidence/b6'


def inspect():
    with gzip.open(BASE / 'run/raw.jsonl.gz') as stream:
        rows = [json.loads(line) for line in stream]
    schedule = plan()
    require([row['name'] for row in rows] == schedule[:-1]
            and schedule[-1] == 'fault/last/gen', 'wrong prefix')
    out = {row['name']:list(map(int,json.loads(b64decode(row['raw']['stdout']))['output']))[4:]
           for row in rows}
    probes = {}
    for kind, key, n, new in [('A','both',2,78), ('B','sum',4,0)]:
        proto = CASES['prototypes'][kind]
        original = out[key+'/H/gen']
        # Find local definition and use by opcode, independent of guard offsets.
        [d] = [i+1 for i in range(0,len(original),4)
               if original[i] == 0 and original[i+1] != -1]
        [u] = [i+3 for i in range(0,len(original),4)
               if original[i] == 4 and original[i+3] == original[d]]
        renamed = original.copy()
        renamed[d] = renamed[u] = new
        require(assemble(original) is not None and assemble(original)==assemble(renamed)
                and bindings(renamed,proto,n,True)==[0], 'image')
        require(check_product(proto,n,renamed)=='wrong' and trial_check(proto,n,renamed)=='loop',
                'false refusal')
        bad = []
        for ix in ([d],[u],[d,u]):
            wrong = renamed.copy()
            for at in ix:
                wrong[at] = -1
            bad.append(trial_check(proto,n,wrong))
        require(bad==['wrong']*3 and trial_check(proto,n,renamed,len(renamed)//4-1)=='unknown',
                'binding drift')
        # A simultaneous renaming may free an old name for the loop head.
        both = renamed.copy()
        for i in range(0,len(both),4):
            if both[i] == 0 and both[i+1] == -1:
                both[i+1] = original[d]
            elif both[i] == 4 and both[i+3] == -1:
                both[i+3] = original[d]
        require(assemble(original)==assemble(both) and trial_check(proto,n,both)=='loop','head rename')
        probes[kind] = dict(old=original[d], new=new, same_image=True, recorded_gate='wrong',
                            proposed_gate='loop', broken=bad, exhausted='unknown', both='loop')
    a = CASES['prototypes']['A']
    no_input = [offline(t, [], 256, 16) for t in [a, out['both/G/gen'],out['both/H/gen']]]
    require(no_input==[[3,2,0,0]]*3,'early fault')
    # The absent fault is only a counterfactual over original generator words.
    last = offline(program('last'),[2]+a,65536,512)
    require(last[0]==0 and bindings(last[4:],a,2)==[1,1]
            and trial_check(a,2,last[4:])=='wrong'
            and trial_check(a,2,out['fault/first/gen'])=='wrong','bad binding')
    exposed = offline(last[4:],[-1,-1],256,16)
    require(exposed==[0,6,1,0,1], 'last')
    return dict(scope='post-run Python only', schedule=schedule, rename=probes,
                empty_input=no_input, simulated_last=exposed, completed=False)


if __name__ == '__main__':
    if sys.argv[1:]==['--record']:
        budget.HERE, budget.BASE = HERE, BASE
        with budget.action('countercheck') as (folder, _, __):
            budget.write(folder/'results.json',inspect())
    elif len(sys.argv)==1:
        require(inspect()==budget.read(BASE/'countercheck/results.json'), 'post-run drift')
        print('B6 offline counterexamples verified. No new S0 result.')
    else:
        raise SystemExit('no options for read-only verification')
