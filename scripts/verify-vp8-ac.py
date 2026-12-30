# Maintainer-only actual decoder oracle; never a product runtime dependency.
import hashlib, json, re, struct, subprocess, sys, tempfile
from pathlib import Path
root=Path(__file__).resolve().parent
ff=Path(sys.argv[1]).resolve(strict=True)
assert ff.is_file() and hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def bounded(path,cap):
    assert path.is_file() and 0<path.stat().st_size<=cap
    return path.read_bytes()
cases=json.loads(bounded(root.parent/'tests'/'resources'/'Vp8AcReferenceCases.json',65536))['cases']
assert [c['q'] for c in cases]==[0,17,37]
lines=bounded(Path(sys.argv[3]),32768).decode('ascii').splitlines();assert len(lines)==6
packets=[];recon=[]
for i,c in enumerate(cases):
    packet=bytes.fromhex(lines[2*i]);expected=bytes.fromhex(lines[2*i+1])
    assert len(packet)==c['packetBytes'] and sha(packet)==c['packetSha256'] and packet==bytes.fromhex(c['packet'])
    assert len(expected)==1536 and sha(expected)==c['reconSha256'] and expected==bytes.fromhex(c['recon'])
    packets.append(packet);recon.append(expected)
ivf=struct.pack('<4sHH4sHHIIII',b'DKIF',0,32,b'VP80',32,32,30000,1001,len(packets),0)+b''.join(struct.pack('<IQ',len(p),i)+p for i,p in enumerate(packets))
webm=bytes.fromhex(bounded(Path(sys.argv[4]),16384).decode('ascii').strip());assert 0<len(webm)<8192
expected=b''.join(recon);decodes=[]
with tempfile.TemporaryDirectory(prefix='wang-vp8-ac-decode-') as d:
    work=Path(d)
    for fmt,suffix,data,pts in [('ivf','ivf',ivf,[0,1,2]),('matroska','webm',webm,[0,33,67])]:
        file=work/('actual.'+suffix);file.write_bytes(data)
        result=subprocess.run([str(ff),'-v','info','-nostdin','-f',fmt,'-i',str(file),'-map','0:v:0','-vf','showinfo','-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo','-'],capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':d})
        assert result.returncode==0,result.stderr.decode(errors='replace')[-1200:]
        assert result.stdout==expected,(fmt,len(result.stdout),sha(result.stdout),sha(expected))
        log=result.stderr.decode(errors='replace')
        frames=re.findall(r'n:\s*(\d+)\s+pts:\s*(-?\d+)-?\s+.*?iskey:\s*(\d+)\s+',log)
        assert len(frames)==3 and [int(n) for n,_,_ in frames]==[0,1,2] and [int(v) for _,v,_ in frames]==pts and all(k=='1' for _,_,k in frames),frames
        decodes.append({'format':fmt,'frames':3,'pts':pts,'decodedSha256':sha(result.stdout),'encodedSha256':sha(data)})
print(json.dumps({'profile':'VP8 visible DC+AC intra keyframes I420','dimensions':[32,32],'q':[0,17,37],'packetBytes':[len(p) for p in packets],'packetSha256':[sha(p) for p in packets],'decodedBytes':len(expected),'mse':[c['mse'] for c in cases],'decodes':decodes,'externalRuntime':False},separators=(',',':')))
