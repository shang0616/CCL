"""Read-only access to the external normative files. No hole locations returned to a selector."""
from launch import BASE
from run import require,put,digest,check_seal
from operations import perform,relay
from extra import offset
from urllib.request import urlopen
from pathlib import Path
import shutil,re

def fetch(folder,file,url):
    for attempt in range(2):
        try:
            with urlopen(url,timeout=10) as r:
                data=r.read(1000000)
            require(len(data)<1000000 and b'<html' not in data.lower()[:200],'data')
            with (folder/file).open('xb') as f:
                f.write(data)
            return data
        except OSError as e:
            put(folder/(file+str(attempt)+'.error'),str(e))
            if attempt:
                raise

def check(d):
    check_seal(BASE)
    require(digest((BASE/'seal.json').read_bytes())=='7d89279777ca3e4b6182776f174a9b6af269eb885284764e906ab07f3172d26e','baseline')
    icon=Path(shutil.which('iconv'))
    libs={str(p):digest(p.read_bytes()) for p in (icon,icon.with_name('libiconv-2.dll'))}
    xs=[[1,3,2],[253,255,254]]
    ex=[[perform(f,x) for x in xs] for f in (offset,relay)]
    require([[v[0] for v in g] for g in ex]==[[1,0],[0,0]],'pair')
    url='https://www.unicode.org/Public/MAPPINGS/ISO8859/'
    folder=d/'tables'
    folder.mkdir()
    fetch(folder,'license.txt','https://www.unicode.org/license.txt')
    manifest={}
    incomplete=stable=0
    for n in range(1,17):
        if n==12:
            continue
        name=f'8859-{n}.TXT'
        data=fetch(folder,name,url+name)
        codes={int(k,16) for k in re.findall(rb'(?mi)^0x([0-9a-f]{2})\s+0x[0-9a-f]+',data)}
        require({1,2,3}<=codes,'anchor')
        edges={x for i in (253,127,4,250,247) for x in range(i,i+3)}
        stable+=int(len(codes)==256)
        incomplete+=int(len(codes)<256 and edges<=codes)
        manifest[name]=digest(data)
    put(d/'gate.json',dict(source=url,manifest=manifest,tools=libs,anchors=xs,raw=ex,
                           diagnostic=bool(incomplete and stable)))
    require(stable and incomplete,'no room')
