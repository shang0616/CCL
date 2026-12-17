"""Read-only replay on the sealed public trace. Example: 1-natural 0."""
from pathlib import Path
import sys, json
D=Path(__file__).resolve().parents[2]/'docs/evidence/wait-value/public-01'

def main(world=None,strict='0'):
    trace={}
    for line in (D/'rounds.jsonl').read_bytes().splitlines():
        x=json.loads(line)
        name,c,agent,t=x['key'].split('/')
        if agent=='DP' and c==strict:
            trace.setdefault(name,[]).append(x)
    if world:
        keys=[world]
    else:
        keys=[]
        used=set()
        for x in json.loads((D/'score.json').read_bytes()):
            if x['method']!='DP' or x['strict'] or x['slot'] in used: continue
            if x['slot']=='now' and not x['warmA']: continue
            used.add(x['slot'])
            keys.append(f"{x['block']}-{x['label']}")
    print('只读回放已记录的 CCL 输入输出。早期估值已扣复查费，省略共同的主读费。')
    for key in keys:
        items=trace[key]
        hist=json.loads((D/('warm'+key.split('-')[0]+'.json')).read_bytes())
        print('\n',key,'严格同投入' if strict=='1' else '自主预算')
        print('已有经历',*[('AB'[e['arm']],e['receipt']['root'],'延迟' if e['age'] else '及时') for e in hist])
        bill,reward=0,0
        for x in items:
            q=x['q']
            t=q['t']
            ev=x['event']
            p=x['decision']
            a,b=p['weights']
            vals=[round(z/p['scale'],4) for z in p['values']]
            print('调用',p['call'],'第',t,'期，B 强状态权重',round(b/(a+b),4))
            if t==3:
                print('  主读价值',q['v1'],q['v2'],'跨期翻转风险',q['risk']/4,'第一主读权限', ['无','A','B','任选'][q['mask']])
                print('  现在、等、放弃',vals,'决定', ['放弃','等待','现在复查'][p['pick']])
            if t==5:
                if q['open'] and q['left']:
                    print('  此时买或不买',vals[0],vals[2],'决定','购买' if ev else '不买')
                else:
                    print('  已用完或已放弃复查权')
            if ev:
                print('  E1',ev['proof']['call'],'诊断' if ev['extra'] else '正常任务',ev['proof']['text'])
                bill+=ev['price']
                if not ev['extra'] and not ev['age']:
                    reward+=q['v1'] if t==4 else q['v2']
        print('任务得分',reward,'实付',bill,'净值',reward-bill,'另有共同历史费 10')
if __name__=='__main__':
    main(*sys.argv[1:])
