# Maintainer-only independent packet/layout/pixel oracle. No runtime dependency.
from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,tempfile
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True)
assert hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[2]
def sha(b):return hashlib.sha256(b).hexdigest()
case=json.loads((root.parent/'tests/resources/MjpegJpegCases.json').read_text());packets=[bytes.fromhex(x['hex']) for x in case]
assert [sha(b) for b in packets]==[x['sha256'] for x in case]
path=Path(sys.argv[3]);assert 0<path.stat().st_size<=16384
avi=bytes.fromhex(path.read_text().strip());assert len(avi)==4438
u=lambda i:struct.unpack_from('<I',avi,i)[0]
assert avi[:4]==b'RIFF' and u(4)==len(avi)-8 and avi[8:12]==b'AVI '
assert avi[108:116]==b'vidsMJPG' and avi[188:192]==b'MJPG' and (u(128),u(132))==(1001,30000)
assert u(56)==2 and avi[232:236]==b'auds' and (u(252),u(256),u(264),u(276))==(2,16000,800,2)
assert struct.unpack_from('<HHIIHH',avi,296)==(1,1,8000,16000,2,16)
assert avi[312:316]==b'LIST' and avi[320:324]==b'movi'
pcm=b''.join(struct.pack('<H',(i*37+49536)%65536) for i in range(800))
pos=324;rows=[];previous=0
for i,packet in enumerate(packets):
 n=len(packet);assert avi[pos:pos+4]==b'00dc' and u(pos+4)==n and avi[pos+8:pos+8+n]==packet
 if n%2:assert avi[pos+8+n]==0
 rows.append((b'00dc',16,pos-320,n));pos+=8+n+n%2
 end=(i+1)*8000*1001//30000;expected=pcm[previous*2:end*2];an=len(expected)
 assert avi[pos:pos+4]==b'01wb' and u(pos+4)==an and avi[pos+8:pos+8+an]==expected
 rows.append((b'01wb',0,pos-320,an));pos+=8+an;previous=end
assert previous==800 and pos==320+u(316) and avi[pos:pos+4]==b'idx1' and u(pos+4)==6*16
for i,(kind,flags,offset,n) in enumerate(rows):
 at=pos+8+i*16;assert avi[at:at+4]==kind and (u(at+4),u(at+8),u(at+12))==(flags,offset,n)
assert pos+8+96==len(avi)
def run(args,work):
 r=subprocess.run([str(ff),'-v','info','-nostdin',*map(str,args)],cwd=work,capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':str(work)})
 assert r.returncode==0,r.stderr.decode(errors='replace')[-2000:];return r
with tempfile.TemporaryDirectory(prefix='wang-mjpeg-avi-decode-') as d:
 w=Path(d);expected=[]
 for i,packet in enumerate(packets):
  f=w/f'{i}.jpg';f.write_bytes(packet);r=run(['-f','image2','-i',f,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'],w);assert len(r.stdout)==9*9*3;expected.append(r.stdout)
 f=w/'actual.avi';f.write_bytes(avi);r=run(['-f','avi','-i',f,'-map','0:v:0','-vf','showinfo','-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-'],w)
 assert r.stdout==b''.join(expected),(len(r.stdout),sha(r.stdout),sha(b''.join(expected)))
 log=r.stderr.decode(errors='replace');pts=re.findall(r'n:\s*(\d+)\s+pts:\s*(-?\d+).*?iskey:\s*(\d+)\s+',log)
 assert [(int(i),int(t),k) for i,t,k in pts]==[(0,0,'1'),(1,1,'1'),(2,2,'1')],pts
 assert '1001/30000' in log,log[-2000:]
 a=run(['-f','avi','-i',f,'-map','0:a:0','-c:a','pcm_s16le','-f','s16le','-'],w);assert a.stdout==pcm
 print(json.dumps({'profile':'classic AVI MJPG video and PCM16LE mono','audioBytes':len(a.stdout),'audioSha256':sha(a.stdout),'audioFrames':800,'sampleRate':8000,'audioChunkBytes':[x[3] for x in rows if x[0]==b'01wb'],'size':len(avi),'sha256':sha(avi),'packetBytes':[len(x) for x in packets],'packetSha256':[sha(x) for x in packets],'idxOffsets':[x[2] for x in rows],'dimensions':[9,9],'fps':[30000,1001],'pts':[0,1,2],'decodedBytes':len(r.stdout),'decodedSha256':sha(r.stdout),'perFrameSha256':[sha(x) for x in expected],'externalRuntime':False},separators=(',',':')))
