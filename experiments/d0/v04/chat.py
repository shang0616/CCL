"""Local product-contract demonstration, with no model or training."""
import argparse
import sys
from protocol import Product
from engine import ROOT,packed,Failure
from world import SCENES

DEMOS={'盒子':['看到了几颗？','好。','刚才清点了吗？','如果更正甲盒会怎样？','甲盒实际是多少？','请更正甲盒。','撤销 O1。','甲盒实际是多少？'],
       '推导':['能推出 P 吗？','撤掉 B。','新版 B 来了，旧证明呢？','请核验。','P 的依据呢？']}

def main():
    arg=argparse.ArgumentParser()
    arg.add_argument('--scene',choices=list(SCENES),default='盒子')
    arg.add_argument('--demo',action='store_true')
    opt=arg.parse_args()
    if opt.demo and opt.scene not in DEMOS: arg.error('演示场景支持盒子或推导')
    s=Product(SCENES[opt.scene])
    path=ROOT/'target/d0-v04-sessions'/(s.id+'.jsonl')
    path.parent.mkdir(parents=True,exist_ok=True)
    print('初知 · D0 v0.4　仅本地模拟，/退出 结束。原文保存在本地，请勿输入隐私。')
    print('日志',path)
    script=iter(DEMOS.get(opt.scene,[]))
    with path.open('xb') as f:
        f.write(packed(dict(session=s.id,env=s.env,sources=s.bridge.sources,binary=s.bridge.binary))+b'\n')
        while True:
            try:
                user=next(script) if opt.demo else input('你 > ')
            except (EOFError,KeyboardInterrupt,StopIteration):
                return
            if user=='/退出': return
            if opt.demo: print('你 >',user)
            t=s.ask(user)
            f.write(packed(t)+b'\n')
            f.flush()
            print(f"初知〔版本 {t['base_revision']} → {t['revision']}〕{t['answer']['text']}")

if __name__=='__main__':
    try: main()
    except (OSError,Failure) as err: sys.exit(str(err))
