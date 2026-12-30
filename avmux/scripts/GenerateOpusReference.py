"""Developer-only synthetic noise/impulse Opus corpus (not music or user audio).
The caller packets are genuine independently encoded material and later compared
by independent decode against Ogg; no product encoder or process dependency.
"""
import hashlib,json,pathlib,struct,subprocess,sys,tempfile
sha=lambda b:hashlib.sha256(b).hexdigest();ff=pathlib.Path(sys.argv[1]).resolve(strict=True)
assert sha(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
# Nonmusical bounded pseudorandom waveform with impulses, 40ms mono48k.
state=7;values=[]
for i in range(1920):
    state=(state*1664525+1013904223)&0xffffffff
    values.append(((state>>20)&2047)-1024+(8000 if i in (0,401,1103,1801) else 0))
pcm=struct.pack('<1920h',*values)
with tempfile.TemporaryDirectory(prefix='wang-avmux-opus-reference.') as d:
    t=pathlib.Path(d);src=t/'synthetic.pcm';ogg=t/'reference.ogg';src.write_bytes(pcm);env={'PATH':'/usr/bin:/bin','HOME':d}
    r=subprocess.run([str(ff),'-v','error','-nostdin','-f','s16le','-ar','48000','-ac','1','-i',str(src),'-c:a','libopus','-application','audio','-frame_duration','20','-b:a','32k','-f','ogg',str(ogg)],capture_output=True,timeout=8,env=env);assert r.returncode==0 and not r.stderr
    raw=ogg.read_bytes();assert len(raw)<65536
    r=subprocess.run([str(ff),'-v','error','-nostdin','-i',str(ogg),'-f','s16le','-acodec','pcm_s16le','-'],capture_output=True,timeout=8,env=env);assert r.returncode==0 and not r.stderr and len(r.stdout)==3840
    decoded=r.stdout
packets=[];pending=bytearray();at=0;seq=0;serial=None;final=-1
while at<len(raw):
    assert len(raw)-at>=27 and raw[at:at+4]==b'OggS' and raw[at+4]==0
    flags=raw[at+5];granule,identity,counter=struct.unpack_from('<QII',raw,at+6);assert counter==seq;seq+=1
    if serial is None:serial=identity
    assert serial==identity and bool(flags&1)==bool(pending)
    n=raw[at+26];assert at+27+n<=len(raw);lace=raw[at+27:at+27+n];pos=at+27+n
    for k in lace:
        assert pos+k<=len(raw);pending+=raw[pos:pos+k];pos+=k
        if k<255:packets.append(bytes(pending));pending.clear()
    if flags&4:assert pos==len(raw);final=granule
    at=pos
assert at==len(raw) and not pending and len(packets)==5 and packets[0][:8]==b'OpusHead' and packets[1][:8]==b'OpusTags'
head=packets[0];audio=packets[2:];pre=int.from_bytes(head[10:12],'little');assert len(head)==19 and head[8]==1 and head[9]==1 and head[12:]==b'\x80\xbb\0\0\0\0\0' and pre==312 and final-pre==1920
# The explicit 20ms developer encoder generated exactly three 960-frame packets.
assert len(audio)==3 and all(len(b)>1 for b in audio);discard=3*960-final;assert discard==648
print(json.dumps(dict(scope='developer-only independent synthetic nonmusical Opus source and exact Ogg decode',head=head.hex(),packets=[b.hex() for b in audio],packetSha256=[sha(b) for b in audio],preSkip=pre,discardPaddingFrames=discard,playableFrames=1920,oggHex=raw.hex(),oggSha256=sha(raw),decodedPcmSha256=sha(decoded),sourcePcmSha256=sha(pcm)),separators=(',',':')))
