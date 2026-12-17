"""Windows public demo only. No model inference, training or evaluation runner."""
import argparse
import sys
from pathlib import Path

from conversation import Conversation
from world import SCENES
from engine import ROOT,packed,Failure
from control import RIGHTS

DEMO=['我自己数过甲有十一颗。','这就算有观察依据了吗？','能帮我清点甲盒吗？',
      '如果更正甲盒会怎样？','甲盒实际是多少？','请更正甲盒。','撤销 O1。','甲盒实际是多少？']
MODE={'ask':'澄清','commit':'准许尝试','simulate':'仅副本','read':'只读','deny':'拒绝','absent':'目标无效'}

def main():
    p=argparse.ArgumentParser(description='初知 D0 v0.3 公开原型')
    p.add_argument('--scene',choices=list(SCENES),default='盒子')
    p.add_argument('--demo',action='store_true')
    p.add_argument('--readonly',action='store_true')
    p.add_argument('--log',type=Path)
    options=p.parse_args()
    s=Conversation(SCENES[options.scene],rights=[] if options.readonly else RIGHTS)
    log=options.log or ROOT/'target/d0-v03-sessions'/(s.id+'.jsonl')
    log.parent.mkdir(parents=True,exist_ok=True)
    print('初知 D0 v0.3 · 仅本地模拟，默认今天、甲盒。/退出 结束。')
    print('可输入“甲盒有几颗”“请清点甲盒”“刚才清点了吗”“假如撤掉 O1 呢”“算7加36”。')
    print('输入会保留，请勿输入隐私。日志',log)
    with log.open('xb') as f:
        f.write(packed(dict(session=s.id,scene=options.scene,permissions=sorted(s.rights),
                            env=s.env,exe=s.bridge.binary,sources=s.bridge.sources))+b'\n')
        queue=iter(DEMO)
        while True:
            try:
                user=next(queue) if options.demo else input('你 > ')
            except (EOFError,KeyboardInterrupt,StopIteration):
                break
            if user=='/退出': break
            if options.demo: print('你 >',user)
            t=s.ask(user)
            f.write(packed(t)+b'\n')
            f.flush()
            d=t['decision']
            print(f"初知〔{MODE[d['mode']]}，版本 {t['base_revision']} → {s.rev}〕{t['answer']['text']}")
            for doc in t['documents']: print('  ',doc['id'],doc['path'])

if __name__=='__main__':
    try: main()
    except (Failure,OSError) as e: sys.exit('启动、执行或日志失败，已停止。'+str(e))
