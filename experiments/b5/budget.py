"""A separate Job object for each counted B5 action. Existing evidence is append-only."""
from contextlib import contextmanager
from hashlib import sha256
import json
import os
from pathlib import Path
import sys
import threading
import traceback

HERE = Path(__file__).resolve().parent
ROOT = HERE.parents[1]
BASE = ROOT/'docs/evidence/b5'
sys.path.insert(0,str(ROOT))
from experiments.e1.v1.meter import Meter


def read(path):
    return json.loads(path.read_bytes())


def digest(path):
    return sha256(path.read_bytes()).hexdigest()


def write(path,obj):
    with path.open('x',encoding='utf8',newline='\n') as f:
        json.dump(obj,f,indent=2,ensure_ascii=False)
        f.write('\n')


@contextmanager
def action(name,planned=0):
    meter = Meter()
    limits = read(HERE/'contract.json')['limits']
    BASE.mkdir(parents=True,exist_ok=True)
    ledger = BASE/'usage.jsonl'
    history = [json.loads(line) for line in ledger.read_bytes().splitlines()] if ledger.exists() else []
    total = lambda key:sum(x[key] for x in history)
    if (total('calls')+planned>limits['ccl_calls'] or any(x['action']==name for x in history)
            or total('cpu')>115 or total('wall')>290):
        raise ValueError('no room or repeated action')
    folder = BASE/name
    folder.mkdir(exist_ok=False)
    done = threading.Event()
    account = dict(action=name,calls=0,passed=False)
    def finish():
        account.update(meter.sample())
        with ledger.open('a',encoding='utf8') as f:
            print(json.dumps(account),file=f)
        print(account,flush=True)
    def guard():
        while not done.wait(.15):
            t = meter.sample()
            if (total('cpu')+t['cpu']>=118 or total('wall')+t['wall']>=298 or
                    sum(p.stat().st_size for p in BASE.rglob('*') if p.is_file())>11*1024**2):
                finish()
                os._exit(2)
    thread = threading.Thread(target=guard,daemon=True)
    thread.start()
    try:
        yield folder,account,meter
        account['passed'] = True
    except BaseException:
        write(folder/'error.json',dict(traceback=traceback.format_exc()))
        raise
    finally:
        done.set()
        thread.join()
        finish()
