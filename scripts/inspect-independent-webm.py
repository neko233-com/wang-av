#!/usr/bin/env python3
# Tiny developer-only data probe for independent synthetic finite WebM fixture.
from pathlib import Path
import hashlib,subprocess,sys
ff=Path(sys.argv[1]).resolve(strict=True);src=Path(sys.argv[2]).resolve(strict=True);out=Path(sys.argv[3]);assert hashlib.sha256(ff.read_bytes()).hexdigest()=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e';assert hashlib.sha256(src.read_bytes()).hexdigest()=='72004aba8fb38049b3503c1ec6cc17c07995144b240ff43aabc415a6ac61eb2b';assert not out.exists()
subprocess.run([str(ff),'-nostdin','-v','error','-i',str(src),'-map','0:v:0','-c','copy','-f','webm',str(out)],check=True,timeout=10)
b=out.read_bytes();assert len(b)<65536
masters={0x1a45dfa3,0x18538067,0x114d9b74,0x4dbb,0x1549a966,0x1654ae6b,0xae,0xe0,0x1f43b675,0x1c53bb6b,0xbb,0xb7,0x1254c367,0x7373,0x63c0,0x67c8,0xa0}
def vint(at,end,isid):
    assert at<end and b[at]>0;mask=128;n=1
    while not b[at]&mask:mask>>=1;n+=1
    assert n<=(4 if isid else 8) and at+n<=end
    v=int.from_bytes(b[at:at+n],'big');v=v if isid else v^(1<<(7*n));assert isid or v!=(1<<(7*n))-1
    return v,at+n

def walk(start,end,depth=0):
    assert depth<=8;a=start
    while a<end:
        id,p=vint(a,end,True);n,p=vint(p,end,False);assert p+n<=end
        print(' '*depth,hex(id),a,p,n,(b[p:p+n].hex() if n<=20 and id not in masters else ''))
        if id in masters:walk(p,p+n,depth+1)
        a=p+n
    assert a==end
print('sha',hashlib.sha256(b).hexdigest(),'bytes',len(b));walk(0,len(b))
