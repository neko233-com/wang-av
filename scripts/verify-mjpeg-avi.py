# Maintainer-only independent packet/layout/pixel oracle. No runtime dependency.
from pathlib import Path
import hashlib,json,re,struct,subprocess,sys,tempfile
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True)
assert hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[2]
def sha(b):return hashlib.sha256(b).hexdigest()
case=json.loads((root.parent/'tests/resources/MjpegJpegCases.json').read_text());packets=[bytes.fromhex(x['hex']) for x in case]
assert [sha(b) for b in packets]==[x['sha256'] for x in case]
path=Path(sys.argv[3]);assert 0<path.stat().st_size<=8192
avi=bytes.fromhex(path.read_text().strip());assert len(avi)==2666
u=lambda i:struct.unpack_from('<I',avi,i)[0]
assert avi[:4]==b'RIFF' and u(4)==len(avi)-8 and avi[8:12]==b'AVI '
assert avi[108:116]==b'vidsMJPG' and avi[188:192]==b'MJPG' and (u(128),u(132))==(1001,30000)
assert avi[212:216]==b'LIST' and avi[220:224]==b'movi'
pos=224;rows=[]
for packet in packets:
 n=len(packet);assert avi[pos:pos+4]==b'00dc' and u(pos+4)==n and avi[pos+8:pos+8+n]==packet
 if n%2:assert avi[pos+8+n]==0
 rows.append((pos-220,n));pos+=8+n+n%2
assert pos==220+u(216) and avi[pos:pos+4]==b'idx1' and u(pos+4)==3*16
for i,(offset,n) in enumerate(rows):
 at=pos+8+i*16;assert avi[at:at+4]==b'00dc' and u(at+4)==16 and u(at+8)==offset and u(at+12)==n
assert pos+8+48==len(avi)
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
 print(json.dumps({'profile':'classic AVI one MJPG video stream','size':len(avi),'sha256':sha(avi),'packetBytes':[len(x) for x in packets],'packetSha256':[sha(x) for x in packets],'idxOffsets':[x[0] for x in rows],'dimensions':[9,9],'fps':[30000,1001],'pts':[0,1,2],'decodedBytes':len(r.stdout),'decodedSha256':sha(r.stdout),'perFrameSha256':[sha(x) for x in expected],'externalRuntime':False},separators=(',',':')))
