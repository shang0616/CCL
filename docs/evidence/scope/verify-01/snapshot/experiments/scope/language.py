"""Restricted Chinese surface grammar. A listener gets text, never the query code."""
import re
from scenario import OBJECTS,VALUES,FIELDS
def parse(text,domain):
    rev=re.search(r'撤回第(\d+)版',text)
    value=next((i for i,v in enumerate(VALUES[domain]) if v in text),-1)
    if '实际办成' in text:
        return [6,-1,0]
    if rev:
        return [2,-1,int(rev[1])]
    if '可能' in text:
        return [3,-1,0]
    if '本组' in text:
        return [1,value,2 if '改为' in text else 1]
    if value>=0:
        return [4 if '仅这次' in text else 5,value,0]
    return [0,-1,0]

def render(result):
    a,b,axis,who,group,d=result[8:]
    topic=f'{who}号，{group}组的{OBJECTS[d]}'
    field=FIELDS[d]
    if axis==1:
        # Order alternatives around the last event, never use it as present evidence.
        pick=[a//2,b//2]
        if result[3]==1:
            pick.reverse()
        options=[VALUES[d][i] for i in pick]
        focus='这次的'+field
    elif axis==2:
        topic+='的'+field+'定为'+VALUES[d][a//2]
        options=[['仅这次','今后也默认'][i%2] for i in (a,b)]
        focus='适用范围'
    else:
        raise ValueError('no gap')
    return topic+'，'+focus+'是'+ '还是'.join(options)+'？'

def respond(sentence,p,event):
    # Independent surface check. A mismatched binding cannot solicit a bit.
    m=re.fullmatch(r'(\d+)号，(\d+)组的(票件|例会)(.*)，([^，]+)是([^，？]+)还是([^，？]+)？',sentence)
    if not m:
        return 'reject'
    who,group,obj,qual,name,l,r=m.groups()
    d=p['domain']
    if (int(who),int(group),obj)!=(p['who'],p['group'],OBJECTS[d]):
        return 'reject'
    if not qual and name=='这次的'+FIELDS[d] and {l,r}==set(VALUES[d]):
        return event['actual']
    if name=='适用范围' and (l,r)==('仅这次','今后也默认') and event['text'].endswith('吧。'):
        if qual=='的'+FIELDS[d]+'定为'+VALUES[d][event['actual']]:
            return event['enduring']
    return 'reject'
