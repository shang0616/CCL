"""Smoke-check the shipped Windows wrapper, distinct from the one-shot study."""
import os,re,sys,subprocess
from pathlib import Path
HERE=Path(__file__).resolve().parent.parent
sys.path.insert(0,str(HERE))
from launch import lab
from run import Meter,digest,put,hashes,require

def main(name):
    require(re.fullmatch('cli-[0-9]+',name),'batch')
    dest=lab.ROOT/'docs/evidence/desk-entry'/name
    dest.mkdir(parents=True)
    exe=lab.ROOT/'启动初知.cmd'
    meter=Meter()
    status='incomplete'
    try:
        put(dest/'sources.json',{f.relative_to(lab.ROOT).as_posix():digest(f.read_bytes())
            for f in (exe,HERE/'console.py',HERE/'deskcore.py',Path(__file__),lab.APP)})
        commands=['原文 |XX','把青羽 X 改为 Y','记住 第2个','原文 |XXX','把青羽 X 改为 Y',
                  '记住 右边最外','原文 |XXXX','把青羽 X 改为 Y','确认 无效','查看','退出']
        p=subprocess.run([os.environ['COMSPEC'],'/d','/c',str(exe)],cwd=lab.ROOT,
            input=('\n'.join(commands)+'\n').encode(),capture_output=True,timeout=20)
        answer=p.stdout.decode('utf8','replace')
        put(dest/'actual.json',dict(input=commands,output=answer,stderr=p.stderr.decode(errors='replace'),code=p.returncode))
        require(p.returncode==0 and not p.stderr and '第2个、第3个' in answer and
                '预览  |XXXY' in answer and '确认码不匹配' in answer and '原文  |XXXX' in answer,'CLI')
        status='ok'
    finally:
        print(status,meter.sample())
        put(dest/'end.json',dict(status=status,**meter.sample()))
        put(dest/'seal.json',hashes(dest))
if __name__=='__main__':
    main(sys.argv[1])
