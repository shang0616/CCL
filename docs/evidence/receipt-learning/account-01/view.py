"""Read-only Chinese walkthrough. Optional arguments: w00 17."""
import sys, json
from pathlib import Path
ROOT = Path(__file__).resolve().parents[2]
STORE = ROOT/'docs/evidence/receipt-learning'
def read(folder,name):
    return [json.loads(s) for s in (STORE/folder/(name+'.jsonl')).read_bytes().splitlines()]

def show(record):
    d = record['choice']
    i = 4*record['request']['c']
    a,n,b,m = d['cells'][i:i+4]
    arm = 'AB'[d['arm']] if d['arm']>=0 else '拒绝'
    print(f"{record['key']:22} A {a}/{n}  B {b}/{m}  → {arm}",end=' ')
    if 'proof' in record:
        print(f" [{d['call']} → {record['proof']['call']}]  {record['proof']['text']}")
    else:
        print()

def main(w='w00',t='17'):
    batch='public-01'
    selected = [r for r in read(batch,'test') if r['key'].startswith(f'{w}/{t}/')]
    if len(selected)!=4:
        raise SystemExit('世界为 w00、w01 至 w50、w51，时段为 17 到 24。')
    p = selected[0]['request']
    print('只读回放已记录的真实调用，方括号为本批选择与 E1 调用序号。')
    print('两次进程',[(r['phase'],r['pid'],r['exit']) for r in read(batch,'phases')
                    if r['phase'] in ('teach','test')])
    print(f"物品 {p['item']}，第 {t} 期，负载 {p['c']}，只允许查一次。")
    print('原始经历',selected[0]['parent'])
    for a in (0,1):
        events = [r['event'] for r in read(batch,w) if r['event']['c']==p['c'] and r['event']['arm']==a]
        print('AB'[a], ' '.join(f"第{r['t']}期收到{r['receipt']['root']}" for r in events))
    print('表内是及时数/已查数，全局法合并两档，清空法没有经历，错史法对调历史档位。')
    for r in selected:
        show(r)
        if r['key'].endswith('/global'):
            a,n,b,m,c,j,d,k = r['choice']['cells']
            print(f'  合计 A {a+c}/{n+j}，B {b+d}/{m+k}')
    print('开发反例，其他条件相同，各自从同一状态分支')
    for r in read('dev-01','probes')[:11]:
        show(r)
    if (STORE/'restore-01/recovery.jsonl').is_file():
        print('开发检查点，新进程从磁盘装载、撤去所问档位的 A 成功反馈、恢复')
        for r in read('restore-01','recovery'):
            show(r)

if __name__=='__main__':
    main(*sys.argv[1:])
