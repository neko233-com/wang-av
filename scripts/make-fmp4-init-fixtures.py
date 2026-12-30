"""Independent struct-based bounded init metadata fixtures, not encoded codec test data."""
import struct,hashlib,json,sys
from pathlib import Path
outpath=Path(sys.argv[1]);assert not outpath.exists()
u=lambda n:struct.pack('>I',n)
u64=lambda n:struct.pack('>Q',n)
s=lambda n:struct.pack('>H',n)
def box(k,b):return u(8+len(b))+k.encode('ascii')+b
def full(k,v,flags,b):return box(k,bytes([v])+flags.to_bytes(3,'big')+b)
def build(video=True,v=0,track=7,scale=90000,change=''):
 ftyp=box('ftyp',b'iso6'+u(0)+b'iso6mp41')
 mvhd=full('mvhd',v,0,(u(0)+u(0)+u(1000)+u(0) if v==0 else u64(0)+u64(0)+u(1000)+u64(0))+bytes(80))
 tkhd=full('tkhd',v,3,(u(0)+u(0)+u(track)+u(0)+u(int(change=='duration')) if v==0 else u64(0)+u64(0)+u(track)+u(0)+u64(int(change=='duration')))+bytes(60))
 mdhd=full('mdhd',v,0,(u(0)+u(0)+u(0 if change=='scale' else scale)+u(0) if v==0 else u64(0)+u64(0)+u(0 if change=='scale' else scale)+u64(0))+bytes(4))
 hdlr=full('hdlr',0,0,u(0)+(b'vide' if video else b'soun')+bytes(12)+b'Synthetic\0')
 if video:
  media=full('vmhd',0,1,bytes(8));e=box('encv' if change=='encrypted' else 'mp4v',bytes(6)+s(1)+bytes(16)+s(16)+s(18)+bytes(50)+b'opaque')
 else:
  media=full('smhd',0,0,bytes(4));e=box('mp4a',bytes(6)+s(1)+bytes(8)+s(2)+s(16)+bytes(4)+u(48000*65536)+b'opaque')
 link=full('url ',0,0 if change=='external' else 1,b'')
 dinf=box('dinf',full('dref',0,0,u(1)+link))
 stsd=full('stsd',0,0,u(2 if change=='entries' else 1)+e)
 stts=full('stts',0,0,u(int(change=='nonempty')))
 stsc=full('stsc',0,0,u(0));stsz=full('stsz',0,0,u(0)+u(0));stco=full('stco' if video else 'co64',0,0,u(0))
 stbl=box('stbl',stsd+stts+stsc+stsz+stco)
 minf=box('minf',media+dinf+stbl);mdia=box('mdia',mdhd+hdlr+minf);trak=box('trak',tkhd+mdia)
 trex=full('trex',0,0,u(track+int(change=='wrongtrack'))+u(1)+u(0)+u(0)+u(0))
 mvex=box('mvex',trex)
 return ftyp+box('moov',mvhd+trak+(trak if change=='dup' else b'')+mvex)
fixtures={'video':build(),'audio':build(False,1,42,48000)}
for name in ['duration','scale','encrypted','external','entries','nonempty','wrongtrack','dup']:fixtures[name]=build(change=name)
out=['import "../src/Av.wang" as Av;']
for k,b in fixtures.items():
 out.append('fn F'+k.capitalize()+'()->bytes{return Crypto.HexDecodeBytes("'+b.hex()+'");}')
out.append('''
@Test fn ExactSingleTrackMetadataAndOpaqueEntries(){
 const v=Fvideo();const t=Av.ParseFmp4Init(v,v.Len());Assert(t.Ok&&t.TrackId==7&&t.Timescale==90000&&t.HandlerHex=="76696465"&&t.SampleEntryHex=="6d703476"&&t.MajorBrandHex=="69736f36"&&t.DeclaredWidth==16&&t.DeclaredHeight==18&&t.DeclaredChannels==0&&t.DeclaredSampleRate==0);
 AssertEq(Crypto.HexEncode(v.Slice(t.SampleEntryOffset+4,t.SampleEntryOffset+8)),t.SampleEntryHex);Assert(t.SampleEntryBytes==92);
 const a=Faudio();const at=Av.ParseFmp4Init(a,a.Len());Assert(at.Ok&&at.TrackId==42&&at.Timescale==48000&&at.HandlerHex=="736f756e"&&at.SampleEntryHex=="6d703461"&&at.DeclaredWidth==0&&at.DeclaredHeight==0&&at.DeclaredChannels==2&&at.DeclaredSampleRate==48000);
 Assert(at.SampleEntryBytes==42);AssertEq(Crypto.HexEncode(a.Slice(at.SampleEntryOffset+4,at.SampleEntryOffset+8)),at.SampleEntryHex);
}
@Test fn ExactInvalidMetadataRefused(){
 const v=Fvideo();Assert(!Av.ParseFmp4Init(v,v.Len()-1).Ok);Assert(!Av.ParseFmp4Init(v.Slice(0,v.Len()-1),1024).Ok);Assert(!Av.ParseFmp4Init(v,1048577).Ok);
 const appended=Crypto.HexDecodeBytes(Crypto.HexEncode(v)+"0000000866726565");AssertEq(Av.ParseFmp4Init(appended,1024).Error,"FiniteMoov");
 AssertEq(Av.ParseFmp4Init(Fduration(),1024).Error,"TrackId");AssertEq(Av.ParseFmp4Init(Fscale(),1024).Error,"MediaHeader");
 AssertEq(Av.ParseFmp4Init(Fencrypted(),1024).Error,"VideoSampleEntry");AssertEq(Av.ParseFmp4Init(Fexternal(),1024).Error,"SelfContainedOnly");
 AssertEq(Av.ParseFmp4Init(Fentries(),1024).Error,"EmptySampleTables");AssertEq(Av.ParseFmp4Init(Fnonempty(),1024).Error,"EmptySampleTables");
 AssertEq(Av.ParseFmp4Init(Fwrongtrack(),1024).Error,"TrexTrack");AssertEq(Av.ParseFmp4Init(Fdup(),4096).Error,"MoovChildren");
}
@Test fn ExactSampleClockNoRounding(){
 AssertEq(Av.ExactFmp4DurationUs(16384,16384),1000000);AssertEq(Av.ExactFmp4DurationUs(8192,16384),500000);
 AssertEq(Av.ExactFmp4DurationUs(960,48000),20000);AssertEq(Av.ExactFmp4DurationUs(1,3),-1);
 AssertEq(Av.ExactFmp4DurationUs(9223372036854775807,1000000),9223372036854775807);
 AssertEq(Av.ExactFmp4DurationUs(9223372036854775807,1),-1);AssertEq(Av.ExactFmp4DurationUs(-1,1),-1);
 AssertEq(Av.ExactFmp4DurationUs(1,0),-1);AssertEq(Av.ExactFmp4DurationUs(1,4294967296),-1);
}
'''.replace('Fvideo','FVideo').replace('Faudio','FAudio').replace('Fduration','FDuration').replace('Fscale','FScale').replace('Fencrypted','FEncrypted').replace('Fexternal','FExternal').replace('Fentries','FEntries').replace('Fnonempty','FNonempty').replace('Fwrongtrack','FWrongtrack').replace('Fdup','FDup'))
outpath.write_text('\n'.join(out))
print(json.dumps({k:{'len':len(b),'sha256':hashlib.sha256(b).hexdigest()} for k,b in fixtures.items()},sort_keys=True))
