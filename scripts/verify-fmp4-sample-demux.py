#!/usr/bin/env python3
# Developer-only independent synthetic fMP4 packet-stream oracle. No runtime dependency.
from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,tempfile
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True);wang=Path(sys.argv[3]).resolve(strict=True)
def sha(b):return hashlib.sha256(b).hexdigest()
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert digest(ff)==sys.argv[2] and digest(wang)==sys.argv[4]
def run(args,w):
    r=subprocess.run([str(x) for x in args],cwd=w,env={'PATH':'/usr/bin:/bin','HOME':str(w),'CWANG':'0','GIT_ALLOW_PROTOCOL':'none'},capture_output=True,timeout=15)
    assert r.returncode==0,(args[0],r.stderr[:3000]);return r
with tempfile.TemporaryDirectory(prefix='wang-fmp4-demux-oracle-') as tmp:
    w=Path(tmp);file=w/'fragment.mp4';elementary=w/'packet-stream.bin'
    run([ff,'-v','error','-nostdin','-f','lavfi','-i','testsrc2=size=16x16:rate=2','-frames:v','2','-c:v','mpeg4','-bf','0','-g','2','-movflags','empty_moov+default_base_moof+frag_keyframe','-f','mp4',file],w)
    raw=file.read_bytes();assert len(raw)==1564 and sha(raw)=='17127441546babba7bc4743eb7c4d1711cc81f74e07e942d5d6211eb92167812'
    boxes=[];at=0
    while at<len(raw):
        assert len(raw)-at>=8;n,typ=struct.unpack_from('>I4s',raw,at);head=8
        if n==1:assert len(raw)-at>=16;n=struct.unpack_from('>Q',raw,at+8)[0];head=16
        elif n==0:n=len(raw)-at
        assert head<=n<=len(raw)-at;boxes.append((typ,at,head,n));at+=n
    ids=[i for i,b in enumerate(boxes) if b[0]==b'moof'];assert len(ids)==1;i=ids[0]
    _,moof,head,ms=boxes[i];typ,mdat,mh,ds=boxes[i+1];assert head==8 and typ==b'mdat' and mdat==moof+ms
    fragment=raw[moof:mdat+ds];assert len(fragment)==658
    for name in ('IsoBmffStream.wang','Fmp4Fragment.wang','Fmp4SampleDemux.wang'):
        source=root/name
        if not source.exists():source=root.parent/'src'/name
        (w/name).write_bytes(source.read_bytes())
    code='import "Fmp4SampleDemux.wang" as D;\nfn main(){\nconst raw=Crypto.HexDecodeBytes("'+fragment.hex()+'");\n'
    code+='''
const d=D.CreateFmp4SampleDemux(65536,1048576,4,512,7);
var at:int32=0;
while(at<raw.Len()){
 var end=at+7;if(end>raw.Len()){end=raw.Len();}const chunk=raw.Slice(at,end);var off:int32=0;
 while(off<chunk.Len()){
  const e=d.Push(chunk,off);Assert(e.Ok);off+=e.Consumed;
  if(d.PendingSample()){
   const p=d.Take();Assert(p.Ok);Io.Println(ToString(p.Offset)+","+ToString(p.Dts)+","+ToString(p.Pts)+","+ToString(p.Duration)+","+ToString(p.Flags)+","+Crypto.HexEncode(p.Data));
  }else{Assert(e.Consumed>0);}
 }
 at=end;
}
Assert(d.Finish()&&d.Finished()&&d.Offset()==raw.Len() as int64);
}
'''
    (w/'Main.wang').write_text(code)
    strict=json.loads(run([wang,'check','Main.wang','--ownership','--json'],w).stdout);assert strict['ok'] and not strict['diagnostics']
    source=run([wang,'run','Main.wang'],w);assert not source.stderr
    run([wang,'build','Main.wang','--target','macos','-o',w/'native'],w)
    native=run([w/'native'/'Main'],w);assert not native.stderr and native.stdout==source.stdout
    rows=[]
    for line in source.stdout.decode().splitlines():
        o,d,p,t,f,data=line.split(',');rows.append((int(o),int(d),int(p),int(t),int(f),bytes.fromhex(data)))
    assert len(rows)==2
    run([ff,'-v','error','-nostdin','-i',file,'-map','0:v:0','-c:v','copy','-f','data',elementary],w)
    independent=run([ff,'-v','info','-nostdin','-debug_ts','-dump','-i',file,'-map','0:v:0','-c:v','copy','-f','null','-'],w)
    payload=elementary.read_bytes();assert len(payload)==538 and sha(payload)=='3de7d1999a8b6a570a8b107fe5b4f14e8c8c9613579418eb9c1e906e67e72153'
    sizes=list(map(int,re.findall(r'^\s+size=(\d+)\s*$',independent.stderr.decode(errors='replace'),re.M)))
    ticks=[tuple(map(int,x)) for x in re.findall(r'demuxer -> .*?pkt_pts:(\d+) .*?pkt_dts:(\d+) .*?duration:(\d+)',independent.stderr.decode(errors='replace'))]
    assert sizes==[321,217]==[len(x[5]) for x in rows] and ticks==[(x[2],x[1],x[3]) for x in rows]
    assert b''.join(x[5] for x in rows)==payload and all(fragment[x[0]:x[0]+len(x[5])]==x[5] for x in rows)
    assert rows[0][0]==ms+mh and rows[1][0]==rows[0][0]+321 and rows[1][0]+217==len(fragment)
    print(json.dumps({'fileSha256':sha(raw),'fragmentBytes':len(fragment),'fragmentSha256':sha(fragment),'elementarySha256':sha(payload),'strict':strict,'sourceNativeIdentical':True,'samples':[{'offset':x[0],'dts':x[1],'pts':x[2],'duration':x[3],'flags':x[4],'bytes':len(x[5]),'sha256':sha(x[5])} for x in rows],'scope':'bounded one actual moof+mdat payload demux, independent developer FFmpeg oracle, no runtime dependency'},separators=(',',':')))
