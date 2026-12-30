# Maintainer-only tiny synthetic real MP4 interop. Never a runtime dependency.
from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,tempfile
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True); wang=Path(sys.argv[3]).resolve(strict=True)
def digest(p):return hashlib.file_digest(p.open('rb'),'sha256').hexdigest()
assert digest(ff)==sys.argv[2] and digest(wang)==sys.argv[4]
def run(args,work):
 r=subprocess.run([str(x) for x in args],cwd=work,env={'PATH':'/usr/bin:/bin','HOME':str(work),'CWANG':'0','GIT_ALLOW_PROTOCOL':'none'},capture_output=True,timeout=10)
 assert r.returncode==0,(args[0],r.stderr[:3000]);return r
with tempfile.TemporaryDirectory(prefix='wang-fmp4-interop-') as tmp:
 w=Path(tmp); file=w/'fragment.mp4'; data=w/'packet-stream.bin'
 run([ff,'-v','error','-nostdin','-f','lavfi','-i','testsrc2=size=16x16:rate=2','-frames:v','2','-c:v','mpeg4','-bf','0','-g','2','-movflags','empty_moov+default_base_moof+frag_keyframe','-f','mp4',file],w)
 assert 0<file.stat().st_size<65536; raw=file.read_bytes();pos=0;boxes=[]
 while pos<len(raw):
  assert len(raw)-pos>=8;size,typ=struct.unpack_from('>I4s',raw,pos);header=8
  if size==1:assert len(raw)-pos>=16;size=struct.unpack_from('>Q',raw,pos+8)[0];header=16
  elif size==0:size=len(raw)-pos
  assert header<=size<=len(raw)-pos;boxes.append((typ,pos,header,size));pos+=size
 moofs=[(i,b) for i,b in enumerate(boxes) if b[0]==b'moof'];assert len(moofs)==1
 i,(_,off,head,size)=moofs[0];assert head==8 and i+1<len(boxes)
 typ,mdat,mh,ms=boxes[i+1];assert typ==b'mdat' and mdat==off+size
 (w/'Fmp4Fragment.wang').write_bytes((root.parent/'src'/'Fmp4Fragment.wang').read_bytes())
 # One exact bounded generated source only from the original synthetic file.
 fixture='import "Fmp4Fragment.wang" as Fmp4;\nfn main(){\n'+f'const p=Fmp4.ParseFmp4Fragment(Crypto.HexDecodeBytes("{raw[off:off+size].hex()}"),{off},{mdat},{mh},{ms},1048576,4);\n'+'if(!p.Ok){Panic(p.Error);}\nIo.Println(ToString(p.SampleCount()));\nfor i in 0..p.SampleCount(){const a=p.SampleAt(i);Assert(a.Ok);Io.Println(ToString(a.Offset)+","+ToString(a.Size)+","+ToString(a.Dts)+","+ToString(a.Duration)+","+ToString(a.Pts)+","+ToString(a.Flags));}\n}\n'
 (w/'Main.wang').write_text(fixture)
 res=run([wang,'run',w/'Main.wang'],w);assert not res.stderr and len(res.stdout)<4096
 lines=res.stdout.decode().splitlines();assert len(lines)==3 and lines[0]=='2'
 samples=[tuple(map(int,line.split(','))) for line in lines[1:]];assert all(len(x)==6 for x in samples)
 run([ff,'-v','error','-nostdin','-i',file,'-map','0:v:0','-c:v','copy','-f','data',data],w)
 independent=run([ff,'-v','info','-nostdin','-debug_ts','-dump','-i',file,'-map','0:v:0','-c:v','copy','-f','null','-'],w)
 assert 0<data.stat().st_size<65536
 elementary=data.read_bytes(); assert b''.join(raw[off:off+n] for off,n,*_ in samples)==elementary
 assert samples[0][0]==mdat+mh and samples[1][0]==samples[0][0]+samples[0][1] and samples[-1][0]+samples[-1][1]==mdat+ms
 # Independent FFmpeg demuxer packet length and tick proof.
 log=independent.stderr.decode(errors='replace');assert len(log)<65536
 sizes=list(map(int,re.findall(r'^\s+size=(\d+)\s*$',log,re.M)))
 timing=[tuple(map(int,row)) for row in re.findall(r'demuxer -> .*?pkt_pts:(\d+) .*?pkt_dts:(\d+) .*?duration:(\d+)',log)]
 assert sizes==[row[1] for row in samples] and timing==[(row[4],row[2],row[3]) for row in samples],(sizes,timing)
 print(json.dumps({'fileBytes':len(raw),'fileSha256':hashlib.sha256(raw).hexdigest(),'moofHex':raw[off:off+size].hex(),'moofOffset':off,'mdatOffset':mdat,'mdatHeader':mh,'mdatSize':ms,'packetBytes':len(elementary),'packetSha256':hashlib.sha256(elementary).hexdigest(),'samples':samples,'externalRuntime':False,'independentPacketSizes':sizes,'independentPtsDtsDuration':timing},separators=(',',':')))
