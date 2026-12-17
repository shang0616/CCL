"""Run from project root with python -B -X utf8 experiments/d0/v1/chat.py."""
import argparse
import sys
from pathlib import Path

from dialog import Session
from engine import ROOT, packed, Failure
from world import SCENES

HELP="""初知 D0 · 本地模拟，不能操作真实文件、物品或账户。默认今天的甲盒。
可以问「乙盒有几颗」「清点甲盒」「复查甲盒」「按新读数更正甲盒」「撤 O1」「两盒合计多少」
或「老师说有五颗」「假如再加三颗」「算十七加二十八」「G2 第二版迁移了吗」「依据呢」。
续查用「继续」，退回用「取消操作」。/帮助  /退出 。另开场景用 --scene 推导、转载、独立、冲突、截断、清单、盒子。
输入、执行与回答保存在本地日志中，请勿输入隐私。"""
DEMO={
    '盒子':['老师说甲盒只有两颗，是真的吗？','那就看一下。','继续。','刚才那份记录作废。','完整的。','假如再放两颗呢？',
          '清点乙盒。','按新读数更正乙盒。','乙呢？','算二十五加九。','G2 v0.2 能迁移吗？'],
    '清单':['看看两盒。','两盒合计多少？','复查甲盒。','两盒加起来？','撤 O1。','合计多少颗？'],
    '推导':['能推出 P 吗？','撤掉 B。','新版 B 来了，旧证明呢？','凭什么？'],
    '转载':['P 的依据呢？','撤 O。','D 还在呀？'],
    '独立':['P 的依据呢？','撤 O。','凭什么还成立？'],
    '截断':['目前查到什么？','能排除反例？','继续查。'],
    '冲突':['P 成立吗？','撤 O1 呢？','那 P 呢？','撤 O2。']
}

def main():
    p=argparse.ArgumentParser(description=HELP)
    p.add_argument('--scene',choices=SCENES,default='盒子')
    source=p.add_mutually_exclusive_group()
    source.add_argument('--file',type=Path,help='UTF-8 话语，每行一轮')
    source.add_argument('--demo',action='store_true',help='演示当前场景')
    p.add_argument('--log',type=Path,help='独占创建一个 JSONL 日志')
    args=p.parse_args()
    s=Session(SCENES[args.scene])
    path=args.log or ROOT/'target/d0-sessions'/(s.id+'.jsonl')
    path.parent.mkdir(parents=True,exist_ok=True)
    script=DEMO[args.scene] if args.demo else args.file.read_text('utf-8-sig').splitlines() if args.file else None
    with path.open('xb') as log:
        log.write(packed(dict(scene=args.scene,session=s.id,env=s.env,exe=s.bridge.binary,sources=s.bridge.sources))+b'\n')
        print(HELP,'\n场景',args.scene,'\n日志',path)
        def reply(line):
            if line=='/帮助':
                print(HELP)
                return
            tr=s.ask(line)
            log.write(packed(tr)+b'\n')
            log.flush()
            print(f"初知 [第{tr['turn']}轮 · 状态{tr['revision']}] {tr['answer']['text']}")
            for d in tr['documents']:
                print('   ',d['id'],d['path'],('第'+str(d['line'])+'行') if d['line'] else '整表')
        if script is not None:
            for line in script:
                if line=='/退出': break
                print('你 >',line)
                reply(line)
        else:
            while True:
                try:
                    line=input('你 > ')
                except (EOFError,KeyboardInterrupt):
                    break
                if line=='/退出': break
                reply(line)

if __name__=='__main__':
    try:
        main()
    except (OSError,Failure) as e:
        sys.exit('无法启动或保存记录，已停止。请检查构建与路径。'+str(e))
