#!/usr/bin/env python3
"""Independent exact finite caller-trim MP4 structural/decode oracle.
Own same-source nonmusical diagnostic only; external decoder developer-only.
"""
from pathlib import Path
import hashlib,json,struct,sys,re,subprocess,signal,os
from fractions import Fraction
if not __debug__:raise SystemExit("assertions required")
root=Path(__file__).resolve().parents[1]
sha=lambda b:hashlib.sha256(b).hexdigest()
F=Path(sys.argv[3]).resolve(strict=True);assert sha(F.read_bytes())==sys.argv[4]
ob=Path(sys.argv[2]);assert sha(ob.read_bytes())=='d09cb0aafb5287c71c141ebb343b91db1ec49ebe41cbbd5f90c7cfc83f23fca8'
observation=json.loads(ob.read_bytes());assert len(observation['fixtures'])==2
emitted=Path(sys.argv[1]);assert emitted.stat().st_size<=20000
lines=emitted.read_text().splitlines();assert len(lines)==2
O=Path(sys.argv[5]).resolve();assert not O.exists();O.mkdir()
steps=[]
def run(name,args):
 if os.getloadavg()[0]>=5:raise SystemExit('load cap')
 p=subprocess.Popen([str(F),'-nostdin','-v','error','-threads','1',*map(str,args)],stdout=subprocess.PIPE,stderr=subprocess.PIPE,start_new_session=True)
 try:o,e=p.communicate(timeout=20);rc=p.returncode
 except subprocess.TimeoutExpired:os.killpg(p.pid,signal.SIGKILL);o,e=p.communicate(timeout=3);rc=124
 assert len(o)<=1048576 and len(e)<=32768
 steps.append(dict(name=name,exit=rc,stdout_sha256=sha(o),stderr_sha256=sha(e),bytes=len(o)))
 if rc or e:(O/(name+'.stderr')).write_bytes(e);raise AssertionError((name,rc,e.decode(errors='replace')))
 return o
def adts_payloads(b):
 rows=[];at=0
 while at<len(b):
  assert len(b)-at>=7;h=b[at:at+7];assert h[:2]==b'\xff\xf1' and h[2]>>6==1 and (h[2]>>2)&15==3 and (((h[2]&1)<<2)|(h[3]>>6))==1 and h[6]&3==0
  n=((h[3]&3)<<11)|(h[4]<<3)|(h[5]>>5);assert 8<=n<=len(b)-at
  rows.append(b[at+7:at+n]);at+=n
 assert at==len(b);return rows
def inspect(raw,fixture,n,tail,expect_len):
 cfg=bytes.fromhex(fixture['avccConfigHex']);video=[bytes.fromhex(x) for x in fixture['videoPacketHex']];audio=adts_payloads(bytes.fromhex(fixture['adtsHex']))
 dur=n*1600;coded=len(audio)*1024;media=coded-tail;assert media-1024==dur and len(raw)==expect_len and len(cfg)==40 and len(video)==n
 assert [sha(x) for x in audio]==[x['payload_sha256'] for x in fixture['adtsRows']]
 def u32(a):return struct.unpack_from('>I',raw,a)[0]
 def u16(a):return struct.unpack_from('>H',raw,a)[0]
 def fields(a,n):return [u32(a+i*4) for i in range(n)]
 def children(a,e,names):
  rows=[]
  while a<e:
   assert 0<=a<=e-8<=len(raw)-8;s=u32(a);assert 8<=s<=e-a
   rows.append((raw[a+4:a+8],a,a+s));a+=s
  assert a==e and [x[0] for x in rows]==names
  return [(a,e) for _,a,e in rows]
 def inner(box,names):return children(box[0]+8,box[1],names)
 ft,moov,mdat=children(0,len(raw),[b'ftyp',b'moov',b'mdat'])
 assert ft==(0,28) and raw[8:28]==b'isom'+struct.pack('>I',512)+b'isomiso2mp41'
 moov_size=1383 if n==30 else 1395;assert moov==(28,28+moov_size) and mdat==(28+moov_size,len(raw))
 mv,vt,at=inner(moov,[b'mvhd',b'trak',b'trak'])
 matrix=[65536,0,0,0,65536,0,0,0,1073741824]
 assert fields(mv[0]+8,6)==[0,0,0,48000,dur,65536] and fields(mv[0]+44,9)==matrix and u16(mv[0]+32)==256 and u32(mv[0]+104)==3
 def track(t,video_mode,packets,offset):
  if video_mode:tk,md=inner(t,[b'tkhd',b'mdia'])
  else:
   tk,ed,md=inner(t,[b'tkhd',b'edts',b'mdia']);el,=inner(ed,[b'elst'])
   assert ed[1]-ed[0]==36 and el[1]-el[0]==28
   assert fields(el[0]+8,3)==[0,1,dur] and struct.unpack_from('>i',raw,el[0]+20)[0]==1024 and u16(el[0]+24)==1 and u16(el[0]+26)==0
  k=tk[0];assert tk[1]-k==92 and fields(k+8,6)==[7,0,0,1 if video_mode else 2,0,dur]
  assert fields(k+48,9)==matrix and u16(k+44)==(0 if video_mode else 256) and fields(k+84,2)==([32*65536,18*65536] if video_mode else [0,0])
  mh,hd,mi=inner(md,[b'mdhd',b'hdlr',b'minf'])
  assert mh[1]-mh[0]==32 and fields(mh[0]+8,5)==[0,0,0,48000,dur if video_mode else media] and u16(mh[0]+28)==0x55c4
  assert hd[1]-hd[0]==33 and raw[hd[0]+16:hd[0]+20]==(b'vide' if video_mode else b'soun')
  vh,di,st=inner(mi,[b'vmhd' if video_mode else b'smhd',b'dinf',b'stbl']);assert u32(vh[0]+8)==(1 if video_mode else 0)
  dr,=inner(di,[b'dref']);url,=children(dr[0]+16,dr[1],[b'url ']);assert fields(dr[0]+8,2)==[0,1] and url[1]-url[0]==12 and u32(url[0]+8)==1
  sd,ts,sc,sz,co=inner(st,[b'stsd',b'stts',b'stsc',b'stsz',b'stco'])
  assert fields(sd[0]+8,2)==[0,1]
  entry,=children(sd[0]+16,sd[1],[b'avc1' if video_mode else b'mp4a']);a=entry[0];assert u16(a+14)==1
  if video_mode:
   assert u16(a+32)==32 and u16(a+34)==18 and u16(a+82)==24
   avcc,=children(a+86,entry[1],[b'avcC']);assert raw[avcc[0]+8:avcc[1]]==cfg
  else:
   assert entry[1]-a==75 and u16(a+24)==1 and u16(a+26)==16 and u32(a+32)==48000*65536
   es,=children(a+36,entry[1],[b'esds']);assert u32(es[0]+8)==0 and raw[es[0]+12:es[1]]==bytes([3,25,0,2,0,4,17,64,21])+bytes(11)+bytes.fromhex('05021188060102')
  delta=1600 if video_mode else 1024
  if not video_mode and tail:
   assert ts[1]-ts[0]==32 and fields(ts[0]+8,6)==[0,2,len(packets)-1,1024,1,1024-tail]
  else:
   assert ts[1]-ts[0]==24 and fields(ts[0]+8,4)==[0,1,len(packets),delta]
  assert fields(sc[0]+8,5)==[0,1,1,len(packets),1] and sc[1]-sc[0]==28
  assert fields(sz[0]+8,3)==[0,0,len(packets)] and fields(sz[0]+20,len(packets))==list(map(len,packets)) and sz[1]-sz[0]==20+4*len(packets)
  assert fields(co[0]+8,3)==[0,1,offset] and co[1]-co[0]==20
  cursor=offset;offsets=[]
  for packet in packets:
   offsets.append(cursor);assert raw[cursor:cursor+len(packet)]==packet;cursor+=len(packet)
  return dict(offsets=offsets,packetSha256=[sha(x) for x in packets],end=cursor)
 v=track(vt,True,video,mdat[0]+8);a=track(at,False,audio,v['end']);assert a['end']==len(raw)
 assert (mdat[0]+8,v['end'])==((1419,2719) if n==30 else (1431,2777))
 return dict(video=v,audio=a,movieTicks=dur,codedAudioTicks=coded,mediaAudioTicks=media,priming=1024,tail=tail)
def metrics(video,pcm,fixture,n):
 frames=len(video)//864;assert len(video)==n*864 and frames==n
 means=[sum(video[i*864:i*864+576])//576 for i in range(n)];flash=means.index(max(means));assert flash==15
 assert sha(video)==fixture['referenceMp4']['video']['sha256']==fixture['rawAvcDecode']['sha256']
 samples=n*1600;assert len(pcm)==samples*2
 values=struct.unpack('<'+'h'*samples,pcm);peak=max(map(abs,values));at=next(i for i,v in enumerate(values) if abs(v)==peak);threshold=(peak+3)//4;onset=next(i for i,v in enumerate(values) if abs(v)>=threshold)
 assert onset==24000 and at==24001 and sha(pcm)==fixture['referenceMp4']['audio']['sha256']
 return dict(videoFrames=frames,videoSha256=sha(video),flashIndex=flash,audioSamples=samples,audioSha256=sha(pcm),onsetAtQuarterPeak=onset,peakIndex=at)
proof=[]
for line,fixture,n,tail,want in zip(lines,observation['fixtures'],[30,32],[128,0],[3281,3351]):
 label,rawhex=line.split('|');assert label==str(n);raw=bytes.fromhex(rawhex);info=inspect(raw,fixture,n,tail,want)
 mp=O/(label+'.mp4');mp.write_bytes(raw)
 v=run(label+'-video',['-i',mp,'-map','0:v:0','-fps_mode','passthrough','-pix_fmt','yuv420p','-f','rawvideo','pipe:1'])
 a=run(label+'-audio',['-i',mp,'-map','0:a:0','-acodec','pcm_s16le','-f','s16le','pipe:1'])
 (O/(label+'.i420')).write_bytes(v);(O/(label+'.pcm')).write_bytes(a)
 m=metrics(v,a,fixture,n)
 crc=run(label+'-framecrc',['-copyts','-i',mp,'-map','0:v:0','-map','0:a:0','-c','copy','-f','framecrc','pipe:1']);(O/(label+'-framecrc.txt')).write_bytes(crc)
 text=crc.decode();tb={int(i):Fraction(x) for i,x in re.findall(r'#tb (\d+): ([0-9/]+)',text)};packets={0:[],1:[]}
 for l in text.splitlines():
  if l.startswith('#') or not l.strip():continue
  i,dts,pts,duration=map(int,l.split(',')[:4]);assert i in tb and dts==pts
  packets[i].append((Fraction(pts)*tb[i]*48000,Fraction(duration)*tb[i]*48000))
 audio_count=len(fixture['adtsRows'])
 assert packets[0]==[(i*1600,1600) for i in range(n)] and packets[1]==[((i-1)*1024,1024-tail if i==audio_count-1 else 1024) for i in range(audio_count)],(text,packets)
 proof.append(dict(frames=n,bytes=len(raw),sha256=sha(raw),structure=info,decoded=m,frameCrc=text))
assert sum(q.stat().st_size for q in O.iterdir())<=1048576
print(json.dumps(dict(scope='own same-source developer-only exact finite edit profile; explicit declared one unit priming and bounded tail; no universal AAC delay/gapless/runtime decoder claim',fixtures=proof,steps=steps,artifacts=[dict(path=q.name,bytes=q.stat().st_size,sha256=sha(q.read_bytes())) for q in sorted(O.iterdir())]),sort_keys=True))
