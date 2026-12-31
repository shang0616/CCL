"""Finite opportunity check, before native code. Direct enumeration, no path solver."""
from itertools import permutations,product
import json

EDGES = list(permutations(range(3),2))
INF = 3000

def check():
    def cost(g,i,j):
        return g.get((i,j),INF)
    def best(g,t):
        if not t:
            return 0
        k = 3-t
        return min(cost(g,0,t),cost(g,0,k)+cost(g,k,t))
    totals = dict(edits=0, replacement=0, changed=0, equal_infeasible=0, bad_certificate=0)
    for labels in product((None,0,2),repeat=6):
        old = {edge:w for edge,w in zip(EDGES,labels) if w is not None}
        value = best(old,2)
        bound = [min(best(old,i),value) for i in range(3)]
        direct = cost(old,0,2)==value
        for edge in EDGES:
            for w in (None,0,2):
                if old.get(edge)==w:
                    continue
                g = old.copy()
                if w is None:
                    del g[edge]
                else:
                    g[edge] = w
                totals["edits"] += 1
                ok = all(bound[j]<=bound[i]+v for (i,j),v in g.items())
                tight = {(i,j) for (i,j),v in g.items() if bound[j]==bound[i]+v}
                same = value==best(g,2)
                a = (0,2) in tight
                b = {(0,1),(1,2)}<=tight
                justified = ok and (value==INF or a or b)
                totals["bad_certificate"] += justified != (ok and same)
                totals["replacement"] += justified and value<INF and not (a if direct else b)
                totals["changed"] += not same
                totals["equal_infeasible"] += same and not ok
    if totals["bad_certificate"] or not all(v for k,v in totals.items() if k!="bad_certificate"):
        raise ValueError(totals)
    return totals

if __name__=="__main__":
    print(json.dumps(check(),indent=2))
