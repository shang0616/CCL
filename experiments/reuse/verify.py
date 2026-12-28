"""Offline check of saved results. Does not launch S0 or rewrite any batch."""
import json
from pathlib import Path
from tempfile import TemporaryDirectory

from contrast import verify
from review import audit, check


def offline(base):
    # The initial audit predates the two post hoc batches. Give it exactly its original input.
    log = (base/'usage.jsonl').read_bytes().splitlines(keepends=True)
    entries = [json.loads(line) for line in log]
    names = [e['stage'] for e in entries]
    check(names[-3:]==['audit','contrast','contrast-audit'],'unexpected stages')
    with TemporaryDirectory() as d:
        root = Path(d)
        (root/'usage.jsonl').write_bytes(b''.join(log[:-3]))
        for stage in names[:-3]:
            (root/stage).mkdir()
            for file in ('raw.jsonl','result.json'):
                src = base/stage/file
                if src.is_file():
                    (root/stage/file).write_bytes(src.read_bytes())
        first = audit(root)
    check(first==json.loads((base/'audit/result.json').read_bytes()),'first audit drift')
    second = verify(base)
    check(second==json.loads((base/'contrast-audit/result.json').read_bytes()),'contrast drift')
    print(json.dumps(dict(calls=sum(e['calls'] for e in entries),prefixes=first['counts']['prefixes'],
                          steps_wins=first['cheaper'],verified=True)))


if __name__=='__main__':
    import sys
    base = Path(sys.argv[1]) if len(sys.argv)==2 else Path(__file__).resolve().parents[2]/'docs/evidence/reuse'
    offline(base)
