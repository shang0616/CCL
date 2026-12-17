from launch import parent,BASE
from run import require,get,put
from teaching import teach,TAUGHT,NEW,card

def memory():
    require(parent()['passed'],'R19')
    data=[]
    for port in range(5):
        key=f'g{(port+1)%5}{port}'
        state=get(BASE/'public-01'/(key+'.json'))
        require(state['chosen']==port and state['relearn'],'recovery')
        data.append([key,state['chosen']])
    return data

def check(d):
    put(d/'ports.json',memory())
    gate=[]
    for group in range(4):
        def differs(pair,size):
            return teach(group,0,*pair,card(size,size,0),0)!=teach(group,1,*pair,card(size,size,0),0)
        gate.append([sum(differs(p,2) for p in TAUGHT),sum(differs(p,3) for p in TAUGHT),
                     sum(differs(p,3) for p in NEW)])
    put(d/'gate.json',gate)
    require(all(not x and y and z for x,y,z in gate),'no distinction')
