"""Development checks only. Invalid suffix invalidates the entire reply."""
from bench import batch, ROOT, ENV, need, Path
import sys

if __name__ == '__main__':
    if len(sys.argv)!=2 or not sys.argv[1].isdigit():
        raise SystemExit('check.py N')
    with batch(ROOT/'docs/evidence/reuse', 'check-'+sys.argv[1], Path(ENV['s0'])) as (folder,call):
        head = [0,1,1,4,0,0,0,0, 1,1,1,1,1,1,9,0]
        move = [0,2,1,9,0,0,0,0, 1,2,1,-1,1,1,9,0]
        for m in range(4):
            words = call('mode/'+str(m),'watch',[m,*head,*move])
            expected = [1,2,0,4,1] if m==3 else [3,2,4,9,3]
            need(list(map(int,words[-5:]))==expected,words)
        for i,bad in enumerate((head[:8],[10,1,2,0,0,0,0,0],[8,3,1,1,1,1,9,0],[1,3,1,1,1,9,7,0],[0])):
            need(call('bad/'+str(i),'watch',[2,*head,*bad])[-1]=='900',i)
