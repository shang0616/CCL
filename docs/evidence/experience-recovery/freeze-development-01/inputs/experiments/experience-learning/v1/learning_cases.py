"""Predeclared directed data. Synthetic protocol states are not real learning."""
import learning_wire as w

def selection(state):
    # Fixture construction only; production never imports this helper.
    h=w.header(state);q=h[7]
    arm=q if q<=3 else 1+(q//4-1)%3 if q%4==0 else 1
    why=1 if q<=3 else 2 if q%4==0 else 3
    return [*h[3:7],q,h[8],arm,why]

def fixture(state=None,terminal=1):
    state=state or w.initial();d=selection(state);q=state[5]+1
    f=[*state[1:5],q,state[5],d[6],10000*state[3]+1000*state[4]+q,1,4,2,1,1,terminal,0,int(terminal==1),1,1,1]
    return w.request(state,2,1,d,f)

def protocols():
    result=[]
    def add(name,values,code=None,arm=None):result.append(dict(name=name,values=values,code=code,arm=arm,synthetic_protocol_fixture=True))
    add('initial-select',w.request(w.initial()),arm=1)
    add('initial-eval',w.request(w.initial(),1,2),arm=1)
    add('initial-validate',w.request(w.initial(),3,3),arm=0)
    for q,arm in [(2,2),(3,3),(4,1),(8,2),(12,3),(16,1),(48,3)]:
        s=w.initial();s[5]=s[6]=s[7]=q-1
        add('schedule-'+str(q),w.request(s),arm=arm)
    for enabled in [0,1]:
        s=w.initial(enabled=enabled);v=fixture(s)
        add('proof-update-'+str(enabled),v,arm=1)
    v=fixture();v[51]=2;v[49]=v[50]=2;v[53]=0;add('budget-unknown',v,arm=1)
    v=fixture();v[51]=3;v[53]=0;add('frontier-unknown',v,arm=1)
    v=fixture();v[51]=4;v[52]=1;v[49]=v[50]=0;v[53]=0;add('controlled-fault',v,arm=1)
    v=fixture();v[51]=5;v[52]=2;v[50]=0;v[53]=0;add('environment-one-charged',v,arm=1)
    for name,values,code in [('truncated-header-tag',[300],21),('truncated-header',[300,9,1],21),
        ('missing-end',w.request(w.initial())[:-2],23),('trailing',w.request(w.initial())+[99],23)]:add(name,values,code)
    for name,index,value,code in [('header-version',2,2,22),('bad-op',3,4,22),('bad-phase',4,4,22),
        ('experiment-negative',5,-1,22),('config',6,2,22),('replicate',7,4,22),('enable',8,2,22),('q',9,2,22),
        ('parent',10,49,22),('state-schema',13,2,24),('state-identity',14,2,24),('state-version',18,1,24),
        ('state-count',19,1,24),('state-sum',20,1,24),('state-success',21,1,24)]:
        v=w.request(w.initial());v[index]=value;add(name,v,code)
    for name,index,value,code in [('choice-identity',28,2,25),('choice-arm',34,2,25),('choice-reason',35,3,25),
        ('feedback-experiment',38,2,26),('feedback-strategy',44,2,26),('feedback-round',45,0,26),
        ('launch-no',46,0,27),('nodes-zero',47,0,27),('nodes-high',47,17,27),('budget-high',48,5,27),
        ('used-negative',49,-1,27),('used-over-budget',49,3,27),('version-negative',50,-1,27),
        ('version-over-used',50,2,27),('proof-mark-zero',53,0,27),('missing-stats',54,0,27),
        ('cleanup-missing',55,0,27),('pair-mismatch',56,0,27),('not-settle-protocol',51,6,27),
        ('not-settle-incomplete',51,7,27),('invalid-detail',52,1,27),('i64-used-max',49,9223372036854775807,27),
        ('i64-version-min',50,-9223372036854775808,27)]:
        v=fixture();v[index]=value;add(name,v,code)
    v=fixture();v[38]=2;v[50]=9223372036854775807;add('range-before-identity',v,27)
    v=fixture();v[49]=v[50]=0;add('proof-needs-accepted-observation',v,27)
    v=fixture();v[51]=3;v[49]=v[50]=0;v[53]=0;add('frontier-needs-accepted-observation',v,27)
    v=fixture();v[51]=2;v[53]=0;add('budget-needs-exhaustion',v,27)
    v=fixture();v[51]=2;v[53]=1;v[49]=v[50]=2;add('unknown-proof-flag',v,27)
    v=fixture();v[51]=5;v[52]=1;v[53]=0;add('environment-needs-version-plus-one',v,27)
    v=fixture();v[50]=0;add('normal-needs-equal-versions',v,27)
    v=fixture();v[12]=1;add('wrong-state-frame-length',v,21)
    v=fixture();v[3]=2;v[4]=2;v[9]=0;add('eval-update-prohibited',v,22)
    off=w.initial(enabled=0);off[5]=off[6]=48
    add('completed-disabled-readonly',w.request(off,1,2),arm=1)
    for arm in [1,2,3]:
        s=w.initial();s[5]=s[6]=48;s[7]=16;s[9]=16;s[11]=16;s[8+2*(arm-1)]=10
        add('frozen-choice-'+str(arm),w.request(s,1,2),arm=arm)
    return result
