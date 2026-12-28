"""External, forward translation and request checks. Nothing here runs a subject."""
import re
from experiments.b18 import review
from experiments.b23.authority import Delivery, Request, permit


def unpack(frame):
    if len(frame)<5:
        return None
    a,b,rule,fuel = frame[:4]
    if not (1<=a<=16000 and 1<=b<=16000 and rule in (1,2) and 0<=fuel<=26):
        return None
    if len(frame)!=4+(a+b+3)//4 or any(x<0 or x>=2**32 for x in frame[4:]):
        return None
    data = b''.join(word.to_bytes(4,'little') for word in frame[4:])
    if any(data[a+b:]) or not re.fullmatch(rb'[\n -~]+',data[:a+b]):
        return None
    return data[:a],data[a:a+b],rule,fuel


def reference(raw,image,rule,fuel):
    # Public sources use canonical B23 whitespace. B18 recognizes additional formats.
    try:
        words = review.decode(raw)
        start, = (m.start() for m in re.finditer(rb'^fn prefix\(',raw,re.M))
    except ValueError:
        return [-2]
    lines = list(re.finditer(rb'^ *let +tape\b',image,re.M))
    if len(lines)!=1:
        return [-3]
    offset = lines[0].start()
    table = re.match(rb'    let tape = \[((?:0|[1-9][0-9]?)(?:,(?:0|[1-9][0-9]?)){53})\]\n',image[offset:])
    if not table or not image[:offset].endswith(b'\nfn main():\n'):
        return [-3]
    tape = list(map(int,table[1].split(b',')))
    if tape[:2]!=[1,26]:
        return [-3]
    diffs = [i//2 for i,(x,y) in enumerate(zip(words[2:],tape[2:])) if x!=y]
    if diffs and max(diffs)>=26-fuel:
        return [0,0,start,offset,26-max(diffs)]
    if fuel<26:
        return [-4,0,start,offset,fuel]
    # Derive suitability from the decoded table. The CCL checker uses the source.
    reverse = words[14]==3
    if words[10]==11 or (not reverse and (words[15]!=0 or words[45]!=1)):
        qualification = 2
    elif rule==2 and (reverse or words[26]!=1):
        qualification = 3
    else:
        qualification = 1
    return [1,qualification,start,offset,26]


def outer(parent,raw,image,rule):
    # Keep the original file, VM, packet and boundary certificate pinned.
    # Only the new request's allowed read order is supplied separately.
    src,_,header,frame,packet,_ = parent
    policy = {1:'any',2:'forward'}[rule]
    req = Request(src,policy,packet)
    record = Delivery((*frame[:-len(src)],*raw),policy,packet,(*header,*image))
    return permit(req,record)[0]
