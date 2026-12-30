#!/usr/bin/env python3
"""Developer-only independent synthetic fMP4 init metadata/track-clock oracle."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys,tempfile
if not __debug__:raise SystemExit("assertions required")
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True);wang=Path(sys.argv[2]).resolve(strict=True);deps=Path(sys.argv[3]).resolve(strict=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
assert sha(wang.read_bytes())=='da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b'
pin={'Fmp4Init.wang':'fbf32c7ebf9f9b9bc7d9d51e20cc2fd980377d0a87741ab745beebcba5922dc4','Fmp4SampleDemux.wang':'482ee4d37df1c8d07303743267d903428db9bbe71f743c0db8723393b8ebf635','Fmp4Fragment.wang':'66dc00e613b7f0eaa1d03986b3d12aaa205ead2d5a92d35ccd905369591b38a3','IsoBmffStream.wang':'bafc93a50a54b453b8b9f5c3bdf3e90f47a5fffdd8f063e42799444270deacc8'}
def boxes(b,start,end):
 at=start;rows=[]
 while at<end:
  assert end-at>=8;n,k=struct.unpack_from('>I4s',b,at);assert 8<=n<=end-at;rows.append((k,at,n));at+=n
 assert at==end;return rows
def sub(b,row):return boxes(b,row[1]+8,row[1]+row[2])
def one(rows,k):
 r=[x for x in rows if x[0]==k];assert len(r)==1;return r[0]
def metadata(b):
 root=boxes(b,0,len(b));f=one(root,b'ftyp');moov=one(root,b'moov');assert f[1]==0 and f[2]==moov[1]
 t=one(sub(b,moov),b'trak');tk=one(sub(b,t),b'tkhd');m=one(sub(b,t),b'mdia');md=one(sub(b,m),b'mdhd');h=one(sub(b,m),b'hdlr');inf=one(sub(b,m),b'minf')
 table=one(sub(b,inf),b'stbl');sd=one(sub(b,table),b'stsd');entry=boxes(b,sd[1]+16,sd[1]+sd[2]);assert len(entry)==1;e=entry[0]
 track=struct.unpack_from('>I',b,tk[1]+(20 if b[tk[1]+8]==0 else 28))[0];scale=struct.unpack_from('>I',b,md[1]+(20 if b[md[1]+8]==0 else 28))[0];handler=b[h[1]+16:h[1]+20]
 if handler==b'vide':width,height=struct.unpack_from('>HH',b,e[1]+32);channels=rate=0
 else:
  assert handler==b'soun';width=height=0;channels=struct.unpack_from('>H',b,e[1]+24)[0];rate=struct.unpack_from('>I',b,e[1]+32)[0]//65536
 init=b[:moov[1]+moov[2]]
 return init,{'trackId':track,'timescale':scale,'handlerHex':handler.hex(),'sampleEntryHex':e[0].hex(),'sampleEntryOffset':e[1],'sampleEntryBytes':e[2],'majorBrandHex':b[8:12].hex(),'declaredWidth':width,'declaredHeight':height,'declaredChannels':channels,'declaredSampleRate':rate}
def line(tag,m):return tag+','+','.join(str(m[k]) for k in ('trackId','timescale','handlerHex','sampleEntryHex','sampleEntryOffset','sampleEntryBytes','majorBrandHex','declaredWidth','declaredHeight','declaredChannels','declaredSampleRate'))
with tempfile.TemporaryDirectory(prefix='fmp4-init-independent-') as td:
 d=Path(td)
 def run(args,timeout=15):
  r=subprocess.run([str(x) for x in args],cwd=d,env={'PATH':'/usr/bin:/bin','HOME':td,'CWANG':'0','GIT_ALLOW_PROTOCOL':'none'},capture_output=True,timeout=timeout);assert r.returncode==0,(args[0],r.stdout[-3000:],r.stderr[-3000:]);return r
 v=d/'video.mp4';a=d/'audio.mp4'
 common=['-movflags','empty_moov+default_base_moof+frag_keyframe','-f','mp4']
 run([ff,'-v','error','-nostdin','-f','lavfi','-i','testsrc2=size=16x16:rate=2','-frames:v','2','-c:v','mpeg4','-bf','0','-g','2',*common,v])
 vb=v.read_bytes();assert len(vb)==1564 and sha(vb)=='17127441546babba7bc4743eb7c4d1711cc81f74e07e942d5d6211eb92167812'
 vi,vm=metadata(vb);assert len(vi)==839 and vm['timescale']==16384 and vm['trackId']==1 and vm['handlerHex']=='76696465' and vm['sampleEntryHex']=='6d703476' and vm['declaredWidth']==vm['declaredHeight']==16
 fragment=vb[839:1497];assert sha(fragment)=='f0ed803f10e0baff0ee79fd20615511e8e1358825aa9babda89112635f371730'
 run([ff,'-v','error','-nostdin','-f','lavfi','-i','anullsrc=r=48000:cl=mono','-frames:a','2','-c:a','aac','-b:a','32k',*common,a])
 ab=a.read_bytes();assert len(ab)<=8192;ai,am=metadata(ab);assert am['trackId']==1 and am['timescale']==48000 and am['handlerHex']=='736f756e' and am['sampleEntryHex']=='6d703461'
 for f,h in pin.items():
  p=deps/f
  raw=p.read_bytes();assert sha(raw)==h;(d/f).write_bytes(raw)
 code='import "Fmp4Init.wang" as Init;\nimport "Fmp4SampleDemux.wang" as Demux;\n'
 code+='''
fn Show(tag:string,b:bytes){
 const t=Init.ParseFmp4Init(b,4096);if(!t.Ok){Panic(t.Error);}
 Io.Println(tag+","+ToString(t.TrackId)+","+ToString(t.Timescale)+","+t.HandlerHex+","+t.SampleEntryHex+","+ToString(t.SampleEntryOffset)+","+ToString(t.SampleEntryBytes)+","+t.MajorBrandHex+","+ToString(t.DeclaredWidth)+","+ToString(t.DeclaredHeight)+","+ToString(t.DeclaredChannels)+","+ToString(t.DeclaredSampleRate));
}
fn main(){
'''
 code+='const vi=Crypto.HexDecodeBytes("'+vi.hex()+'");\nconst ai=Crypto.HexDecodeBytes("'+ai.hex()+'");\nconst fragment=Crypto.HexDecodeBytes("'+fragment.hex()+'");\n'
 code+='''
 Show("video",vi);Show("audio",ai);
 const t=Init.ParseFmp4Init(vi,4096);const d=Demux.CreateFmp4SampleDemux(658,512,4,512,7);var pos=0;var ticks:int64=0;var count=0;
 while(pos<fragment.Len()){
  var end=pos+7;if(end>fragment.Len()){end=fragment.Len();}const chunk=fragment.Slice(pos,end);var at=0;
  while(at<chunk.Len()){
   const ev=d.Push(chunk,at);Assert(ev.Ok&&ev.Consumed>0);at+=ev.Consumed;
   if(d.PendingSample()){
    const p=d.Take();Assert(p.Ok&&p.TrackId==t.TrackId&&p.Index==count&&p.Dts==ticks&&p.Duration<=9223372036854775807-ticks);
    ticks+=p.Duration;count+=1;Io.Println("packet,"+ToString(p.Offset)+","+ToString(p.Pts)+","+ToString(p.Dts)+","+ToString(p.Duration)+","+ToString(p.Data.Len())+","+Crypto.Sha256Hex(Crypto.HexEncode(p.Data)));
   }
  }
  pos=end;
 }
 Assert(d.Finish()&&count==2&&d.Offset()==658&&Init.ExactDurationUs(ticks,t.Timescale)==1000000);
 Io.Println("duration,"+ToString(ticks)+","+ToString(Init.ExactDurationUs(ticks,t.Timescale)));
}
'''
 (d/'Main.wang').write_text(code)
 strict=json.loads(run([wang,'check','Main.wang','--ownership','--json']).stdout);assert strict['ok'] and not strict['diagnostics']
 src=run([wang,'run','Main.wang']);run([wang,'build','Main.wang','--target','macos','-o',d/'built']);native=run([d/'built'/'Main'])
 expected=[line('video',vm),line('audio',am),'packet,120,0,0,8192,321,5622f0bd087d809b3288864384edb1823fd21af751bff7fa754b66bacfa3b927','packet,441,8192,8192,8192,217,cbd25c9470ef08ca87f65bb51619e7edd8b14903498bd613bd889f86af6eab9c','duration,16384,1000000']
 assert src.stdout==native.stdout and not src.stderr and not native.stderr and src.stdout.decode().splitlines()==expected,(src.stdout,native.stdout,expected)
 print(json.dumps({'scope':'developer-only synthetic real video and silent AAC init sample-entry metadata; opaque codec bytes and exact video sample clock, no audio PCM decode/encode or runtime program','strict':strict,'sourceNativeIdentical':True,'video':{'assetSha256':sha(vb),'initSha256':sha(vi),'initBytes':len(vi),**vm},'audio':{'assetSha256':sha(ab),'initSha256':sha(ai),'initBytes':len(ai),**am},'fragmentSha256':sha(fragment),'durationTicks':16384,'durationUs':1000000,'output':expected,'source':pin},sort_keys=True,separators=(',',':')))
