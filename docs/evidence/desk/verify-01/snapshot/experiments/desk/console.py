"""Run with python -B -X utf8 experiments/desk/console.py [--demo | --remember NAME]."""
import argparse,re,sys
from launch import lab
from run import require,digest
from deskcore import Desk,Memory

HELP="""初知 · 中文指认实验台
只替换内存文本中的一个 X，目标值为 Y。输入「退出」结束。
  原文 X甲X|X乙X    | 或 柳 为唯一锚点
  把青羽 X 改为 Y    青羽可以换成其他中文别名
  第2个              从左数，只限本次
  记住 第2个          根据这次位置推断后续用法
  记住 右边第二个     明确指定意义
  更正 左边最近       暂停这条别名下的原依据并登记新约定
可用位置为左边或右边的「最近」「第二个」「最外」。输入「历史」查看依据。
「撤回 #1」「恢复 #1」按编号修订。「说话人 小林」「约定版本 2」切换范围。
只有逐字输入预览中的确认指令才修改副本。「查看」「取消」「帮助」均可用。"""

class Local:
    def __init__(self):
        self.bridge=lab.base.Bridge()
        self.bridge.sources[str(lab.APP.relative_to(lab.ROOT))]=digest(lab.APP.read_bytes())
        require(self.bridge.binary==lab.base.EXE,'CCL binary differs')
        self.n=0

    def call(self,role,key,frame):
        self.n+=1
        self.bridge.calls.clear()
        return self.n,list(map(int,self.bridge.run(lab.APP,frame)))

def main():
    parser=argparse.ArgumentParser(description='本地中文指认实验台，默认不保存')
    opt=parser.add_mutually_exclusive_group()
    opt.add_argument('--remember',metavar='NAME',help='明文保留明确登记的用法，限字母、数字、下划线和短横线。')
    opt.add_argument('--demo',action='store_true',help='在一次性样例中演示指认和二次澄清')
    args=parser.parse_args()
    path=None
    if args.remember is not None:
        if not re.fullmatch('[a-zA-Z0-9_-]{1,32}',args.remember):
            parser.error('档案名不合要求')
        path=lab.ROOT/'target'/'chuzhi-desk'/('user-'+args.remember+'.json')
    desk=Desk(Local(),Memory(path))
    if args.demo:
        for line in ['原文 |XX','把青羽 X 改为 Y','记住 第2个','原文 |XXX','把青羽 X 改为 Y',
                     '记住 右边最外','原文 |XXXX','把青羽 X 改为 Y','查看','取消']:
            print('›',line)
            print(desk.respond(line)['message'])
        return
    print(HELP)
    print('只在本次会话保留。' if not path else '明文保存约定和别名，文稿与许可不保存。档案位于 '+str(path))
    while True:
        try:
            line=input('› ')
        except (EOFError,KeyboardInterrupt):
            return
        if line.strip()=='退出':
            return
        if line.strip()=='帮助':
            print(HELP)
            continue
        print(desk.respond(line)['message'],flush=True)

if __name__=='__main__':
    try:
        main()
    except Exception as e:
        print('已停止，未继续执行。'+str(e),file=sys.stderr)
        sys.exit(1)
