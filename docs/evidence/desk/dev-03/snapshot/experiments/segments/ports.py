"""Only the environment side has access to these five actual readers."""
from array import array
import sqlite3,sys
from run import require

def actual(port,text,i,n,target):
    require(0<=i<=1024 and 0<n<=1024 and port in range(5),'scope')
    if port==0:
        got=text[i:i+n].encode()
    elif port==2:
        got=text.encode()[i:i+n]
    elif port==4:
        require(sys.byteorder=='little' and array('H').itemsize==2,'layout')
        got=array('H',text.encode('utf-16-le'))[i:i+n].tobytes()
    else:
        require(i>0,'one-based')
        con=sqlite3.connect(':memory:')
        try:
            value=con.execute('select substr(?, ?, ?)',(text if port==1 else text.encode(),i,n)).fetchone()[0]
            got=value.encode() if isinstance(value,str) else value
        finally:
            con.close()
    want=target.encode('utf-16-le' if port==4 else 'utf8')
    return [int(got==want),got.hex()]
