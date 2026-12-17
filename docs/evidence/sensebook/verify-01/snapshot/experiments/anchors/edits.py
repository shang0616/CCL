"""Replace exactly one ASCII X in a new private value. No filesystem edits."""
from ports import actual
from array import array
import sqlite3

def change(port,text,i,n,allowed,version):
    if not allowed or version!=1 or n!=1:
        return ['denied',text.encode().hex()]
    rx=actual(port,text,i,n,'X')
    if not rx[0]:
        return ['miss',text.encode().hex(),rx]
    if port in (1,3):
        db=sqlite3.connect(':memory:')
        try:
            db.execute('create table item(v)')
            db.execute('insert into item values(?)',(text if port==1 else text.encode(),))
            db.execute("update item set v=substr(v,1,?-1)||'!'||substr(v,?+1)",(i,i))
            result=db.execute('select cast(v as blob) from item').fetchone()[0]
        finally:
            db.close()
    elif port==0:
        result=(text[:i]+'!'+text[i+1:]).encode()
    elif port==2:
        b=bytearray(text.encode())
        b[i]=33
        result=bytes(b)
    else:
        words=array('H',text.encode('utf-16-le'))
        words[i]=33
        result=words.tobytes().decode('utf-16-le').encode()
    return ['applied',result.hex(),rx]
