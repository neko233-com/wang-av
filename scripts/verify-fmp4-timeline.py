#!/usr/bin/env python3
"""Developer-only independent synthetic two-fragment sample clock/commit oracle."""
from pathlib import Path
import hashlib,struct,json,re,sys,subprocess,tempfile
if not __debug__:raise SystemExit("assertions required")
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True);wang=Path(sys.argv[2]).resolve(strict=True);src=Path(sys.argv[3]).resolve(strict=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
assert sha(wang.read_bytes())=='da1e03b7ec26f5a51114ba8cb23aaad987791f16a361fcdc2c4cd2a0422f9f9b'
pin={'Fmp4TrackTimeline.wang':'5f044dfb7851bac625d365902279f19b3c8540764c1ce75ccb893aa2680b021c','HlsCursor.wang':'4cf66dfb6d95a698999a4cef1a8f803623d7726164d82891e1ad0f882962f7fd','Hls.wang':'e03ea950545646ccd104fece6cf8824b3cbcff228fb48a302056a58eed666a4a','Fmp4Init.wang':'fbf32c7ebf9f9b9bc7d9d51e20cc2fd980377d0a87741ab745beebcba5922dc4','Fmp4SampleDemux.wang':'482ee4d37df1c8d07303743267d903428db9bbe71f743c0db8723393b8ebf635','Fmp4Fragment.wang':'66dc00e613b7f0eaa1d03986b3d12aaa205ead2d5a92d35ccd905369591b38a3','IsoBmffStream.wang':'bafc93a50a54b453b8b9f5c3bdf3e90f47a5fffdd8f063e42799444270deacc8'}
def boxes(b,start,end):
 at=start;rows=[]
 while at<end:
  assert end-at>=8;n,k=struct.unpack_from('>I4s',b,at);assert 8<=n<=end-at;rows.append((k,at,n));at+=n
 assert at==end;return rows
def child(b,r,k):
 rows=[v for v in boxes(b,r[1]+8,r[1]+r[2]) if v[0]==k];assert len(rows)==1;return rows[0]
with tempfile.TemporaryDirectory(prefix='fmp4-timeline-independent-') as td:
 d=Path(td);f=d/'media.mp4';elementary=d/'opaque.bin'
 def run(args,timeout=15):
  r=subprocess.run([str(x) for x in args],cwd=d,env={'PATH':'/usr/bin:/bin','HOME':td,'CWANG':'0','GIT_ALLOW_PROTOCOL':'none'},capture_output=True,timeout=timeout);assert r.returncode==0,(args[0],r.stdout[-3000:],r.stderr[-3000:]);return r
 run([ff,'-v','error','-nostdin','-f','lavfi','-i','testsrc2=size=16x16:rate=2','-frames:v','4','-c:v','mpeg4','-bf','0','-g','2','-movflags','empty_moov+default_base_moof+frag_keyframe','-f','mp4',f])
 raw=f.read_bytes();assert len(raw)<=8192;outer=boxes(raw,0,len(raw));assert [x[0] for x in outer]==[b'ftyp',b'moov',b'moof',b'mdat',b'moof',b'mdat',b'mfra']
 init=raw[:outer[2][1]]
 trak=child(raw,outer[1],b'trak');tk=child(raw,trak,b'tkhd');md=child(raw,child(raw,trak,b'mdia'),b'mdhd')
 track=struct.unpack_from('>I',raw,tk[1]+(20 if raw[tk[1]+8]==0 else 28))[0];scale=struct.unpack_from('>I',raw,md[1]+(20 if raw[md[1]+8]==0 else 28))[0];assert track==1 and scale==16384
 run([ff,'-v','error','-nostdin','-i',f,'-map','0:v:0','-c:v','copy','-f','data',elementary])
 log=run([ff,'-v','info','-nostdin','-debug_ts','-dump','-i',f,'-map','0:v:0','-c:v','copy','-f','null','-']).stderr.decode()
 sizes=list(map(int,re.findall(r'^\s+size=(\d+)\s*$',log,re.M)));ticks=[tuple(map(int,x)) for x in re.findall(r'demuxer -> .*?pkt_pts:(\d+) .*?pkt_dts:(\d+) .*?duration:(\d+)',log)]
 assert len(sizes)==4 and all(0<x<=512 for x in sizes) and ticks==[(0,0,8192),(8192,8192,8192),(16384,16384,8192),(24576,24576,8192)]
 allsamples=elementary.read_bytes();segments=[];expected=[];at=0
 for index in range(2):
  moof=outer[2+index*2];mdat=outer[3+index*2];assert mdat[1]==moof[1]+moof[2]
  mfhd=child(raw,moof,b'mfhd');seq=struct.unpack_from('>I',raw,mfhd[1]+12)[0];assert seq==index+1
  fragment=raw[moof[1]:mdat[1]+mdat[2]];offset=moof[2]+8;rows=[]
  for k in range(2):
   i=index*2+k;n=sizes[i];p=fragment[offset:offset+n];assert p==allsamples[at:at+n];_,dts,duration=ticks[i]
   row=f'{42+index},{1+index},{seq},{k},{offset},{dts},{duration},{n},{sha(p)};';rows.append(row);offset+=n;at+=n
  assert offset==len(fragment);segments.append({'offset':moof[1],'bytes':len(fragment),'sha256':sha(fragment),'mfhd':seq,'packetRows':rows,'data':fragment})
  expected.append(''.join(rows))
 assert at==len(allsamples)
 playlist=f'#EXTM3U\n#EXT-X-VERSION:6\n#EXT-X-TARGETDURATION:1\n#EXT-X-MEDIA-SEQUENCE:42\n#EXT-X-MAP:URI="asset.mp4",BYTERANGE="{len(init)}@0"\n'
 for x in segments:playlist+=f'#EXTINF:1,\n#EXT-X-BYTERANGE:{x["bytes"]}@{x["offset"]}\nasset.mp4\n'
 playlist+='#EXT-X-ENDLIST\n'
 for name,h in pin.items():
  b=(src/name).read_bytes();assert sha(b)==h;(d/name).write_bytes(b)
 code='import "Fmp4TrackTimeline.wang" as T;\nimport "HlsCursor.wang" as H;\n'
 code+='''
fn Feed(t:T.TrackTimeline,c:H.Cursor,raw:bytes)->string{
 var pos=0;var rows="";
 while(pos<raw.Len()){
  var end=pos+7;if(end>raw.Len()){end=raw.Len();}const chunk=raw.Slice(pos,end);var at=0;
  while(at<chunk.Len()){
   const e=t.Push(c,chunk,at);Assert(e.Ok&&e.Consumed>0);at+=e.Consumed;
   if(t.PendingSample()){
    const p=t.Take(c);Assert(p.Ok);rows+=ToString(p.Sequence)+","+ToString(p.Attempt)+","+ToString(p.MfhdSequence)+","+ToString(p.Index)+","+ToString(p.Offset)+","+ToString(p.Dts)+","+ToString(p.Duration)+","+ToString(p.Data.Len())+","+Crypto.Sha256Hex(Crypto.HexEncode(p.Data))+";";
   }
  }
  pos=end;
 }
 return rows;
}
fn main(){
'''
 code+='const init=Crypto.HexDecodeBytes("'+init.hex()+'");\nconst first=Crypto.HexDecodeBytes("'+segments[0]['data'].hex()+'");\nconst second=Crypto.HexDecodeBytes("'+segments[1]['data'].hex()+'");\nconst playlist=Crypto.HexDecodeBytes("'+playlist.encode().hex()+'");\n'
 code+='''
 var c=H.CreateCursor("real-synthetic",8,42,0,0,H.CreateConfig(1024,4,2,1000));
 var t=T.CreateTimeline(init,c,new T.TimelineConfig{MaxInitBytes:1024,MaxRangeBytes:2048,MaxMetadataBytes:512,MaxSamples:4,MaxSampleBytes:512,MaxChunkBytes:7});
 AssertEq(c.Offer("real-synthetic",playlist,1),2);Assert(t.Begin(c));const firstRows=Feed(t,c,first);Assert(t.PrepareFinish(c)&&!t.CommitPrepared(c));Assert(c.Ack(8,42,1,2));Assert(t.CommitPrepared(c));Io.Println(firstRows);
 AssertEq(c.Offer("real-synthetic",playlist,3),2);Assert(t.Begin(c));
 const provisional=Feed(t,c,second.Slice(0,second.Len()-1));Assert(provisional!=""&&!t.PrepareFinish(c));Assert(t.ProvisionalSamples()==1&&c.NextSequence()==43&&t.PositionUs()==1000000);
 Assert(c.Retry(8,43,1,5));Assert(t.Begin(c));const finalRows=Feed(t,c,second);Assert(t.PrepareFinish(c)&&!t.CommitPrepared(c));Assert(c.Ack(8,43,2,6));Assert(t.CommitPrepared(c));Io.Println(finalRows);
 Assert(c.Status()==3&&c.NextSequence()==44&&t.NextSequence()==44&&c.PositionUs()==2000000&&t.PositionUs()==2000000&&t.CommittedDtsEnd()==32768&&t.CommittedMfhdSequence()==2);
 Io.Println("complete,44,2000000,32768,2");
}
'''
 (d/'Main.wang').write_text(code)
 strict=json.loads(run([wang,'check','Main.wang','--ownership','--json']).stdout);assert strict['ok'] and not strict['diagnostics']
 source=run([wang,'run','Main.wang']);run([wang,'build','Main.wang','--target','macos','-o',d/'built']);native=run([d/'built'/'Main'])
 expected+=['complete,44,2000000,32768,2'];assert source.stdout==native.stdout and not source.stderr and not native.stderr and source.stdout.decode().splitlines()==expected,(source.stdout,native.stdout,expected)
 for s in segments:del s['data']
 print(json.dumps({'scope':'developer-only exact synthetic MPEG4 Part2 opaque consecutive fragments, actual track sample clock and sole HLS cursor ack after Finish, provisional second fragment discarded then fresh retry; no codec/reorder/network/device claim','strict':strict,'sourceNativeIdentical':True,'assetSha256':sha(raw),'initSha256':sha(init),'track':track,'timescale':scale,'elementarySha256':sha(allsamples),'segments':segments,'output':expected,'source':pin},sort_keys=True,separators=(',',':')))
