# Independent developer-only decoder oracle. No runtime dependency.
from pathlib import Path
import hashlib, json, os, re, struct, subprocess, sys
import tempfile
if len(sys.argv)!=5:
    raise SystemExit("usage: verify-vp8-dc.py ENCODED_HEX MUX_HEX FFMPEG FFMPEG_SHA256")
root=Path(__file__).resolve().parent.parent
ff=Path(sys.argv[3]).resolve(strict=True)
assert hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[4] and re.fullmatch(r'[0-9a-f]{64}',sys.argv[4])
def sha(b):return hashlib.sha256(b).hexdigest()
cases=json.loads((root/'tests/resources/Vp8DcReferenceCases.json').read_text())
out=Path(sys.argv[1]);mux=Path(sys.argv[2]);assert out.stat().st_size<16384 and mux.stat().st_size<8192
lines=out.read_text().splitlines();assert len(lines)==4
packets=[];recon=[]
for i,case in enumerate(cases):
    packet=bytes.fromhex(lines[2*i]);expected=bytes.fromhex(lines[2*i+1])
    assert len(packet)==case['packetBytes'] and sha(packet)==case['packetSha256']
    assert len(expected)==1536 and sha(expected)==case['reconSha256']
    assert packet==bytes.fromhex(case['packet']) and expected==bytes.fromhex(case['recon'])
    packets.append(packet);recon.append(expected)
ivf=struct.pack('<4sHH4sHHIIII',b'DKIF',0,32,b'VP80',32,32,30000,1001,len(packets),0)
ivf+=b''.join(struct.pack('<IQ',len(p),i)+p for i,p in enumerate(packets))
scratch_owner=tempfile.TemporaryDirectory(prefix='wang-vp8-dc-oracle-')
scratch=Path(scratch_owner.name)
(scratch/'actual-vp8.ivf').write_bytes(ivf)
webm=bytes.fromhex(mux.read_text().strip());assert 0<len(webm)<4096
(scratch/'actual-vp8.webm').write_bytes(webm)
expected=b''.join(recon)
decodes=[]
for fmt,file in [('ivf',scratch/'actual-vp8.ivf'),('matroska',scratch/'actual-vp8.webm')]:
    result=subprocess.run([str(ff),'-v','info','-nostdin','-f',fmt,'-i',str(file),'-map','0:v:0','-vf','showinfo','-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo','-'],capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':str(scratch)})
    assert result.returncode==0,result.stderr.decode(errors='replace')[-1200:]
    assert result.stdout==expected,(fmt,len(result.stdout),sha(result.stdout),sha(expected))
    log=result.stderr.decode(errors='replace')
    frames=re.findall(r'n:\s*(\d+)\s+pts:\s*(-?\d+).*?iskey:\s*(\d+)\s+',log)
    assert len(frames)==2 and [int(n) for n,_,_ in frames]==[0,1] and all(k=='1' for _,_,k in frames),frames
    pts=[int(v) for _,v,_ in frames]
    if fmt=='ivf':assert pts==[0,1],pts
    else: assert pts==[0,33],pts
    decodes.append({'format':fmt,'frames':2,'pts':pts,'decodedSha256':sha(result.stdout),'encodedSha256':sha(file.read_bytes())})
print(json.dumps({'profile':'VP8 visible intra keyframes DC-only I420','dimensions':[32,32],'q':[0,17],'packetBytes':[len(p) for p in packets],'packetSha256':[sha(p) for p in packets],'decodedBytes':len(expected),'decodes':decodes,'externalRuntime':False},separators=(',',':')))

scratch_owner.cleanup()
