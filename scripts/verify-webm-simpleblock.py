#!/usr/bin/env python3
# Developer-only independent finite SimpleBlock reference, no runtime FFmpeg.
from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,tempfile
root=Path(__file__).resolve().parent;ff=Path(sys.argv[1]).resolve(strict=True);wang=Path(sys.argv[3]).resolve(strict=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert digest(ff)==sys.argv[2] and digest(wang)==sys.argv[4]
def run(args,w):
    r=subprocess.run([str(x) for x in args],cwd=w,env={'PATH':'/usr/bin:/bin','HOME':str(w),'CWANG':'0','GIT_ALLOW_PROTOCOL':'none'},capture_output=True,timeout=20);assert r.returncode==0,(args[0],r.stderr[:3000]);return r
with tempfile.TemporaryDirectory(prefix='wang-simpleblock-oracle-') as tmp:
    w=Path(tmp);test=root/'WebmSimpleVideo.test.wang';src=root
    if not test.exists():test=root.parent/'tests'/'WebmSimpleVideo.test.wang';src=root.parent/'src'
    raw=bytes.fromhex(re.search(r'fn Raw\(\)->bytes\{return Crypto.HexDecodeBytes\("([0-9a-f]+)"\);\}',test.read_text()).group(1));assert len(raw)==1693 and sha(raw)=='039f6c8adb45f6a4c9377ae84cc8fc6acf25dd4f76dcb4fc647380e6cf615392'
    def vint(at,end,ident):
        assert at<end and raw[at]>0;mask=128;n=1
        while not raw[at]&mask:mask>>=1;n+=1
        assert n<=(4 if ident else 8) and at+n<=end;v=int.from_bytes(raw[at:at+n],'big')
        if not ident:v^=1<<(7*n);assert v!=(1<<(7*n))-1
        return v,at+n
    def elements(start,end):
        p=start;out=[]
        while p<end:
            ident,q=vint(p,end,True);n,q=vint(q,end,False);assert q+n<=end;out.append((ident,q,q+n));p=q+n
        assert p==end;return out
    def child(r):return elements(r[1],r[2])
    def one(rows,ident):
        a=[r for r in rows if r[0]==ident];assert len(a)==1;return a[0]
    def uint(r):return int.from_bytes(raw[r[1]:r[2]],'big')
    top=elements(0,len(raw));seg=one(top,0x18538067);rows=child(seg);info=child(one(rows,0x1549a966));track=child(one(child(one(rows,0x1654ae6b)),0xae));scale=uint(one(info,0x2ad7b1));duration=uint(one(track,0x23e383));assert (scale,duration)==(1000000,33366666)
    cluster=child(one(rows,0x1f43b675));base=uint(one(cluster,0xe7));packetRows=[]
    for ident,start,end in cluster:
        if ident!=0xa3:continue
        assert raw[start]==129 and raw[start+3]==128;pts=base+int.from_bytes(raw[start+1:start+3],'big',signed=True);packetRows.append((start+4,pts,raw[start+4:end]))
    assert [(off,pts,len(p)) for off,pts,p in packetRows]==[(455,0,391),(853,33,391),(1251,67,384)]
    webm=w/'independent.webm';webm.write_bytes(raw);ivf=w/'copy.ivf';run([ff,'-nostdin','-v','error','-i',webm,'-map','0:v:0','-c','copy','-f','ivf',ivf],w)
    bits=ivf.read_bytes();sig,ver,hs,codec,width,height,rate,scaleI,count,_=struct.unpack_from('<4sHH4sHHIIII',bits);assert (sig,ver,hs,codec,width,height)==(b'DKIF',0,32,b'VP80',16,16)
    at=hs;packets=[]
    while at<len(bits):
        assert len(bits)-at>=12;n,ts=struct.unpack_from('<IQ',bits,at);at+=12;assert 0<n<=1024 and at+n<=len(bits);packets.append(bits[at:at+n]);at+=n
    assert packets==[p for _,_,p in packetRows]
    log=run([ff,'-nostdin','-v','info','-threads','1','-i',webm,'-map','0:v:0','-fps_mode','passthrough','-vf','showinfo','-f','null','-'],w).stderr.decode();assert 'config in time_base: 1/1000' in log
    shown=[tuple(map(int,m)) for m in re.findall(r'n:\s*(\d+) pts:\s*(\d+).*?duration:\s*(\d+).*?s:16x16 .*?iskey:(\d+) type:I',log)];assert [(a,b,d) for a,b,c,d in shown]==[(0,0,1),(1,33,1),(2,67,1)]
    for name in ('WebmSimpleVideo.wang','EbmlReader.wang','EbmlWire.wang','Webm.wang'):(w/name).write_bytes((src/name).read_bytes())
    code='import "WebmSimpleVideo.wang" as D;\nfn main(){const raw=Crypto.HexDecodeBytes("'+raw.hex()+'");\n'
    code+='''const r=D.CreateSimpleVideoReader(4096,1024,100,3,391,7);var at:int32=0;
while(at<raw.Len()){
 var end=at+7;if(end>raw.Len()){end=raw.Len();}const chunk=raw.Slice(at,end);const e=r.Push(chunk,0);Assert(e.Ok&&e.Consumed>0);at+=e.Consumed;
 if(r.PendingSample()){const s=r.Take();Assert(s.Ok);Io.Println(ToString(s.Index)+"|"+ToString(s.Offset)+"|"+ToString(s.Pts)+"|"+ToString(s.TimestampScaleNs)+"|"+ToString(s.DefaultDurationNs)+"|"+Crypto.HexEncode(s.Data));}
}Assert(r.Finish());}\n'''
    entry=w/'Main.wang';entry.write_text(code);strict=json.loads(run([wang,'check',entry,'--ownership','--json'],w).stdout);assert strict['ok'] and strict['diagnostics']==[]
    vm=run([wang,'run',entry],w).stdout;built=w/'built';run([wang,'build',entry,'--target','macos','-o',built],w);native=run([built/'Main'],w).stdout
    expected=''.join(f'{i}|{off}|{pts}|{scale}|{duration}|{p.hex()}\n' for i,(off,pts,p) in enumerate(packetRows)).encode();assert vm==native==expected
    print(json.dumps({'scope':'independent finite WebM SimpleBlock, no lacing/inter/unknown-size; default duration metadata not per-frame inferred','fileSha256':sha(raw),'strict':strict,'sourceNativeIdentical':True,'outputSha256':sha(vm),'timestampScaleNs':scale,'defaultDurationNs':duration,'independentDecodedFrameTiming':shown,'packets':[{'offset':off,'pts':pts,'bytes':len(p),'sha256':sha(p)} for off,pts,p in packetRows]},separators=(',',':')))
