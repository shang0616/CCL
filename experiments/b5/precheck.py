"""Only design opportunities, no running CCL and no input from the scoring side."""
from budget import action, write, digest, HERE, ROOT
from cases import plan, GRID, LOG, SEED, TABLE
from semantics import expected, event_counts, check


def run(folder):
    receipts = {}
    jobs = dict(plan())
    for key,packet in jobs.items():
        trace,stages = expected(packet)
        receipts[key] = trace
    write(folder/'predictions.json',receipts)
    write(folder/'inputs.json',{p.relative_to(ROOT).as_posix():digest(p)
          for p in [SEED,TABLE,ROOT/'experiments/b4/review.py',ROOT/'experiments/b2d/oracle.py',
                    *(HERE/p for p in ['cases.py','semantics.py','contract.json','budget.py','precheck.py'])]})
    check(event_counts(LOG)==(0,[1,1,2,1,1,0,1]),'hand')
    for group in GRID:
        ref = receipts[group+'/5']
        check(all(receipts[group+'/'+str(k)][4*(k-1 if k!=4 else 2):]==ref
                  for k in (2,3,4)),group,ref)
    check(receipts['events/4'][12:]==event_counts(LOG)[1],'application')
    check(receipts['events/4'][1:3]==[8956,388],'known workload')
    check(receipts['replace-defect/4'][-4:]==[9,0,0,0]
          and receipts['masked/4'][12:]==[-43],'substitution')
    check(receipts['bounds/4'][12:]==[-2**31] and receipts['fresh/4'][12:]==[0,162],'bounds')
    check(receipts['rebuild-defect/4'][-4:]==[9,0,0,0],'wrong rebuild')
    for key in ['build-partial/4','rebuild-partial/4','app-limit/4']:
        check(receipts[key][-4]==5 and receipts[key][-2]>0,key)
    print(len(jobs),len(GRID),receipts['events/4'],receipts['bounds/4'][:12])


if __name__=='__main__':
    with action('precheck') as (folder,_,__):
        run(folder)
