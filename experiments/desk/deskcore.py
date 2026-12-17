"""Bounded reference dialogue over one private text value. No arbitrary file actions."""
import os,re,secrets,json
from run import digest,packed,require
from ledger import infer,effect
from cues import positions
from ports import actual

def change(port,text,offset,n,allowed,version):
    # Local X -> Y. The historical R19 action always emits an exclamation mark.
    require(allowed and version==1 and port==2 and n==1,'permission')
    seen=actual(port,text,offset,n,'X')
    require(seen==[1,'58'],'stale occurrence')
    buf=bytearray(text.encode())
    buf[offset]=ord('Y')
    return ['applied',buf.hex(),seen]

NAMES=('左边最近','左边第二个','左边最外','右边最近','右边第二个','右边最外')
WORD=r'[\u4e00-\u9fffA-Za-z0-9·]{1,16}'
NUMS='一二三四五六七八九十'
def ordinal(s):
    if s in NUMS and len(s)==1:
        return NUMS.index(s)+1
    return int(s) if re.fullmatch('[1-9][0-9]{0,2}',s) else 0

def check_log(events):
    if not isinstance(events,list) or len(events)>256:
        raise ValueError('记录数量无效')
    for i,row in enumerate(events):
        if not isinstance(row,list) or len(row)!=7:
            raise ValueError('记录格式无效')
        k,a,b,v,l,r,z=row
        if not (all(type(m)==int for m in (k,v,l,r,z)) and 1<=v<=999 and
                all(isinstance(w,str) and re.fullmatch(WORD,w) for w in (a,b)) and
                0<=l<=96 and 0<=r<=96 and 0<=k<=3):
            raise ValueError('约定字段无效')
        if k==0 and not 0<=z<l+r or k==1 and not 0<=z<6:
            raise ValueError('位置无效')
        if k>=2 and not (1<=z<=i and events[z-1][1:4]==row[1:4] and events[z-1][0]<2):
            raise ValueError('引用不属于此约定')

class Memory:
    """Optional local single-writer profile. Only explicit conventions survive."""
    def __init__(self,path=None):
        self.path=path
        self.records=[]
        self.origin=None
        if path is not None and path.exists():
            if path.stat().st_size>131072:
                raise ValueError('记录过大')
            data=path.read_bytes()
            self.records=json.loads(data)
            self.origin=digest(data)
        check_log(self.records)

    def current(self):
        if not self.path:
            return True
        return self.origin==(digest(self.path.read_bytes()) if self.path.exists() else None)

    def store(self,changes):
        updated=self.records+changes
        check_log(updated)
        if self.path:
            path=self.path
            path.parent.mkdir(parents=True,exist_ok=True)
            lock=path.with_suffix('.lock')
            marker=lock.open('xb')
            try:
                if not self.current():
                    raise ValueError('同名档案已更新，请重启')
                data=packed(updated)
                draft=path.with_suffix('.'+secrets.token_hex(8)+'.new')
                with draft.open('xb') as out:
                    out.write(data)
                    out.flush()
                    os.fsync(out.fileno())
                os.replace(draft,path)
                self.origin=digest(data)
            finally:
                marker.close()
                lock.unlink()
        self.records=updated

    def frame(self,scope):
        rows=self.records
        people=sorted(set([scope[0]]+[e[1] for e in rows]))
        words=sorted(set([scope[1]]+[e[2] for e in rows]))
        def translate(a,b,v):
            return [1+people.index(a),1+words.index(b),v]
        return translate(*scope),[[e[0],*translate(*e[1:4]),*e[4:]] for e in rows]

class Desk:
    def __init__(self,runner,memory):
        self.runner=runner
        self.mem=memory
        self.person='访客'
        self.version=1
        self.alias=''
        self.doc=''
        self.rev=0
        self.pending=None
        self.serial=0
        self.writes=[]

    def scope(self):
        return [self.person,self.alias,self.version]

    def binding(self):
        return [self.scope(),self.doc,self.rev,digest(packed(self.mem.records))]

    def evidence(self):
        scope,rows=self.mem.frame(self.scope())
        return infer(self.runner,self.key+'/consider',scope,self.doc.replace('|','柳'),rows)

    def preview(self,idx,why):
        points=positions(self.doc)
        if not 0<=idx<len(points):
            return msg('absent','这个位置不存在，请重新指认。')
        offset=points[idx]
        text=self.doc[:offset]+'Y'+self.doc[offset+1:]
        plan=effect(self.runner,self.key+'/address',self.doc,idx,2)
        start,count=plan['out']
        if count!=1 or start!=len(self.doc[:offset].encode()):
            raise ValueError('地址复核未通过')
        token=secrets.token_hex(6)
        self.pending=(token,self.binding(),start,text)
        return msg('preview',f'{why}。拟将从左第 {idx+1} 个 X 改为 Y。\n预览  {text}\n同意请输入「确认 {token}」。也可以重新指认或取消。',
                   token=token,index=idx,preview=text)

    def propose(self):
        state=self.evidence()
        roots=state['roots']
        basis='、'.join('#'+str(i) for i in roots)
        k=state['choice']
        if k==-2:
            return msg('conflict',f'当前依据 {basis} 无法同时成立。请核查历史、撤回错误记录或更正。本次未修改。')
        if k==-3:
            return msg('absent',f'按 {basis} 没有对应的 X，未修改。')
        if k==-1:
            return msg('ask',(f'依据 {basis} 仍有歧义。' if roots else '没有这一用法的记录。')+
              state['question']+' 直接指认只管本次。要保留约定，请明确说“记住 右边第二个”等。')
        senses='、'.join(NAMES[i] for i in state['pairs'][::2])
        return self.preview(k,f'依据 {basis}（{senses}）'+('，当前这些解释指向同一处' if len(state['pairs'])>2 else ''))

    def respond(self,line):
        reply=self._handle(line)
        if reply['status']=='reject':
            self.alias=''
            reply['message']+=' 请重新提出目标。'
        return reply

    def _handle(self,line):
        self.serial+=1
        self.key=f'turn{self.serial}'
        prev=self.pending
        self.pending=None
        if len(line)>400 or any(not c.isprintable() for c in line):
            return msg('reject','请使用单行短文本。')
        # Never normalize the document payload or the approval line.
        if not line.lstrip().startswith(('原文','确认')):
            line=line.strip().rstrip('。').strip()
        if line=='查看':
            self.pending=prev
            return msg('view',f'{self.person}，约定版本 {self.version}，原文  {self.doc}')
        if line in ('取消','无对应位置','没有对应位置'):
            self.alias=''
            return msg('cancel','已取消本次请求。')
        if line.startswith('确认'):
            if not prev or line!='确认 '+prev[0] or prev[1]!=self.binding() or not self.mem.current():
                return msg('denied','确认码不匹配或已失效，请重新提出请求。')
            _,_,start,proposed=prev
            action=change(2,self.doc,start,1,True,1)
            if action[:2]!=['applied',proposed.encode().hex()]:
                raise ValueError('实写与预览不符')
            self.writes.append([self.serial,self.rev,self.doc,proposed,start])
            self.doc=proposed
            self.rev+=1
            self.alias=''
            return msg('applied','已修改内存副本  '+self.doc)
        if line.startswith('原文 '):
            text=line[3:]
            if not (0<len(text)<=240 and text.count('|')+text.count('柳')==1 and 0<text.count('X')<=96):
                return msg('reject','需要一个 | 或柳作为锚点，且包含 1 至 96 个 X。')
            self.doc=text
            self.rev+=1
            self.alias=''
            return msg('loaded','已载入新原文，旧指认与确认码作废。请说明要改哪个 X。')
        m=re.fullmatch('说话人 ('+WORD+')',line)
        if m:
            self.person=m[1]
            self.alias=''
            return msg('speaker','当前说话人 '+self.person)
        m=re.fullmatch('约定版本 ([1-9][0-9]{0,2})',line)
        if m:
            self.version=int(m[1])
            self.alias=''
            return msg('version','已切换约定范围。')
        if not self.doc:
            return msg('need','请先用“原文 X甲X|X乙X”载入一段文本。')
        m=re.fullmatch(r'把('+WORD+r') *X *改[成为] *Y',line)
        if m:
            self.alias=m[1]
            return self.propose()
        if not self.alias:
            return msg('need','请重新说明当前目标，例如“把青羽 X 改为 Y”。')
        if line=='历史':
            state=self.evidence()
            rows=[]
            for i,(kind,a,b,v,l,r,x) in enumerate(self.mem.records,1):
                if [a,b,v]==self.scope() and kind<2:
                    note=NAMES[x] if kind else f'左{l}右{r}时从左数第{x+1}个'
                    rows.append(f'#{i} {note} '+('有效' if i in state['roots'] else '已撤回'))
            self.pending=prev
            return msg('history','\n'.join(rows) or '当前没有记录。')
        m=re.fullmatch(r'(撤回|恢复) *#?([1-9][0-9]{0,2})',line)
        if m:
            kind=2 if m[1]=='撤回' else 3
            root=int(m[2])
            if root>len(self.mem.records) or self.mem.records[root-1][1:4]!=self.scope() or self.mem.records[root-1][0]>=2:
                return msg('denied','当前范围内没有这条依据。')
            self.mem.store([[kind,*self.scope(),0,0,root]])
            return self.propose()
        m=re.fullmatch(r'(?:(记住|更正|本次) *)?(.+)',line)
        if not m:
            return msg('reject','请输入位置或取消。')
        mode,phrase=m.groups()
        left=self.doc.replace('|','柳').split('柳')[0].count('X')
        right=self.doc.count('X')-left
        if phrase in NAMES:
            k=NAMES.index(phrase)
            side=list(reversed(range(left))) if k<3 else list(range(left,left+right))
            order=[0,1,-1][k%3]
            idx=side[order] if len(side)>order and side else -1
            claim=[1,*self.scope(),0,0,k]
        else:
            hit=re.fullmatch(r'第?([一二三四五六七八九十]|[1-9][0-9]?)个(?:X)?',phrase)
            if not hit:
                return msg('reject','未识别指认，未写入。请用“第2个”“右边最近”等，或取消。')
            idx=ordinal(hit[1])-1
            if not 0<=idx<left+right:
                return msg('absent','没有这个 X，未写入。')
            claim=[0,*self.scope(),left,right,idx]
        if mode not in ('记住','更正'):
            return self.preview(idx,'仅按本次指认')
        changes=[]
        if claim[0]==0:
            # Test representability in isolation before retiring ANY old roots.
            key=[1,1,1]
            checked=infer(self.runner,self.key+'/candidate',key,self.doc.replace('|','柳'),
                          [[0,*key,left,right,idx]])
            if checked['choice']!=idx:
                return msg('outside','这个位置超出已有六种用法，已保留原约定。可以用“本次 第3个”等临时指定。')
        if mode=='更正':
            changes=[[2,*self.scope(),0,0,r] for r in self.evidence()['roots']]
        self.mem.store(changes+[claim])
        response=self.propose()
        response['message']=f'已登记约定 #{len(self.mem.records)}。'+response['message']
        return response

def msg(status,message,**more):
    return dict(status=status,message=message,**more)
