"""Read a saved online episode. No step or additional query is executed."""
from pathlib import Path
import json,sys

base=Path(__file__).resolve().parents[2]/'docs/evidence/recheck'
def main(world=None,method='KG',paid='1'):
    cases=json.loads((base/'analysis-01/effects.json').read_bytes())
    if not world:
        example=next((x for x in cases if x['changed']),cases[0] if cases else None)
        world=example['key'].split('/')[0] if example else '0-flip'
    print('已保存的独立路径',world,method,'可付费' if paid=='1' else '固定单读')
    print('以下各行先锁定任务答复，再列诊断。星号表示隔离移除该复查会改变下一主查询。')
    total=0
    n=0
    for line in (base/'public-01/rounds.jsonl').read_bytes().splitlines():
        row=json.loads(line)
        key=row['key']
        if not key.startswith(f'{world}/{method}/{paid}/'):
            continue
        n+=1
        q=row['q']
        c=row['choice']
        r=row['primary']
        bill=5
        label='AB'[c['arm']]
        print('\n',key,' 主读',label,' 任务价值',q['V'],' 剩余复查',q['left'])
        if method=='KG':
            print('  读前 A/B 及时预测',[(500+x)/2000 for x in c['strong']], '选择和证据调用',c['call'],r['proof']['call'])
        print(' ',r['proof']['text'])
        if row['probe']:
            alt=1-c['arm']
            if method=='KG':
                print('  另查','AB'[alt],'估值',row['probe']['info'][alt]/20000000,' 报价',q['fee'],
                      ' 复查决策调用',row['probe']['call'])
            e=row['extra']
            if e:
                mark='*' if any(u['key']==key and u['changed'] for u in cases) else ''
                print('  付费复查'+mark,'AB'[alt],e['receipt']['root'],'迟到' if e['age'] else '及时','本期答复不变')
                bill+=e['price']
            else:
                print('  停止，不额外付费。')
        total+=int(r['proof']['answer'] is not None)*q['V']-bill
    if not n:
        raise SystemExit('示例参数 0-flip KG 1')
    print('\n累计净值',total,'另有所有路径共同暖身费 30。')
if __name__=='__main__':
    main(*sys.argv[1:])
