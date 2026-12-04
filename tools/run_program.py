"""Run the existing interpreter or finite native path with an explicit host input."""
from pathlib import Path
import argparse
import json
import sys
import entry_build
import playground_model as model


def main():
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument('source',type=Path)
    parser.add_argument('--mode',choices=['interpret','native'],default='interpret')
    parser.add_argument('--input',type=Path)
    parser.add_argument('--json',action='store_true')
    for name in ('steps','quota-bytes','depth','output-bytes','fail-allocation'):parser.add_argument('--'+name,type=int)
    args=parser.parse_args()
    try:
        receipt=entry_build.prepare_build();compiler,_=entry_build.validate_receipt(receipt)
        limits={name:getattr(args,name) for name in ('steps','quota_bytes','depth','output_bytes','fail_allocation') if getattr(args,name) is not None}
        result=model.run_buffer(args.source.read_bytes().decode('utf-8'),args.source,compiler,mode=args.mode,input_path=args.input,limits=limits)
        print(json.dumps(result['payload'],ensure_ascii=False) if args.json else model.display_result(result))
        return result['exit_code']
    except (entry_build.EntryError,OSError,UnicodeError,ValueError) as error:
        print(str(error),file=sys.stderr);return 1


if __name__=='__main__':raise SystemExit(main())
