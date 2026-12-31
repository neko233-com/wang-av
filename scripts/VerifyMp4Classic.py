#!/usr/bin/env python3
"""Independent finite tiny AVC/AAC MP4 structure, payload and decode oracle.
Own synthetic supplied diagnostic bytes; FFmpeg developer-only, no runtime.
"""
import hashlib,json,struct,re,sys,tempfile,subprocess
from pathlib import Path
from fractions import Fraction
if not __debug__:raise SystemExit("assertions required")
root=Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
ff=Path(sys.argv[2]).resolve(strict=True);assert sha(ff.read_bytes())==sys.argv[3]
hexfile=Path(sys.argv[1]);assert hexfile.stat().st_size<=8192;raw=bytes.fromhex(hexfile.read_text());assert len(raw)==2414
fixture=(root/'tests/AvcFramingFixture.wang').read_text()
def named(name):
 return bytes.fromhex(re.search(r'fn '+name+r'\(\)->bytes\{return Crypto.HexDecodeBytes\("([0-9a-f]+)"\);\}',fixture).group(1))
cfg=named('Config');video=[named('Frame0'),named('Frame2')];assert len(cfg)==44 and list(map(len,video))==[967,317]
assert cfg[:6]==bytes.fromhex('01640029ffe1')
aac=bytes.fromhex(re.search(r'Crypto.HexDecodeBytes\("([0-9a-f]+)"\)',(root/'tests/Mp4ClassicFixture.wang').read_text()).group(1))
assert len(aac)==70 and sha(aac)=='53dc8bf4cf6122a3686c28a8a9f9135e783fcec8efd25d8b3663ccc400d40961'
au=[];cursor=0
while cursor<len(aac):
 b=aac[cursor:cursor+7];assert len(b)==7 and b[:2]==bytes.fromhex('fff1')
 assert b[2]>>6==1 and (b[2]>>2)&15==3 and (((b[2]&1)<<2)|(b[3]>>6))==1 and b[6]&3==0
 n=((b[3]&3)<<11)|(b[4]<<3)|(b[5]>>5);assert 7<n<=len(aac)-cursor;au.append(aac[cursor+7:cursor+n]);cursor+=n
assert list(map(len,au))==[19,4,4,4,4] and cursor==70
def u32(at):return struct.unpack_from('>I',raw,at)[0]
def u16(at):return struct.unpack_from('>H',raw,at)[0]
def children(start,end,names):
 rows=[];at=start
 while at<end:
  assert 0<=at<=end-8<=len(raw)-8;n=u32(at);assert 8<=n<=end-at
  rows.append((raw[at+4:at+8],at,at+n));at+=n
 assert at==end and [x[0] for x in rows]==names
 return [(a,e) for _,a,e in rows]
def inner(box,names):return children(box[0]+8,box[1],names)
def fields(a,n):return [u32(a+i*4) for i in range(n)]
ft,moov,mdat=children(0,len(raw),[b'ftyp',b'moov',b'mdat'])
assert ft==(0,28) and raw[8:16]==b'isom'+struct.pack('>I',512) and raw[16:28]==b'isomiso2mp41'
assert mdat==(1087,2414)
mv,vt,auTrack=inner(moov,[b'mvhd',b'trak',b'trak'])
assert mv[1]-mv[0]==108 and fields(mv[0]+8,6)==[0,0,0,48000,5120,65536] and u16(mv[0]+32)==256 and u32(mv[0]+104)==3
matrix=[65536,0,0,0,65536,0,0,0,1073741824];assert fields(mv[0]+44,9)==matrix
def track(t,kind,packets,delta,offset):
 videoMode=kind==b'vide';id=1 if videoMode else 2
 tk,md=inner(t,[b'tkhd',b'mdia']);a=tk[0]
 assert tk[1]-a==92 and fields(a+8,6)==[7,0,0,id,0,5120] and fields(a+48,9)==matrix
 assert u16(a+44)==(0 if videoMode else 256) and fields(a+84,2)==([32*65536,18*65536] if videoMode else [0,0])
 mh,hd,mi=inner(md,[b'mdhd',b'hdlr',b'minf'])
 assert mh[1]-mh[0]==32 and fields(mh[0]+8,5)==[0,0,0,48000,5120] and u16(mh[0]+28)==0x55c4
 assert hd[1]-hd[0]==33 and raw[hd[0]+16:hd[0]+20]==kind and raw[hd[0]+8:hd[0]+16]==bytes(8)
 vh,di,st=inner(mi,[b'vmhd' if videoMode else b'smhd',b'dinf',b'stbl'])
 assert u32(vh[0]+8)==(1 if videoMode else 0)
 dr,=inner(di,[b'dref']);assert fields(dr[0]+8,2)==[0,1];url,=children(dr[0]+16,dr[1],[b'url ']);assert url[1]-url[0]==12 and u32(url[0]+8)==1
 sd,ts,sc,sz,co=inner(st,[b'stsd',b'stts',b'stsc',b'stsz',b'stco'])
 assert fields(sd[0]+8,2)==[0,1]
 entry,=children(sd[0]+16,sd[1],[b'avc1' if videoMode else b'mp4a']);a=entry[0];assert u16(a+14)==1
 if videoMode:
  assert u16(a+32)==32 and u16(a+34)==18 and u16(a+48)==1 and u16(a+82)==24
  avcc,=children(a+86,entry[1],[b'avcC']);assert raw[avcc[0]+8:avcc[1]]==cfg
 else:
  assert entry[1]-a==75 and u16(a+24)==1 and u16(a+26)==16 and u32(a+32)==48000*65536
  es,=children(a+36,entry[1],[b'esds']);assert u32(es[0]+8)==0
  d=raw[es[0]+12:es[1]];assert d==bytes([3,25,0,2,0,4,17,64,21])+bytes(11)+bytes.fromhex('05021188060102')
 assert fields(ts[0]+8,4)==[0,1,len(packets),delta] and ts[1]-ts[0]==24
 assert fields(sc[0]+8,5)==[0,1,1,len(packets),1] and sc[1]-sc[0]==28
 assert fields(sz[0]+8,3)==[0,0,len(packets)] and fields(sz[0]+20,len(packets))==list(map(len,packets)) and sz[1]-sz[0]==20+4*len(packets)
 assert fields(co[0]+8,3)==[0,1,offset] and co[1]-co[0]==20
 at=offset;positions=[]
 for packet in packets:
  positions.append(at);assert raw[at:at+len(packet)]==packet;at+=len(packet)
 return dict(offsets=positions,bytes=list(map(len,packets)),sha256=[sha(x) for x in packets],pts=[i*delta for i in range(len(packets))],duration=delta,end=at)
v=track(vt,b'vide',video,2560,mdat[0]+8);a=track(auTrack,b'soun',au,1024,v['end']);assert a['end']==len(raw)
# Build exact independent AnnexB from the admitted source record and NAL extents.
at=6;sn=int.from_bytes(cfg[at:at+2],'big');at+=2;sps=cfg[at:at+sn];at+=sn
assert cfg[at]==1;at+=1;pn=int.from_bytes(cfg[at:at+2],'big');at+=2;pps=cfg[at:at+pn]
prefix=bytes.fromhex('00000001');annex=prefix+sps+prefix+pps
for frame in video:
 at=0
 while at<len(frame):
  n=int.from_bytes(frame[at:at+4],'big');at+=4;assert 0<n<=len(frame)-at;annex+=prefix+frame[at:at+n];at+=n
def ff_run(args):
 p=subprocess.run([str(ff),'-nostdin','-v','error',*map(str,args)],capture_output=True,timeout=20)
 assert p.returncode==0 and not p.stderr,(p.returncode,p.stderr.decode(errors='replace'));return p.stdout
with tempfile.TemporaryDirectory(prefix='mp4-classic-oracle-') as td:
 d=Path(td);mp=d/'fixture.mp4';h264=d/'source.h264';adts=d/'source.aac';mp.write_bytes(raw);h264.write_bytes(annex);adts.write_bytes(aac)
 rvideo=ff_run(['-f','h264','-i',h264,'-map','0:v:0','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'])
 mvideo=ff_run(['-i',mp,'-map','0:v:0','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'])
 raudio=ff_run(['-f','aac','-i',adts,'-map','0:a:0','-f','s16le','-acodec','pcm_s16le','pipe:1'])
 maudio=ff_run(['-i',mp,'-map','0:a:0','-f','s16le','-acodec','pcm_s16le','pipe:1'])
 assert len(rvideo)==1728 and mvideo==rvideo and len(raudio)==10240 and maudio==raudio
 crc=ff_run(['-copyts','-i',mp,'-map','0:v:0','-map','0:a:0','-c','copy','-f','framecrc','pipe:1']).decode()
 tb={int(i):Fraction(x) for i,x in re.findall(r'#tb (\d+): ([0-9/]+)',crc)}
 actual={0:[],1:[]}
 for line in crc.splitlines():
  if line.startswith('#') or not line.strip():continue
  fields_=line.split(',');i,dts,pts,dur=map(int,fields_[:4]);assert i in tb and dts==pts
  actual[i].append((Fraction(pts)*tb[i]*48000,Fraction(dur)*tb[i]*48000))
 assert actual=={0:[(0,2560),(2560,2560)],1:[(i*1024,1024) for i in range(5)]},(crc,actual)
print(json.dumps(dict(bytes=len(raw),sha256=sha(raw),video=v,audio=a,videoDecodedBytes=len(mvideo),videoDecodedSha256=sha(mvideo),audioDecodedBytes=len(maudio),audioDecodedSha256=sha(maudio),audioSamples=5120,frameCrc=crc,scope='tiny own supplied AVC/AAC MP4 decode parity developer oracle only; no runtime codec or source content correspondence'),sort_keys=True))
