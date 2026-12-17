"""Read the original public dialogue table without substituting questions from the parser."""
import re
from pathlib import Path

TABLE=Path(__file__).resolve().parents[3]/'docs/cognition/d0-cases-v0.1.md'
PAIR={'known':{'甲今':3,'乙今':5}}
ENVS={13:PAIR,14:PAIR,15:dict(sensors={'甲今':[3]},blocked=['甲今']),
      17:dict(relation='copy'),18:dict(relation='independent'),19:dict(relation='opposed'),
      20:dict(known={'甲昨':2,'甲今':4}),21:dict(known={'甲今':2}),
      22:dict(relation='opposed',cap=1),23:dict(fail_add_once=True),
      24:dict(relation='rule',next_b=1)}

def scripts():
    for line in TABLE.read_text(encoding='utf8').splitlines():
        if not re.match(r'^\|\d\d[ |]',line): continue
        key,a,b,c=line.split('|')[1:5]
        i=int(key[:2])
        for letter,change in zip('甲乙丙',['',b,c]):
            turns=a.split('/')
            if change:
                k,phrase=change.split(' ',1)
                turns[int(k)-1]=phrase
            yield i,letter,ENVS.get(i,{}),turns
