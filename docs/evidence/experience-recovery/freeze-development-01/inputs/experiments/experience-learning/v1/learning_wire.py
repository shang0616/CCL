"""Production framing only: no policy scoring or experience update here."""
def frame(tag,payload):return [tag,len(payload),*payload]
def encode(values):return (''.join(str(v)+'\n' for v in values)).encode('utf-8')
def initial(rep=1,enabled=1,experiment=1):return [1,experiment,1,rep,enabled,0,0,0,0,0,0,0,0]
def header(state,op=1,phase=1):
    return [1,op,phase,*state[1:5],state[5]+1 if phase==1 else 0,state[5]]
def request(state,op=1,phase=1,decision=None,feedback=None):
    values=frame(300,header(state,op,phase))+frame(310,state)
    if op==2:values+=frame(320,decision)+frame(330,feedback)
    return values+frame(399,[])
def decision(response):
    h=response['header'];return [*h[3:7],h[7],h[8],response['arm'],response['reason']]
def decode(output):
    if not isinstance(output,list) or any(not isinstance(v,str) for v in output):raise ValueError('non-integer output')
    values=[int(v) for v in output]
    if any(str(v)!=s for v,s in zip(values,output)):raise ValueError('noncanonical integers')
    if len(values)==12 and values[:2]==[950,8] and values[-2:]==[499,0]:
        return dict(kind='error',body=values[2:10])
    if len(values)!=31 or values[:2]!=[400,12] or values[14:16]!=[310,13] or values[-2:]!=[499,0]:raise ValueError('not one result/state/end')
    return dict(kind='result',header=values[2:11],arm=values[11],reason=values[12],reward=values[13],state=values[16:29])
