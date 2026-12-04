"""Normal CCL source-workspace launcher: build first, then use its pinned binary."""
import argparse
import sys
from entry_build import EntryError,build_and_launch,spawn_gui


def main(argv=None):
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--run-id')
    parser.add_argument('--smoke-test',action='store_true',help='hidden engineering check, not a participant test')
    args=parser.parse_args(argv)
    try:
        receipt,_=build_and_launch(run_id=args.run_id,starter=lambda receipt:spawn_gui(receipt,args.smoke_test))
        print('CCL构建成功，已创建窗口进程。构建记录：'+str(receipt));return 0
    except EntryError as error:
        print(error.code+': '+str(error),file=sys.stderr)
        if error.receipt:print('构建记录：'+str(error.receipt),file=sys.stderr)
        return 1


if __name__=='__main__':raise SystemExit(main())
