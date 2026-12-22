"""Public inputs and hand predictions. These labels stay outside the CCL request."""
from dataclasses import dataclass


@dataclass(frozen=True)
class Case:
    key: str
    code: tuple
    data: tuple = ()
    status: int = 0   # application status in direct execution
    result: tuple = ()
    site: int = 0     # zero based fault/return pc, or next pc on fuel exhaustion
    slots: int = 0
    cap: int = 1
    app: int = 64
    middle: int = 65536
    outer: int = 65536


RET = (4,1,0,0)
EMIT = (5,0,0,0)
READ = (1,3,2,0,5,3,0,0)


def cases():
    for n in (224,225,384,385,576,577):
        # Not monotonic. Copying the length or the adjacent cell is observable.
        data = tuple(31*i-873 for i in range(n))
        yield Case(f'last-{n}', (0,2,n-1,0)+READ+RET, data, result=(31*n-904,), site=3, app=4)
    yield Case('first', READ+RET, (-17,55), result=(-17,), site=2)
    yield Case('empty', EMIT+(1,2,1,0)+RET, status=3, site=1)
    for key, addr in [('negative',-1),('right',2)]:
        yield Case(key, EMIT+(0,2,addr,0)+READ+RET, (9,11), 3, site=2)
    yield Case('slot', EMIT+(6,2,1,0)+RET, status=8, site=1)
    yield Case('refuse-8', EMIT+(0,2,8,0,4,2,0,0), status=7, site=2)
    yield Case('refuse-min', EMIT+(0,2,-2147483648,0,4,2,0,0), status=7, site=2)
    yield Case('add', EMIT+(0,2,2147483647,0,2,2,2,2)+RET, status=4, site=2)
    yield Case('capacity', EMIT+EMIT+RET, status=6, site=1)
    yield Case('app-budget', EMIT+RET, status=5, site=1, app=1)
    yield Case('mid-budget', EMIT+RET, result=(0,), site=1, middle=1)
    yield Case('outer-budget', EMIT+RET, result=(0,), site=1, outer=1)
    yield Case('restore', READ+RET, (-17,55), result=(-17,), site=2)
