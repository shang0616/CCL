"""Public, human-authored inputs. No answer, branch label or policy information on wire."""
def size(slot, n, v=1):
    return [0,slot,v,n,0,0,0,0]


def say(slot, sign, world=1, lo=1, hi=9, query=0, kind=1, v=1):
    return [kind,slot,v,sign,world,lo,hi,query]


def remove(slot, v=1, width=False):
    return [-1 if width else 10,slot,v,0,0,0,0,0]


def opening():
    return {
        'a':[size(1,4),say(1,1),size(9,12),say(2,-1,kind=4)],
        'b':[size(14,7),say(8,1),size(2,7),say(1,1),say(5,-1,world=2)],
        'c':[size(5,3),say(12,1),say(2,-1,lo=5,hi=5),size(1,10)],
        'd':[size(16,32),say(6,1),say(5,-1,hi=4),say(11,1),size(4,6)]
    }


def continuation():
    return {
        'a':[say(3,-1),remove(3),remove(9,width=True),size(9,2,2),say(3,-1,lo=6,v=2),say(5,1)],
        'b':[remove(14,width=True),remove(8),remove(1),say(8,-1,v=2),say(1,1,v=2),remove(8,2)],
        'c':[say(3,-1),remove(3),remove(2),say(2,-1,query=1,v=2),size(16,18),remove(1,width=True)],
        'd':[remove(16,width=True),say(10,-1),size(3,17),remove(10),say(10,1,v=2),remove(10,2)]
    }


def challenges():
    # Insertions only. No withdrawal dependencies can be invalidated by taking a subset.
    return {
        'e':([size(1,5),say(4,1)], [size(6,1),say(7,1),size(4,8),say(2,-1,query=3),size(2,3)]),
        'f':([size(14,7)], [say(3,-1,kind=4),size(8,11),say(9,1,lo=6),size(12,4),say(5,1)]),
        'g':([size(3,12)], [say(14,1),size(5,12),say(1,-1,world=2),size(2,16),say(2,1)]),
        'h':([size(9,6),say(6,1)], [size(7,31),size(2,2),say(1,1),size(3,8),say(5,-1,hi=4)])
    }
