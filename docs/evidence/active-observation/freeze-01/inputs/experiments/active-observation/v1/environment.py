"""Private static graph environment. Its only observation is a full adjacency list."""


class StaticGraph:
    def __init__(self,nodes,edges):
        if not isinstance(nodes,int) or not 1<=nodes<=16:
            raise ValueError('environment node bound')
        pairs=[tuple(p) for p in edges]
        if len(pairs)>64 or len(set(pairs))!=len(pairs) or any(len(p)!=2 or not all(isinstance(v,int) and 0<=v<nodes for v in p) for p in pairs):
            raise ValueError('environment edge contract')
        self.nodes=nodes
        self.__edges=frozenset(pairs)
        self.requests=[]

    def inspect(self,request):
        if len(request)!=7 or request[:2]!=[120,5]:
            raise ValueError('environment request frame')
        round_id,request_id,sequence,version,node=request[2:]
        if not 0<=node<self.nodes:
            raise ValueError('environment request node')
        self.requests.append(list(request))
        neighbors=sorted(v for u,v in self.__edges if u==node)
        return [130,6+len(neighbors),round_id,request_id,sequence,version,node,len(neighbors),*neighbors]
