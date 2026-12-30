# Independent tiny decoder oracle; existing actual synthetic source packets only.
from pathlib import Path
import hashlib,json,struct,subprocess,sys,tempfile
p=Path(__file__).resolve().parent;ff=Path(sys.argv[1]).resolve(strict=True);assert hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[2]
sha=lambda b:hashlib.sha256(b).hexdigest();cases=json.loads((p.parent/'tests/resources/Vp8DecodeCases.json').read_bytes());assert len(cases)==5
packets=[bytes.fromhex(r['packet']) for r in cases];assert all(len(b)==r['packetBytes'] and sha(b)==r['packetSha256'] for r,b in zip(cases,packets))
a=Path(sys.argv[3]);assert 0<a.stat().st_size<=16000;lines=a.read_text().splitlines();actual=[bytes.fromhex(x) for x in lines];assert len(actual)==5 and all(len(x)==1536 for x in actual)
assert [sha(x) for x in actual]==[r['reconSha256'] for r in cases]
ivf=struct.pack('<4sHH4sHHIIII',b'DKIF',0,32,b'VP80',32,32,30000,1001,5,0)+b''.join(struct.pack('<IQ',len(b),i)+b for i,b in enumerate(packets))
with tempfile.TemporaryDirectory(prefix='wang-vp8-decode-oracle-') as td:
 f=Path(td)/'packets.ivf';f.write_bytes(ivf);r=subprocess.run([str(ff),'-v','error','-nostdin','-f','ivf','-i',str(f),'-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo','-'],cwd=td,capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':td});assert r.returncode==0 and not r.stderr and r.stdout==b''.join(actual),(r.returncode,len(r.stdout),sha(r.stdout))
 print(json.dumps({'profile':'restricted visible VP8 independent B_DC/UV_DC keyframe DC+AC decode','frames':5,'packetSha256':[sha(b) for b in packets],'perFrameSha256':[sha(x) for x in actual],'decodedBytes':len(r.stdout),'decodedSha256':sha(r.stdout),'externalRuntime':False},separators=(',',':')))
