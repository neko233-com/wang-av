"""Independent maintainer-only RIFF, PCM24 payload and optional actual decoder oracle."""
from pathlib import Path
import hashlib,json,struct,subprocess,sys
D=Path(__file__).resolve().parent.parent
sha=lambda b:hashlib.sha256(b).hexdigest()
cases=json.loads((D/'tests/resources/MjpegJpegCases.json').read_text())
jpeg=[bytes.fromhex(x['hex']) for x in cases]
assert [sha(x) for x in jpeg]==[x['sha256'] for x in cases] and [len(x) for x in jpeg]==[950,785,625]
def chunk(tag,payload):
    assert len(tag)==4 and len(payload)<2**32
    return tag+struct.pack('<I',len(payload))+payload+b'\0'*(len(payload)%2)
def list_chunk(kind,*parts):return chunk(b'LIST',kind+b''.join(parts))
def pcm24(n):
    values=[-8388608,8388607,-1,1,0x010203,0xfedcba-0x1000000]
    return b''.join((values[i] if i<len(values) else -8388607 if i==n-1 else 0).to_bytes(3,'little',signed=True) for i in range(n))
def build(frames,rate,scale,sample_rate,ch,bits,pcm):
    width=height=9; count=len(frames);block=ch*(bits//8);avg=block*sample_rate
    samples=count*sample_rate*scale//rate;assert len(pcm)==samples*block
    ends=[i*sample_rate*scale//rate for i in range(count+1)]
    aud=[pcm[a*block:b*block] for a,b in zip(ends,ends[1:])]
    maxv=max(map(len,frames));maxa=max(map(len,aud));suggested=max(maxv,maxa)
    payload=b'movi';index=[];per=[]
    for v,a in zip(frames,aud):
        before=len(payload)
        for kind,flags,data in [(b'00dc',16,v),(b'01wb',0,a)]:
            index.append((kind,flags,len(payload),len(data)))
            payload+=chunk(kind,data)
        per.append(len(payload)-before+32)
    maxrate=(max(per)*rate+scale-1)//scale;micros=(1000000*scale+rate//2)//rate
    avih=chunk(b'avih',struct.pack('<14I',micros,maxrate,0,272,count,0,2,suggested,width,height,0,0,0,0))
    def strh(kind,handler,scale,rate,length,buf,sz,rect):
        b=struct.pack('<4s4sIHH8I4h',kind,handler,0,0,0,0,scale,rate,0,length,buf,0xffffffff,sz,*rect);assert len(b)==56
        return chunk(b'strh',b)
    vfmt=struct.pack('<IiiHH4sIiiII',40,width,height,1,24,b'MJPG',maxv,0,0,0,0)
    vlist=list_chunk(b'strl',strh(b'vids',b'MJPG',scale,rate,count,maxv,0,(0,0,width,height)),chunk(b'strf',vfmt))
    if bits==16:
        afmt=struct.pack('<HHIIHH',1,ch,sample_rate,avg,block,bits)
    else:
        assert bits==24
        afmt=struct.pack('<HHIIHHHHI',0xfffe,ch,sample_rate,avg,block,24,22,24,4 if ch==1 else 3)+bytes.fromhex('0100000000001000800000aa00389b71')
        assert len(afmt)==40
    alist=list_chunk(b'strl',strh(b'auds',b'\0'*4,block,avg,samples,maxa,block,(0,0,0,0)),chunk(b'strf',afmt))
    hdr=list_chunk(b'hdrl',avih,vlist,alist);movi=chunk(b'LIST',payload);idx=chunk(b'idx1',b''.join(struct.pack('<4sIII',*r) for r in index))
    result=chunk(b'RIFF',b'AVI '+hdr+movi+idx)
    return result,dict(size=len(result),sha256=sha(result),pcm_sha256=sha(pcm),pcm_bytes=len(pcm),sample_rate=sample_rate,channels=ch,bits=bits,frames=samples,video_fps=[rate,scale],audio_chunks=list(map(len,aud)),idx_offsets=[r[2] for r in index],video_packets=[sha(p) for p in frames])
def expected():
    legacy=b''.join(struct.pack('<H',(i*37+49536)%65536) for i in range(800))
    vectors={'legacy16':(jpeg,30000,1001,8000,1,16,legacy),'mono96':(jpeg[:2],239,1,96000,1,24,pcm24(803)),'stereo192':(jpeg[:2],240,1,192000,2,24,pcm24(3200))}
    outputs={n:build(*args) for n,args in vectors.items()}
    prior=json.loads((D/'docs/MjpegPcmAviInteropReceipt.json').read_text())
    assert outputs['legacy16'][1]['sha256']==prior['sha256']=='a97a7711ae5037efeb95a02ec6b31648e8ab539f9088c55a7d1e52ca98c10de8'
    return vectors,outputs
vectors,outputs=expected();summary={n:v[1] for n,v in outputs.items()}
if len(sys.argv)==2 and sys.argv[1]=='--reference':print(json.dumps(summary,indent=2,sort_keys=True));raise SystemExit(0)
assert len(sys.argv)==5,'usage: verify-mjpeg-pcm24-avi.py <actual emitter stdout> <owned new output dir> <ffmpeg executable> <expected SHA256>'
actual=Path(sys.argv[1]);out=Path(sys.argv[2]);ff=Path(sys.argv[3]).resolve(strict=True);assert hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[4]
assert actual.is_file() and actual.stat().st_size<131072;rows={}
for line in actual.read_text().splitlines():
    name,hexdata=line.split('|');assert name in outputs and name not in rows;rows[name]=bytes.fromhex(hexdata)
assert set(rows)==set(outputs)
out.mkdir(exist_ok=False)
def run(label,args):
    q=subprocess.run([str(ff),'-hide_banner','-nostdin','-v','error','-protocol_whitelist','file,pipe',*map(str,args)],cwd=out,capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':str(out)})
    assert len(q.stdout)<=131072 and len(q.stderr)<=131072
    (out/(label+'.out')).write_bytes(q.stdout);(out/(label+'.err')).write_bytes(q.stderr);(out/(label+'.exit')).write_text(str(q.returncode)+'\n')
    assert q.returncode==0,(label,q.stderr.decode(errors='replace')[-2000:]);return q.stdout
for n,data in rows.items():
    assert data==outputs[n][0],(n,sha(data),outputs[n][1]['sha256'])
    p=out/(n+'.avi');p.write_bytes(data)
    if n!='legacy16':
        audio=run(n+'-pcm',['-f','avi','-i',p,'-map','0:a:0','-c:a','pcm_s24le','-f','s24le','-'])
        assert audio==vectors[n][-1];summary[n]['decoded_audio_sha256']=sha(audio)
        video=run(n+'-video',['-f','avi','-i',p,'-map','0:v:0','-pix_fmt','rgb24','-fps_mode','passthrough','-f','rawvideo','-'])
        expected_video=[]
        for i,j in enumerate(vectors[n][0]):
            f=out/(n+f'-{i}.jpg');f.write_bytes(j)
            rgb=run(n+f'-jpeg-{i}',['-f','image2','-i',f,'-frames:v','1','-pix_fmt','rgb24','-f','rawvideo','-'])
            assert len(rgb)==243;expected_video.append(rgb)
        assert video==b''.join(expected_video);summary[n]['decoded_rgb_sha256']=sha(video)
print(json.dumps(summary,sort_keys=True))
