"""Predeclared paired fixtures. No solver, oracle or file access."""
from cases import event as e, case as c, drop as d

def formal():
    a,b=e(1,1,1),e(1,2,2)
    rule=e(3,3,a=1,b=2)
    independent=e(1,4,u=78)
    dependent=e(8,4,a=3,u=78)
    pos=e(1,1)
    neg=e(1,2,s=-1)
    copy=e(8,2,a=1)
    echo=e(8,3,a=2)
    teacher=e(4,1)
    document=e(5,2,a=1)
    arithmetic=e(2,8,4,0)
    return [
        # 01 (A and B) or C. C independent, copied, withdrawn or surviving.
        c('done/1/1 +4:4',a,b,rule,independent,d(1)),
        c('done/0/0',a,b,rule,dependent,d(1)),
        c('done/1/1 +3:1.2',a,b,rule,dependent,d(4)),
        c('done/1/1 +3:1.2,+4:1.2',a,b,rule,dependent),
        # 02 Several paths, same root vs separate roots.
        c('done/1/1 +1:1,+2:1,+3:1',pos,copy,echo),
        c('done/0/0',pos,copy,echo,d(1)),
        c('done/1/1 +1:1,+2:1,+3:1',pos,copy,e(8,3,a=1)),
        c('done/1/1 +3:3',pos,copy,e(1,3,u=11),d(1)),
        # 03 A background citation is not a dependency.
        c('done/1/1 +2:2',pos,e(1,2,a=1),d(1)),
        c('done/0/0',pos,copy,d(1)),
        c('done/1/1 +2:2',teacher,e(1,2,a=1),d(1)),
        c('done/0/0',teacher,copy,d(1)),
        # 04 Teacher and document claims.
        c('done/0/0',teacher),
        c('done/0/0',teacher,document),
        c('done/0/0',teacher,document,echo),
        c('done/2/2 -3:3',teacher,document,e(1,3,s=-1)),
        # 05 Forecast and fiction.
        c('done/0/0',e(6,1)),
        c('done/0/0',e(7,1),copy),
        c('done/1/1 +2:2',e(6,1),e(1,2,a=1)),
        c('done/0/0',e(7,1),e(1,2,w=2,a=1)),
        # 06 Time and world, including expiry inherited from a parent.
        c('done/1/1 +1:1,+2:1',e(1,1,h=4),copy,t=4),
        c('done/0/0',e(1,1,h=4),copy,t=5),
        c('done/1/1 +1:1',pos,e(1,2,s=-1,w=2)),
        c('done/2/2 -2:2',pos,e(1,2,s=-1,w=2),w=2),
        # 07 Reusing a slot cannot revive its old descendants.
        c('done/1/1 +4:4',pos,copy,d(1),e(1,1,v=2)),
        c('done/2/2 -4:4',pos,copy,d(1),e(1,1,s=-1,v=2)),
        c('done/1/1 +4:4,+5:4',pos,copy,d(1),e(1,1,v=2,u=71),e(8,5,a=4)),
        c('reject',pos,copy,d(1),e(1,1,v=2),d(1)),
        # 08 Negative support, genuine conflict, resolution.
        c('done/2/2 -1:1',neg),
        c('done/3/0 +1:1,-2:2',pos,neg),
        c('done/1/1 +1:1',pos,neg,d(2)),
        c('done/2/2 -2:2,-3:2',pos,neg,e(8,3,s=-1,a=2),d(1)),
        # 09 Truncated scans still carry evidence. Late revocation is applied.
        c('cut/0/0',pos,neg,cap=0),
        c('cut/1/0 +1:1',pos,neg,cap=1),
        c('cut/3/0 +1:1,-2:2',pos,neg,e(6,3),cap=2),
        c('cut/0/0',pos,d(1),cap=1),
        # 10 Open vs closed inventory.
        c('done/0/0',e(9,1,3),q=3),
        c('done/0/0',e(9,1,3),e(8,2,3,a=1),q=3),
        c('done/1/1 +2:2',e(9,1,3),e(1,2,3,a=1),q=3),
        c('done/2/2 -2:2',e(9,1,3),e(1,2,3,-1),q=3),
        # 11 Computation vs claims about it.
        c('done/1/1 +1:1',arithmetic,q=4,xyz=(17,28,45)),
        c('done/2/2 -1:1',arithmetic,q=4,xyz=(17,28,46)),
        c('done/0/0',e(4,8,4),q=4,xyz=(17,28,45)),
        c('done/2/2 -1:1,-2:1',arithmetic,e(8,9,4,-1,a=1),q=4,xyz=(17,28,46)),
        # 12 Missing support, invalid frame, real interpreter fault and recovery by fresh replay.
        c('done/0/0',a),
        c('reject',a,e(3,3,a=1,b=2)),
        c('fault',pos,fault=True),
        c('done/1/1 +1:1',pos),
    ]
