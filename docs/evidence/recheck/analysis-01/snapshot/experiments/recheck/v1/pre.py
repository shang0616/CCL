"""Two-period lawful information check. No draws from public worlds."""
from itertools import product
from fractions import Fraction as F
from lab import put

def solve(fee,permit):
    # Belief DP. Primary and optional target yield independent evidence conditional on state.
    def dist(q,a):
        if a==0:
            return [(F(3,5),q),(F(2,5),q)]
        p=(1+8*q)/10
        return [(p,q*F(9,10)/p),(1-p,q*F(1,10)/(1-p))]
    def last(q):
        return max(60,10+80*q) if permit else 60
    result={}
    for arm in range(1+permit):
        obs=dist(F(1,2),arm)
        for buy in range(1+permit):
            value=100*obs[0][0]-fee*buy
            for w,q in obs:
                if buy:
                    value+=w*sum(v*last(q1) for v,q1 in dist(q,1-arm))
                else:
                    value+=w*last(q)
            result[str(arm)+str(buy)]=value
    return result

def enumerate_rules(fee,permit):
    # All deterministic policies for a fixed primary, initial purchase, and final 2 or 4 bit lookup.
    totals={}
    for a in range(1+permit):
        for buy in range(1+permit):
            values=[]
            for rule in product(range(1+permit),repeat=2**(1+buy)):
                total=0
                for b in [1,9]:
                    for x,y in product([0,1],repeat=2):
                        mass=(6 if x else 4)*(b if y else 10-b)
                        obs=(x,y)[a]
                        j=2*obs+(x,y)[1-a] if buy else obs
                        total+=mass*(100*obs-fee*buy+(60,b*10)[rule[j]])
                values.append(F(total,200))
            totals[str(a)+str(buy)]=max(values)
    return totals

def check(d):
    findings=[]
    for fee in (3,18):
        for allowed in (True,False):
            dp=solve(fee,allowed)
            enum=enumerate_rules(fee,allowed)
            findings.append(dict(fee=fee,permit=allowed,dp={k:str(v) for k,v in dp.items()},
                                 enum={k:str(v) for k,v in enum.items()}))
            assert enum==dp
            assert max(dp.values())==((128 if fee==3 else 121) if allowed else 120)
            if allowed:
                assert max(x for k,x in dp.items() if k.endswith('0'))==121
                assert max(dp,key=dp.get)==('01' if fee==3 else '10')
    # Check indistinguishability under both hidden alternatives for every original-arm history.
    pairs=[]
    for bits in product(range(2),repeat=5):
        likelihoods=[]
        for b in [1,9]:
            prob=1
            for x in bits:
                prob*=sum((6 if x else 4)*(b if y else 10-b) for y in (0,1))
            likelihoods.append(prob)
        assert likelihoods[0]==likelihoods[1]
        pairs.append([bits,likelihoods])
    # Correct an unused reporting constant after pre-01. No live scoring uses it.
    oracle_expected=sum(2*max(60,10*b) for b in [1,9])//2
    assert oracle_expected==150
    put(d/'exact.json',dict(solutions=findings,no_access=pairs,unit='reward before common reads',
             oracle_expected=oracle_expected,always_old=120,final_period_info_gain=0))
