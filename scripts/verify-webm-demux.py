#!/usr/bin/env python3
# Independent maintainer-only synthetic WebM sample extraction oracle.
from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,tempfile
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True);wang=Path(sys.argv[3]).resolve(strict=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert digest(ff)==sys.argv[2] and digest(wang)==sys.argv[4]
def run(args,w):
    r=subprocess.run([str(x) for x in args],cwd=w,env={'PATH':'/usr/bin:/bin','HOME':str(w),'CWANG':'0','GIT_ALLOW_PROTOCOL':'none'},capture_output=True,timeout=20)
    assert r.returncode==0,(args[0],r.stderr[:3000]);return r
with tempfile.TemporaryDirectory(prefix='wang-webm-demux-oracle-') as tmp:
    w=Path(tmp);test=root/'WebmDemux.test.wang';source=root/'WebmDemux.wang'
    if not test.exists():test=root.parent/'tests'/'WebmDemux.test.wang'
    if not source.exists():source=root.parent/'src'/'WebmDemux.wang'
    raw=bytes.fromhex(re.search(r'fn Raw\(\)->bytes\{return Crypto.HexDecodeBytes\("([0-9a-f]+)"\);\}',test.read_text()).group(1))
    assert len(raw)==1551 and sha(raw)=='7dfec375bb02cbf50fcf6bbb939c8a19bbe3d229fa50ccf83677a2d59d686df3'
    file=w/'actual.webm';file.write_bytes(raw);ivf=w/'actual.ivf'
    run([ff,'-nostdin','-v','error','-i',file,'-map','0:v:0','-c','copy','-f','ivf',ivf],w)
    bits=ivf.read_bytes();sig,ver,hs,codec,width,height,rate,scale,count,_=struct.unpack_from('<4sHH4sHHIIII',bits)
    assert(sig,ver,hs,codec,width,height)==(b'DKIF',0,32,b'VP80',16,16)
    packets=[];at=hs
    while at<len(bits):
        assert len(bits)-at>=12;n,ts=struct.unpack_from('<IQ',bits,at);at+=12;assert 0<n<=1024 and at+n<=len(bits);packets.append(bits[at:at+n]);at+=n
    assert [len(p) for p in packets]==[391,391,384]
    log=run([ff,'-v','info','-nostdin','-threads','1','-i',file,'-map','0:v:0','-fps_mode','passthrough','-vf','showinfo','-f','null','-'],w).stderr.decode()
    assert 'config in time_base: 1/1000' in log
    rows=[tuple(map(int,m)) for m in re.findall(r'n:\s*(\d+) pts:\s*(\d+).*?duration:\s*(\d+).*?s:16x16 .*?iskey:(\d+) type:I',log)]
    assert rows==[(0,0,33,1),(1,33,34,1),(2,67,33,1)]
    (w/'WebmDemux.wang').write_bytes(source.read_bytes())
    (w/'Webm.wang').write_bytes((source.parent/'Webm.wang').read_bytes())
    code='import "WebmDemux.wang" as D;\nfn main(){\nconst raw=Crypto.HexDecodeBytes("'+raw.hex()+'");\n'
    code+='''const d=D.CreateWebmDemux(4096,3,391,7);var at:int32=0;
while(at<raw.Len()){
 var end=at+7;if(end>raw.Len()){end=raw.Len();}const chunk=raw.Slice(at,end);const e=d.Push(chunk,0);Assert(e.Ok&&e.Consumed>0);at+=e.Consumed;
 if(d.PendingSample()){const s=d.Take();Assert(s.Ok);Io.Println(ToString(s.Index)+"|"+ToString(s.Offset)+"|"+ToString(s.Pts)+"|"+ToString(s.Duration)+"|"+Crypto.HexEncode(s.Data));}
}Assert(d.Finish());
}\n'''
    entry=w/'Main.wang';entry.write_text(code)
    strict=json.loads(run([wang,'check',entry,'--ownership','--json'],w).stdout);assert strict['ok'] and strict['diagnostics']==[]
    sourceOut=run([wang,'run',entry],w).stdout;built=w/'built';run([wang,'build',entry,'--target','macos','-o',built],w);nativeOut=run([built/'Main'],w).stdout;assert sourceOut==nativeOut
    expected=[]
    for i,(offset,(_,pts,dur,_),packet) in enumerate(zip([303,730,1157],rows,packets)):
        assert raw[offset:offset+len(packet)]==packet;expected.append(f'{i}|{offset}|{pts}|{dur}|{packet.hex()}')
    assert sourceOut==('\n'.join(expected)+'\n').encode()
    print(json.dumps({'scope':'finite single-track Wang WebM sample extraction; independent FFmpeg packet copy and decoded timing; developer-only, no runtime dependency','sourceNativeIdentical':True,'sourceStrict':strict,'fileSha256':sha(raw),'outputSha256':sha(sourceOut),'packets':[{'offset':off,'pts':pts,'duration':dur,'bytes':len(p),'sha256':sha(p)} for off,(_,pts,dur,_),p in zip([303,730,1157],rows,packets)]},separators=(',',':')))
