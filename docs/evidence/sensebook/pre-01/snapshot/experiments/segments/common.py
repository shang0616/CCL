"""Shared F/E1 read ledger and independent byte-level replay."""
from launch import r1
from run import require,put,rows,digest,packed
from pathlib import Path
import json,shutil,subprocess

read=r1('trial').read
wire=r1('audit')

def item(payload):
    return int(digest(packed(payload))[:15],16)+1

def probe(s,name,j,packet,act,spent):
    log=[]
    def run():
        log.extend(act())
        return log[0]
    event=read(s,name,'teach',j,item(packet),run,spent)
    return dict(key=event['key'],raw=log,bit=event['value'])

class Check:
    def __init__(self,d):
        self.calls=wire.wires(d)
        self.data,self.permissions=wire.facts(d,self.calls)
    def query(self,rec,name,j,packet,y):
        key=f'{name}/teach/{j}'
        require(rec['key']==key and self.permissions.pop(key)['ticket'] and
                self.data.pop(key)==[j,item(packet),y] and rec['bit']==rec['raw'][0]==y,'grant')
    def call(self,rec,name,args,ans):
        role,key,frame,response,_=self.calls.pop(rec['id'])
        require(role=='reason' and key==name and args==frame and ans==rec['out']==list(map(int,response)),
                'replay '+name)
    def done(self):
        require(not self.calls and not self.permissions and not self.data,'leftovers')

def ask(s,key,frame):
    n,result=s.call('reason',key,frame)
    require(result and result[0]!=9000,'invalid request')
    return dict(id=n,out=result)

JS="""const data=JSON.parse(require('fs').readFileSync(0,'utf8'));
function act([port,text,i,n,target]){
  const start=i-(port%2);
  const u=Math.floor(port/2);
  const mode=u===2?'utf16le':'utf8';
  const bytes=Buffer.from(text,mode);
  const got=u===0 ? Buffer.from(Array.from(text).slice(start,start+n).join('')) :
    u===1 ? bytes.subarray(start,start+n) : Buffer.from(text.slice(start,start+n),'utf16le');
  return [Number(got.equals(Buffer.from(target,mode))),got.toString('hex')];
}
process.stdout.write(JSON.stringify(data.map(act)));
"""

def native(out,checks):
    exe=Path(shutil.which('node')).resolve()
    payload=[x for x,_ in checks]
    result=subprocess.run([str(exe),'-e',JS],input=json.dumps(payload).encode(),capture_output=True,timeout=15)
    put(out/'node.json',dict(source=JS,sha=digest(exe.read_bytes()),args=payload,
        stdout=result.stdout.decode(),stderr=result.stderr.decode(errors='replace'),status=result.returncode))
    require(not result.returncode and json.loads(result.stdout)==[y for _,y in checks],'native')

def finish(d,out,score):
    put(out/'score.json',score)
    if d!=out:
        for name in ('score.json','node.json'):
            if (out/name).exists():
                require((d/name).read_bytes()==(out/name).read_bytes(),'separate process '+name)
