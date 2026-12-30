"""Developer-only finite container oracle from freshly admitted Wang VP8.
FFmpeg independently copies synthetic IVF packets into finite WebM and decodes.
No FFmpeg or Python product dependency."""
import hashlib,json,re,struct,subprocess,sys,tempfile
from pathlib import Path
sha=lambda b:hashlib.sha256(b).hexdigest()
ff=Path(sys.argv[1]).resolve(strict=True); packet_source=Path(sys.argv[2]).resolve(strict=True)
assert sha(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
assert packet_source.stat().st_size <= 25000
packets=[bytes.fromhex(x) for x in packet_source.read_text().splitlines()];assert len(packets)==3 and all(14<=len(b)<=4096 for b in packets)
ivf=struct.pack('<4sHH4sHHIIII',b'DKIF',0,32,b'VP80',16,16,30000,1001,3,0)+b''.join(struct.pack('<IQ',len(p),i)+p for i,p in enumerate(packets))
with tempfile.TemporaryDirectory(prefix='wang-admitted-webm.') as d:
    folder=Path(d);s=folder/'source.ivf';w=folder/'ref.webm';s.write_bytes(ivf)
    env={'PATH':'/usr/bin:/bin','HOME':d}
    r=subprocess.run([str(ff),'-v','error','-nostdin','-i',str(s),'-map','0:v:0','-c','copy','-f','webm',str(w)],capture_output=True,timeout=5,env=env);assert r.returncode==0 and not r.stderr
    raw=w.read_bytes();assert 0<len(raw)<=65536
    r=subprocess.run([str(ff),'-v','error','-nostdin','-i',str(w),'-pix_fmt','yuv420p','-f','rawvideo','-'],capture_output=True,timeout=5,env=env);assert r.returncode==0 and not r.stderr and len(r.stdout)==1152
# Independent finite EBML extent traversal; use known track fields and exact
# payload equality. No Wang reader or assumptions about container offsets.
def vint(at,end,is_id):
    assert at<end and raw[at]>0
    mask=128;n=1
    while not raw[at]&mask:mask>>=1;n+=1
    assert n<=(4 if is_id else 8) and at+n<=end
    v=int.from_bytes(raw[at:at+n],'big');return (v if is_id else v^(1<<(7*n))),at+n
masters={0x1a45dfa3,0x18538067,0x1549a966,0x1654ae6b,0xae,0xe0,0x1f43b675}
state={'scale':None,'duration':None,'cluster':None,'firstClusterByte':None,'samples':[]}
def walk(start,end,parent=0,depth=0):
    assert depth<=6;at=start
    while at<end:
        kind,p=vint(at,end,True);size,p=vint(p,end,False);stop=p+size;assert stop<=end and stop>at
        if kind in masters:
            if kind==0x1f43b675:state['cluster']=None
            walk(p,stop,kind,depth+1)
        elif parent==0x1549a966 and kind==0x2ad7b1:
            assert state['scale'] is None;state['scale']=int.from_bytes(raw[p:stop],'big')
        elif parent==0xae and kind==0x23e383:
            assert state['duration'] is None;state['duration']=int.from_bytes(raw[p:stop],'big')
        elif parent==0x1f43b675 and kind==0xe7:
            assert state['cluster'] is None;state['cluster']=int.from_bytes(raw[p:stop],'big')
            if state['firstClusterByte'] is None:assert size==1 and raw[p]==0;state['firstClusterByte']=p
        elif parent==0x1f43b675 and kind==0xa3:
            assert raw[p]==0x81 and raw[p+3]==0x80 and state['cluster'] is not None
            idx=len(state['samples']);assert idx<3 and raw[p+4:stop]==packets[idx]
            pts=state['cluster']+int.from_bytes(raw[p+1:p+3],'big',signed=True)
            state['samples'].append(dict(offset=p+4,bytes=stop-p-4,pts=pts))
        at=stop
    assert at==end
walk(0,len(raw));assert state['scale']==1000000 and state['duration']==33366666 and [a['pts'] for a in state['samples']]==[0,33,67]
for i,sample in enumerate(state['samples']):
    frame=r.stdout[i*384:(i+1)*384];out=bytearray()
    for y in range(16):
        for x in range(16):
            chroma=(y//2)*8+x//2;c=frame[y*16+x]-16;d=frame[256+chroma]-128;e=frame[320+chroma]-128
            out.extend([max(0,min(255,n//256)) for n in (298*c+409*e+128,298*c-100*d-208*e+128,298*c+516*d+128)]+[255])
    sample.update(packetSha256=sha(packets[i]),i420Sha256=sha(frame),rgbaSha256=sha(out))
state.update(scope='fresh Wang restricted VP8, developer external finite WebM mux and independent decode + Python fixed matrix only',ivfSha256=sha(ivf),webmSha256=sha(raw),webmBytes=len(raw),webmHex=raw.hex())
print(json.dumps(state,separators=(',',':')))
