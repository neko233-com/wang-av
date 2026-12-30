#!/usr/bin/env python3
"""Independent tiny QuickTime RGB oracle. FFmpeg is maintainer-only; no shipped codec."""
import argparse,hashlib,json,pathlib,re,shutil,struct,subprocess,tempfile
P=pathlib.Path
MATTE=(32,64,96);RATE=30000;DELTA=1001;W=7;H=5;COUNT=3

def require(c,m):
    if not c:raise ValueError(m)
def source_frames():
    return [bytes(c for y in range(H) for x in range(W) for c in ((17+71*f+29*x+11*y)%256,(39+43*f+7*x+37*y)%256,(101+19*f+13*x+23*y)%256,(0,64,128,255)[(x+y+f)%4])) for f in range(COUNT)]
def expected_rgb(frame):
    return bytes((frame[i+c]*frame[i+3]+MATTE[c]*(255-frame[i+3])+127)//255 for i in range(0,len(frame),4) for c in range(3))
def fields(data,at,*widths):
    out=[]
    for w in widths:
        require(at+w<=len(data),'field bounds');out.append(int.from_bytes(data[at:at+w],'big'));at+=w
    return tuple(out)
def atoms(data,start,end):
    out={}
    while start<end:
        require(start+8<=end,'truncated atom header');size=fields(data,start,4)[0];tag=data[start+4:start+8]
        require(size>=8 and start+size<=end and tag not in out,'atom size/unique name');out[tag]=(start+8,start+size);start+=size
    require(start==end,'atom extent');return out
def children(data,extent,expected):
    result=atoms(data,*extent);require(list(result)==expected,'exact atom hierarchy');return result

def verify_structure(d,frames):
    payload=W*H*4
    require(len(d)==635+payload*COUNT,'exact bounded output size')
    top=children(d,(0,len(d)),[b'ftyp',b'moov',b'mdat']);require(d[slice(*top[b'ftyp'])]==b'qt  \0\0\0\0qt  ','QuickTime brand')
    moov=children(d,top[b'moov'],[b'mvhd',b'trak']);mv,_=moov[b'mvhd'];require(fields(d,mv,4,4,4,4,4,4)==(0,0,0,RATE,COUNT*DELTA,65536),'movie version/timescale/duration/rate')
    trak=children(d,moov[b'trak'],[b'tkhd',b'mdia']);tk,_=trak[b'tkhd'];require(fields(d,tk,4,4,4,4,4,4)==(7,0,0,1,0,COUNT*DELTA),'track id/time');require(fields(d,tk+76,4,4)==(W*65536,H*65536),'track dimensions')
    mdia=children(d,trak[b'mdia'],[b'mdhd',b'hdlr',b'minf']);md,_=mdia[b'mdhd'];require(fields(d,md,4,4,4,4,4)==(0,0,0,RATE,COUNT*DELTA),'media timescale/duration');h,_=mdia[b'hdlr'];require(d[h+4:h+12]==b'mhlrvide','media handler')
    minf=children(d,mdia[b'minf'],[b'vmhd',b'hdlr',b'dinf',b'stbl']);h,_=minf[b'hdlr'];require(d[h+4:h+12]==b'dhlralis','data handler');di=children(d,minf[b'dinf'],[b'dref']);a,z=di[b'dref'];require(fields(d,a,4,4)==(0,1),'one data reference');refs=children(d,(a+8,z),[b'alis']);require(fields(d,refs[b'alis'][0],4)==(1,),'same-file reference')
    st=children(d,minf[b'stbl'],[b'stsd',b'stts',b'stsc',b'stsz',b'stco']);a,z=st[b'stsd'];require(fields(d,a,4,4)==(0,1),'one sample description');desc=children(d,(a+8,z),[b'raw ']);a,z=desc[b'raw '];require(z-a==78 and fields(d,a+6,2)==(1,) and fields(d,a+24,2,2)==(W,H) and fields(d,a+40,2)==(1,) and fields(d,a+74,2,2)==(32,65535),'raw ARGB32 description')
    require(fields(d,st[b'stts'][0],4,4,4,4)==(0,1,COUNT,DELTA),'constant exact frame delta')
    require(fields(d,st[b'stsc'][0],4,4,4,4,4)==(0,1,1,COUNT,1),'one chunk uses all samples and description1')
    require(fields(d,st[b'stsz'][0],4,4,4)==(0,payload,COUNT),'constant sample size/count')
    start,end=top[b'mdat'];require(fields(d,st[b'stco'][0],4,4,4)==(0,1,start),'absolute chunk offset');require(end-start==payload*COUNT,'complete mdat')
    for i,f in enumerate(frames):
        rgb=expected_rgb(f);argo=b''.join(b'\xff'+rgb[j:j+3] for j in range(0,len(rgb),3));require(d[start+i*payload:start+(i+1)*payload]==argo,'top-down opaque ARGB/matte and frame order')

def ffmpeg_oracle(data,frames,ffmpeg):
    with tempfile.TemporaryDirectory(prefix='wang-mov-oracle-') as temp:
        p=P(temp)/'fixture.mov';p.write_bytes(data)
        base=[ffmpeg,'-nostdin','-threads','1','-i',str(p),'-map','0:v:0','-fps_mode','passthrough']
        rgb=subprocess.check_output([ffmpeg,'-v','error',*base[1:],'-f','rawvideo','-pix_fmt','rgb24','pipe:1'],timeout=20)
        require(rgb==b''.join(map(expected_rgb,frames)),'independent decoded pixel equality')
        log=subprocess.run([ffmpeg,'-v','info',*base[1:],'-vf','showinfo','-f','null','-'],capture_output=True,text=True,timeout=20,check=True).stderr
        require(re.search(r'Stream #0:0.*Video: rawvideo .*argb, 7x5',log) and not re.search(r'Stream #0:[1-9].*Audio:',log),'independent actual raw ARGB video, no audio')
        require('config in time_base: 1/30000, frame_rate: 30000/1001' in log,'independent exact rational timebase')
        timestamps=[(int(a),int(b),int(c)) for a,b,c in re.findall(r'n:\s*(\d+) pts:\s*(\d+).*?duration:\s*(\d+) .*?fmt:argb',log)]
        require(timestamps==[(0,0,1001),(1,1001,1001),(2,2002,1001)],'independent actual PTS/durations')
        return {'decoded_bytes':len(rgb),'decoded_sha256':hashlib.sha256(rgb).hexdigest(),'pts_ticks':[0,1001,2002],'sample_duration_ticks':1001,'time_base':'1/30000','frame_rate':'30000/1001','movie_duration_ticks':3003}

def main():
    p=argparse.ArgumentParser();p.add_argument('hexfile',type=P);p.add_argument('--ffmpeg',default=shutil.which('ffmpeg'));a=p.parse_args();require(a.ffmpeg is not None,'explicit existing FFmpeg oracle required; no installer');require(a.hexfile.stat().st_size<=4096,'tiny exact fixture bound');data=bytes.fromhex(a.hexfile.read_text());frames=source_frames();verify_structure(data,frames);print(json.dumps({'bytes':len(data),'sha256':hashlib.sha256(data).hexdigest(),**ffmpeg_oracle(data,frames,a.ffmpeg)},sort_keys=True))
if __name__=='__main__':main()
