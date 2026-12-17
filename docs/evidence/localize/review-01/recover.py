"""Offline evaluation only. No Session, draw, learning or candidate execution."""
from pathlib import Path
import sys,traceback,shutil,json
HERE=Path(__file__).resolve()
sys.path.insert(0,str(HERE.parents[1]))
from launch import lab
from run import Meter,require,check_seal,put,get,hashes,digest,size

def main(name):
    meter=Meter()
    store=lab.STORE
    failed=store/'public-01'
    require(name in ('review-01','verify-01'),'offline only')
    prev=[0,0,0]
    for d in store.iterdir():
        check_seal(d)
        e=get(d/'end.json')
        for i,k in enumerate(('calls','cpu','wall')):
            prev[i]+=e[k]
    require(prev[0]<1000 and prev[1]<405 and prev[2]<880 and size(store)<29*2**20,'budget')
    h=digest((failed/'seal.json').read_bytes())
    require(h=='d0ba2142104388d30a476cb16de26a4eedd841565106d20c04878d3e2b658874','parent')
    original=get(failed/'start.json')['files']
    current=lab.files()
    key='experiments/localize/audit.py'
    require({k for k in current.keys()|original.keys() if current.get(k)!=original.get(k)}=={key},'source change')
    before=(failed/'snapshot'/key).read_bytes()
    require((lab.ROOT/key).read_bytes()==before.replace(b'node(sorted(keys))',b'node([list(x) for x in sorted(keys)])'),
            'only normalize array shape')
    from audit import review
    out=store/name
    out.mkdir()
    status='error'
    try:
        put(out/'start.json',dict(files=current,parent=h,prior=prev,status='offline audit only'))
        for p in (HERE,HERE.parents[1]/'audit.py'):
            shutil.copyfile(p,out/p.name)
        # Reproduce the type mismatch on the actual input, and check JSON byte identity.
        item=tuple(get(failed/'offset.json')[0][:3])
        require(item!=list(item) and json.dumps(item)==json.dumps(list(item)),'type')
        put(out/'diagnosis.json',dict(endpoint=item,old_equal=False,new_equal=True,json_same=True))
        if name=='review-01':
            # Evaluate the exact failed batch in a separate directory. Keep the failure untouched.
            path=out/'derived'
            path.mkdir()
            for p in failed.iterdir():
                if p.is_file() and p.suffix in ('.json','.jsonl') and p.name not in ('end.json','start.json','seal.json'):
                    shutil.copyfile(p,path/p.name)
                    require((path/p.name).read_bytes()==p.read_bytes(),'input integrity')
            review(path,path,False)
        else:
            path=store/'review-01/derived'
            for p in path.iterdir():
                if p.name not in ('score.json','node.json'):
                    require(p.read_bytes()==(failed/p.name).read_bytes(),'evidence drift')
            review(path,out,False)
        check_seal(failed)
        require(lab.files()==current and size(store)<31*2**20,'drift or budget')
        status='ok'
    except BaseException:
        (out/'failure.txt').write_text(traceback.format_exc(),encoding='utf8')
        raise
    finally:
        put(out/'end.json',dict(**meter.sample(),status=status,calls=0))
        put(out/'seal.json',hashes(out))
        print(name,get(out/'end.json'),size(store))
if __name__=='__main__':
    main(*sys.argv[1:])
