"""Independent synthetic finite fragments and exact existing init fixture custody."""
from pathlib import Path
import hashlib,struct,re,json,sys
init_path=Path(sys.argv[1]);out_path=Path(sys.argv[2]);assert not out_path.exists()
source=init_path.read_bytes()
assert hashlib.sha256(source).hexdigest()=='cb1304fc61909c43d528b3bffb1d9c14c2d1d526de3d2a57e297a099640fb7d5'
init=bytes.fromhex(re.search(rb'fn FVideo\(\)->bytes\{return Crypto.HexDecodeBytes\("([0-9a-f]+)"\);\}',source)[1].decode())
assert len(init)==610 and hashlib.sha256(init).hexdigest()=='169a13ecc115e8e819fa07de496c624fce869b218704d89b2711cd56c2d75f70'
u=lambda n:struct.pack('>I',n)
def box(t,b):return u(8+len(b))+t.encode()+b
def full(t,v,flags,b):return box(t,bytes([v])+flags.to_bytes(3,'big')+b)
def fragment(mfhd,track,base,payloads,cts=0):
 def moof(offset):
  trun=full('trun',1,0xf01,u(2)+struct.pack('>i',offset)+b''.join(u(45000)+u(len(p))+u(0x02000000)+struct.pack('>i',cts) for p in payloads))
  return box('moof',full('mfhd',0,0,u(mfhd))+box('traf',full('tfhd',0,0x020000,u(track))+full('tfdt',1,0,struct.pack('>Q',base))+trun))
 m=moof(0);m=moof(len(m)+8);return m+box('mdat',b''.join(payloads))
fixtures={'InitRaw':init,'First':fragment(10,7,180000,[b'AB',b'CDE']),'Second':fragment(11,7,270000,[b'FGH',b'IJ']),'WrongMfhd':fragment(12,7,270000,[b'FGH',b'IJ']),'WrongTrack':fragment(10,8,180000,[b'AB',b'CDE']),'WrongPts':fragment(10,7,180000,[b'AB',b'CDE'],-2),'ResetFragment':fragment(100,7,0,[b'AB',b'CDE'])}
assert all(len(v)==133 for k,v in fixtures.items() if k!='InitRaw')
out=['import "../src/Av.wang" as Av;\nimport "../src/Fmp4TrackTimeline.wang" as Timeline;','import "../src/HlsCursor.wang" as Hls;']
for k,v in fixtures.items():out.append('fn '+k+'()->bytes{return Crypto.HexDecodeBytes("'+v.hex()+'");}')
out.append('''
fn Playlist()->string{return "#EXTM3U\\n#EXT-X-VERSION:6\\n#EXT-X-TARGETDURATION:1\\n#EXT-X-MEDIA-SEQUENCE:42\\n#EXT-X-DISCONTINUITY-SEQUENCE:3\\n#EXT-X-MAP:URI=\\"asset.mp4\\",BYTERANGE=\\"610@0\\"\\n#EXTINF:1,\\n#EXT-X-BYTERANGE:133@610\\nasset.mp4\\n#EXTINF:1,\\n#EXT-X-BYTERANGE:133\\nasset.mp4\\n#EXT-X-ENDLIST\\n";}
fn Conf()->Timeline.TimelineConfig{return Av.CreateFmp4TrackTimelineConfig(1024,1024,512,4,16,7);}
fn Cursor(epoch:int64,next:int64,start:int64,timeout:int64)->Hls.Cursor{return Av.CreateHlsCursor("selected",epoch,next,start,0,Av.CreateHlsCursorConfig(1024,4,2,timeout));}
fn Feed(t:Timeline.TrackTimeline,c:Hls.Cursor,raw:bytes)->string{
 var pos=0;var result="";
 while(pos<raw.Len()){
  var end=pos+7;if(end>raw.Len()){end=raw.Len();}const chunk=raw.Slice(pos,end);var at=0;
  while(at<chunk.Len()){
   const ev=t.Push(c,chunk,at);if(!ev.Ok){return result;}Assert(ev.Consumed>0);at+=ev.Consumed;
   if(t.PendingSample()){
    const paused=t.Push(c,chunk,at);Assert(paused.Ok&&paused.Kind==1&&paused.Consumed==0);
    const p=t.Take(c);if(!p.Ok){return result;}
    Assert(p.TrackId==7&&p.Timescale==90000&&p.Pts==p.Dts&&p.Duration==45000);
    result+=ToString(p.Sequence)+","+ToString(p.Attempt)+","+ToString(p.MfhdSequence)+","+ToString(p.Dts)+","+Crypto.HexEncode(p.Data)+";";
   }
  }
  pos=end;
 }
 return result;
}
@Test fn ExactTwoSegmentsAndVerifiedCursorAck(){
 var c=Cursor(9,42,100,1000);AssertEq(c.SelectedIdentity(),"selected");
 var t=Av.CreateFmp4TrackTimeline(InitRaw(),c,Conf());AssertEq(t.Status(),1);AssertEq(c.Offer("selected",Playlist().AsBytes(),1),2);
 Assert(c.MatchesLease(9,42,1)&&!c.MatchesLease(9,42,2));Assert(t.Begin(c));AssertEq(Feed(t,c,First()),"42,1,10,180000,4142;42,1,10,225000,434445;");
 AssertEq(c.NextSequence(),42);AssertEq(t.PositionUs(),100);Assert(t.PrepareFinish(c)&&!t.CommitPrepared(c));Assert(c.Ack(9,42,1,2));const receipt=c.LastAck();Assert(receipt.Ok&&receipt.Epoch==9&&receipt.Sequence==42&&receipt.Attempt==1&&receipt.NextSequence==43&&receipt.PositionUs==1000100);Assert(t.CommitPrepared(c)&&!t.CommitPrepared(c));AssertEq(c.NextSequence(),43);AssertEq(c.PositionUs(),1000100);AssertEq(t.PositionUs(),1000100);AssertEq(t.CommittedDtsEnd(),270000);AssertEq(t.CommittedMfhdSequence(),10);
 AssertEq(c.Offer("selected",Playlist().AsBytes(),3),2);Assert(t.Begin(c));AssertEq(Feed(t,c,Second()),"43,1,11,270000,464748;43,1,11,315000,494a;");
 Assert(t.PrepareFinish(c)&&!t.CommitPrepared(c));Assert(!c.Ack(9,43,2,4));Assert(c.Ack(9,43,1,4));Assert(t.CommitPrepared(c)&&!t.CommitPrepared(c));AssertEq(c.Status(),3);AssertEq(c.NextSequence(),44);AssertEq(t.NextSequence(),44);AssertEq(t.PositionUs(),2000100);AssertEq(t.CommittedDtsEnd(),360000);AssertEq(t.CommittedMfhdSequence(),11);
}
@Test fn FailedPrefixRetryAndMfhdContinuity(){
 var c=Cursor(9,42,0,1000);var t=Av.CreateFmp4TrackTimeline(InitRaw(),c,Conf());AssertEq(c.Offer("selected",Playlist().AsBytes(),1),2);Assert(t.Begin(c));
 const f=First();AssertEq(Feed(t,c,f.Slice(0,f.Len()-1)),"42,1,10,180000,4142;");Assert(!t.PrepareFinish(c));AssertEq(t.Status(),3);AssertEq(t.ProvisionalSamples(),1);AssertEq(c.NextSequence(),42);AssertEq(t.PositionUs(),0);AssertEq(t.CommittedMfhdSequence(),-1);
 Assert(!t.Begin(c));Assert(c.Retry(9,42,1,3));Assert(c.MatchesLease(9,42,2)&&!c.MatchesLease(9,42,1));Assert(t.Begin(c));Assert(!t.Abort(9,42,1));AssertEq(Feed(t,c,First()),"42,2,10,180000,4142;42,2,10,225000,434445;");Assert(t.PrepareFinish(c));Assert(c.Ack(9,42,2,4));Assert(t.CommitPrepared(c));
 AssertEq(c.Offer("selected",Playlist().AsBytes(),5),2);Assert(t.Begin(c));AssertEq(Feed(t,c,WrongMfhd()),"");AssertEq(t.Error(),"FragmentContinuity");AssertEq(c.NextSequence(),43);AssertEq(t.CommittedMfhdSequence(),10);Assert(c.Retry(9,43,1,6));Assert(t.Begin(c));AssertEq(Feed(t,c,Second()),"43,2,11,270000,464748;43,2,11,315000,494a;");Assert(t.PrepareFinish(c)&&!t.CommitPrepared(c));Assert(c.Ack(9,43,2,7));Assert(t.CommitPrepared(c));AssertEq(c.Status(),3);
}
@Test fn WrongTrackPtsDurationAndDeadlineFailClosed(){
 var a=Cursor(1,42,0,1000);var ta=Av.CreateFmp4TrackTimeline(InitRaw(),a,Conf());AssertEq(a.Offer("selected",Playlist().AsBytes(),1),2);Assert(ta.Begin(a));AssertEq(Feed(ta,a,WrongTrack()),"");AssertEq(ta.Error(),"SampleClockOrExtent");AssertEq(a.NextSequence(),42);Assert(a.Retry(1,42,1,2));Assert(ta.Begin(a));AssertEq(Feed(ta,a,WrongPts()),"");AssertEq(ta.Error(),"SampleClockOrExtent");
 var b=Cursor(2,42,0,1000);var tb=Av.CreateFmp4TrackTimeline(InitRaw(),b,Conf());AssertEq(b.Offer("selected",Playlist().Replace("#EXTINF:1,","#EXTINF:0.5,").AsBytes(),1),2);Assert(tb.Begin(b));Assert(Feed(tb,b,First())!="");Assert(!tb.PrepareFinish(b));AssertEq(tb.Error(),"DeclaredDuration");AssertEq(b.NextSequence(),42);
 var c=Cursor(3,42,0,10);var tc=Av.CreateFmp4TrackTimeline(InitRaw(),c,Conf());AssertEq(c.Offer("selected",Playlist().AsBytes(),1),2);Assert(tc.Begin(c));Assert(Feed(tc,c,First())!="");Assert(tc.PrepareFinish(c)&&!tc.CommitPrepared(c));Assert(!c.Ack(3,42,1,11));Assert(!tc.CommitPrepared(c)&&tc.Abort(3,42,1));AssertEq(tc.Error(),"Aborted");AssertEq(c.Status(),6);AssertEq(tc.NextSequence(),42);AssertEq(tc.CommittedDtsEnd(),-1);
}
@Test fn ExplicitNewInitEpochForDiscontinuity(){
 var c=Cursor(4,42,0,1000);var t=Av.CreateFmp4TrackTimeline(InitRaw(),c,Conf());AssertEq(c.Offer("selected",Playlist().AsBytes(),1),2);Assert(t.Begin(c));Assert(Feed(t,c,First())!="");Assert(t.PrepareFinish(c));Assert(c.Ack(4,42,1,2));Assert(t.CommitPrepared(c));
 const changed=Playlist().Replace("#EXTINF:1,\\n#EXT-X-BYTERANGE:133\\n","#EXT-X-DISCONTINUITY\\n#EXTINF:1,\\n#EXT-X-BYTERANGE:133\\n");
 AssertEq(c.Offer("selected",changed.AsBytes(),3),2);Assert(!t.Begin(c));AssertEq(t.PositionUs(),1000000);t.Close();AssertEq(t.Status(),4);
 var fresh=Cursor(5,43,1000000,1000);AssertEq(fresh.Offer("selected",changed.AsBytes(),3),2);var n=Av.CreateFmp4TrackTimeline(InitRaw(),fresh,Conf());Assert(n.Begin(fresh));AssertEq(Feed(n,fresh,ResetFragment()),"43,1,100,0,4142;43,1,100,45000,434445;");Assert(n.PrepareFinish(fresh));Assert(!n.CommitPrepared(c));Assert(fresh.Ack(5,43,1,4));Assert(n.CommitPrepared(fresh));AssertEq(fresh.Status(),3);AssertEq(n.CommittedDtsEnd(),90000);AssertEq(n.PositionUs(),2000000);
}
''')
out_path.write_text('\n'.join(out))
print(json.dumps({k:{'len':len(v),'sha256':hashlib.sha256(v).hexdigest()} for k,v in fixtures.items()},sort_keys=True))
