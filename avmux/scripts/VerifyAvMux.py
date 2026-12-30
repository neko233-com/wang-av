"""Independent exact container/timing/audio-video decode oracle, developer only."""
import hashlib,json,pathlib,re,struct,subprocess,sys,tempfile
root=pathlib.Path(__file__).resolve().parent.parent;ff=pathlib.Path(sys.argv[1]).resolve(strict=True);emitted=pathlib.Path(sys.argv[2]).resolve(strict=True)
sha=lambda b:hashlib.sha256(b).hexdigest();assert sha(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
assert emitted.stat().st_size<32768
raw,v0,i0,v1,i1=map(bytes.fromhex,emitted.read_text().splitlines());assert len(raw)<8192 and len(i0)==len(i1)==384
fixture=(root/'tests/AvMuxFixture.wang').read_text();ogg=bytes.fromhex(re.search(r'fn ReferenceOgg\(\)->bytes\{return Crypto.HexDecodeBytes\("([a-f0-9]+)"',fixture).group(1));assert sha(ogg)=='e01eda9f9be96bf7fa82040356cd8de9bcb2e7675dfa0bb49b80816830c1e49e'
head=bytes.fromhex('4f707573486561640101380180bb0000000000');op=[bytes.fromhex(s) for s in re.findall(r'Crypto.HexDecodeBytes\("([0-9a-f]+)"\)',fixture.split('pub fn RealPackets')[1])];assert len(op)==3 and [len(p) for p in op]==[74,74,60]
# Independent finite EBML tree, verify exact element and block extents.
def vint(at,end,is_id):
    assert at<end and raw[at]>0;mask=128;n=1
    while not raw[at]&mask:mask>>=1;n+=1
    assert n<=(4 if is_id else 8) and at+n<=end
    v=int.from_bytes(raw[at:at+n],'big')
    if not is_id:
        v^=1<<(7*n);assert v!=(1<<(7*n))-1 and (n==1 or v>=(1<<(7*(n-1)))-1)
    return v,at+n

def children(start,end):
    at=start;r=[]
    while at<end:
        k,p=vint(at,end,True);size,p=vint(p,end,False);stop=p+size;assert stop<=end and stop>at;r.append((k,p,stop));at=stop
    assert at==end;return r

def fields(el):
    return children(el[1],el[2])
def payload(el):return raw[el[1]:el[2]]
def uint(el):return int.from_bytes(payload(el),'big')
def one(rows,key):
    r=[x for x in rows if x[0]==key];assert len(r)==1;return r[0]
outer=children(0,len(raw));assert [x[0] for x in outer]==[0x1a45dfa3,0x18538067];seg=fields(outer[1]);assert [r[0] for r in seg]==[0x1549a966,0x1654ae6b,0x1f43b675,0x1f43b675,0x1f43b675]
info=fields(seg[0]);assert uint(one(info,0x2ad7b1))==1000 and struct.unpack('>d',payload(one(info,0x4489)))==(40000.0,)
tracks=fields(seg[1]);assert len(tracks)==2;v,a=map(fields,tracks)
assert uint(one(v,0xd7))==1 and uint(one(v,0x83))==1 and uint(one(v,0x9c))==0 and payload(one(v,0x86))==b'V_VP8';video=fields(one(v,0xe0));assert uint(one(video,0xb0))==16 and uint(one(video,0xba))==16
assert uint(one(a,0xd7))==2 and uint(one(a,0x83))==2 and uint(one(a,0x9c))==0 and payload(one(a,0x86))==b'A_OPUS' and payload(one(a,0x63a2))==head
assert uint(one(a,0x56aa))==6500000 and uint(one(a,0x56bb))==80000000;audio=fields(one(a,0xe1));assert uint(one(audio,0x9f))==1 and struct.unpack('>d',payload(one(audio,0xb5)))==(48000.0,)
seen=[]
for cluster,pts,kinds in zip(seg[2:],[0,20000,40000],[[1,2],[1,2],[2]]):
    rows=fields(cluster);assert rows[0][0]==0xe7 and uint(rows[0])==pts and len(rows)==len(kinds)+1
    for j,track in enumerate(kinds):
        group=rows[j+1];assert group[0]==0xa0;items=fields(group);ids=[x[0] for x in items];assert ids==([0xa1,0x9b,0x75a2] if pts==40000 else [0xa1,0x9b]);b=payload(items[0]);assert b[:4]==bytes([128+track,0,0,0]) and uint(items[1])==20000
        if pts==40000:assert int.from_bytes(payload(items[2]),'big',signed=True)==13500000
        seen.append(dict(track=track,ptsUs=pts,packetSha256=sha(b[4:])))
assert [s['packetSha256'] for s in seen if s['track']==1]==[sha(v0),sha(v1)] and [s['packetSha256'] for s in seen if s['track']==2]==[sha(p) for p in op]
with tempfile.TemporaryDirectory(prefix='wang-avmux-oracle.') as d:
    p=pathlib.Path(d);w=p/'result.webm';o=p/'source.ogg';w.write_bytes(raw);o.write_bytes(ogg);env={'PATH':'/usr/bin:/bin','HOME':d}
    def decode(src,args):
        r=subprocess.run([str(ff),'-v','error','-nostdin','-i',str(src),*args,'-'],capture_output=True,timeout=8,env=env);assert r.returncode==0 and not r.stderr;return r.stdout
    yuv=decode(w,['-map','0:v:0','-pix_fmt','yuv420p','-fps_mode','passthrough','-f','rawvideo']);assert yuv==i0+i1
    pcm=decode(w,['-map','0:a:0','-acodec','pcm_s16le','-f','s16le']);reference=decode(o,['-map','0:a:0','-acodec','pcm_s16le','-f','s16le']);assert len(pcm)==3840 and pcm==reference and sha(pcm)=='d1db8b820bd7b08d63dff206754bc8d3a5f0a9d52bf16847207b3fd8ae180ecd'
    def observe(args):
        r=subprocess.run([str(ff),'-v','info','-nostdin','-copyts','-i',str(w),*args,'-f','null','-'],capture_output=True,timeout=8,env=env);assert r.returncode==0 and not r.stdout
        return r.stderr.decode()
    vlog=observe(['-map','0:v:0','-vf','showinfo','-fps_mode','passthrough']);assert 'time_base: 1/1000000' in vlog
    vp=[int(x) for x in re.findall(r'\bn:\s*\d+\s+pts:\s*(-?\d+)\s+pts_time:',vlog)];assert vp==[0,20000],vp
    alog=observe(['-map','0:a:0','-af','ashowinfo']);ac=[(int(x),int(y)) for x,y in re.findall(r'\bn:\s*\d+\s+pts:\s*(-?\d+)\s+pts_time:.*?rate:48000\s+nb_samples:(\d+)',alog)];assert ac==[(0,648),(648,960),(1608,312)],ac
print(json.dumps(dict(scope='independent finite EBML and real FFmpeg developer decode; no runtime codec or external service',bytes=len(raw),sha256=sha(raw),timestampScaleNs=1000,durationUs=40000,codecDelayNs=6500000,seekPreRollNs=80000000,discardPaddingNs=13500000,videoI420Bytes=len(yuv),videoI420Sha256=sha(yuv),audioPcmBytes=len(pcm),audioFrames=1920,audioPcmSha256=sha(pcm),decoderVideoPtsUs=vp,decoderAudioPtsAndFrames=ac,packets=seen),separators=(',',':')))
