#!/usr/bin/env python3
"""Verify a tiny actual Wang mux of independent pre-encoded VP8 frames.
FFmpeg is a maintainer-only oracle, never a shipped codec.
"""
import argparse, hashlib, json, pathlib, re, struct, subprocess, tempfile
from fractions import Fraction
P=pathlib.Path
WIDTH=16;HEIGHT=16;COUNT=3;RATE=Fraction(30000,1001)
PTS=[0,33,67];DUR=[33,34,33]

def need(ok,msg):
    if not ok:raise ValueError(msg)
def run(args,**kw):return subprocess.check_output(list(map(str,args)),timeout=45,**kw)
def sha(data):return hashlib.sha256(data).hexdigest()
def vint(b,at,end,is_id=False):
    need(at<end and b[at]!=0,'EBML truncated/no VINT marker');m=128;w=1
    while not b[at]&m:m>>=1;w+=1
    need(w<=(4 if is_id else 8) and at+w<=end,'EBML VINT width/range');v=int.from_bytes(b[at:at+w],'big')
    if not is_id:
        v^=1<<(7*w);need(v!=(1<<(7*w))-1,'unknown-sized element forbidden');need(w==1 or v>=(1<<(7*(w-1)))-1,'nonminimal finite VINT width')
    return v,at+w

def children(b,start,end,ids=None):
    rows=[];p=start
    while p<end:
        h=p;tag,p=vint(b,p,end,True);n,p=vint(b,p,end);need(p+n<=end,'element exceeds parent');rows.append((tag,h,p,p+n));p+=n
    need(p==end,'exact parent extent');
    if ids is not None:need([r[0] for r in rows]==ids,'exact element children')
    return rows

def child(b,r,ids=None):return children(b,r[2],r[3],ids)
def u(b,r):
    d=b[r[2]:r[3]];need(0<len(d)<=8,'exact integer element');return int.from_bytes(d,'big')
def leaf(b,r,data):need(b[r[2]:r[3]]==data,'exact binary/text element')

def ivf_packets(b):
    need(len(b)>=32 and len(b)<=65536,'IVF fixture bound');sig,version,hs,codec,w,h,rate,scale,count,_=struct.unpack_from('<4sHH4sHHIIII',b,0)
    need((sig,version,hs,codec,w,h,count)==(b'DKIF',0,32,b'VP80',WIDTH,HEIGHT,COUNT) and Fraction(rate,scale)==RATE,'real VP8 IVF header')
    at=hs;packets=[]
    for i in range(COUNT):
        need(at+12<=len(b),'IVF truncated frame header');n,ts=struct.unpack_from('<IQ',b,at);at+=12
        need(10<n<=16384 and at+n<=len(b) and Fraction(ts*scale,rate)==i/RATE,'IVF exact packet/time extent');p=b[at:at+n];at+=n
        tag=int.from_bytes(p[:3],'little');need(tag%2==0 and (tag>>4)&1 and ((tag>>1)&7)<=3 and 0<tag>>5<len(p)-10 and p[3:6]==b'\x9d\x01\x2a' and struct.unpack_from('<HH',p,6)==(WIDTH,HEIGHT),'visible real VP8 keyframe envelope');packets.append(p)
    need(at==len(b),'IVF trailing data');return packets

def verify_container(b,packets):
    need(len(b)<=65536,'WebM bounded fixture');ebml,seg=children(b,0,len(b),[0x1A45DFA3,0x18538067]);
    rows=child(b,ebml,[0x4286,0x42F7,0x42F2,0x42F3,0x4282,0x4287,0x4285]);need([u(b,x) for x in rows[:4]]==[1,1,4,8] and [u(b,x) for x in rows[5:]]==[4,2],'exact EBML schema');leaf(b,rows[4],b'webm')
    seek,info,tracks,cues,*clusters=child(b,seg,[0x114D9B74,0x1549A966,0x1654AE6B,0x1C53BB6B]+[0x1F43B675]*COUNT)
    for entry,target in zip(child(b,seek,[0x4DBB]*3),(info,tracks,cues)):
        sid,pos=child(b,entry,[0x53AB,0x53AC]);leaf(b,sid,target[0].to_bytes(4,'big'));need(u(b,pos)==target[1]-seg[2],'absolute Segment-relative SeekHead target')
    scale,duration,mux,writer=child(b,info,[0x2AD7B1,0x4489,0x4D80,0x5741]);need(u(b,scale)==1000000 and struct.unpack('>d',b[duration[2]:duration[3]])==(100.0,),'exact timebase/duration ticks');leaf(b,mux,b'wang-av');leaf(b,writer,b'wang-av')
    (track,)=child(b,tracks,[0xAE]);num,uid,kind,lacing,codec,video=child(b,track,[0xD7,0x73C5,0x83,0x9C,0x86,0xE0]);need([u(b,r) for r in (num,uid,kind,lacing)]==[1,1,1,0],'single video track no lacing');leaf(b,codec,b'V_VP8');w,h=child(b,video,[0xB0,0xBA]);need((u(b,w),u(b,h))==(WIDTH,HEIGHT),'track dimensions')
    points=child(b,cues,[0xBB]*COUNT)
    for i,(point,cluster,packet) in enumerate(zip(points,clusters,packets)):
        time,position=child(b,point,[0xB3,0xB7]);trackno,offset=child(b,position,[0xF7,0xF1]);need(u(b,time)==PTS[i] and u(b,trackno)==1 and u(b,offset)==cluster[1]-seg[2],'keyframe Cue time and exact Cluster target')
        timestamp,group=child(b,cluster,[0xE7,0xA0]);block,duration=child(b,group,[0xA1,0x9B]);need(u(b,timestamp)==PTS[i] and u(b,duration)==DUR[i],'exact Cluster and BlockDuration ticks')
        payload=b[block[2]:block[3]];need(payload[:4]==b'\x81\0\0\0' and payload[4:]==packet,'exact Block track/delta/flags and compressed frame bytes')

def main():
    a=argparse.ArgumentParser()
    a.add_argument('--ivf',required=True,type=P);a.add_argument('--webm-hex',required=True,type=P)
    a.add_argument('--ffmpeg',required=True,type=P);a.add_argument('--ffmpeg-sha256',required=True)
    v=a.parse_args()
    ffmpeg=v.ffmpeg.resolve(strict=True)
    need(ffmpeg.is_file() and re.fullmatch(r'[0-9a-f]{64}',v.ffmpeg_sha256),'exact existing independent decoder identity required')
    with ffmpeg.open('rb') as f:need(hashlib.file_digest(f,'sha256').hexdigest()==v.ffmpeg_sha256,'decoder SHA mismatch')
    for f,limit in [(v.ivf,65536),(v.webm_hex,131073)]:
        need(f.is_file() and not f.is_symlink() and 0<f.stat().st_size<=limit,'bounded exact fixture input')
    packets=ivf_packets(v.ivf.read_bytes());b=bytes.fromhex(v.webm_hex.read_text());verify_container(b,packets)
    with tempfile.TemporaryDirectory(prefix='wang-webm-vp8-oracle-') as d:
        webm=P(d)/'actual.webm';webm.write_bytes(b)
        log=subprocess.run([str(ffmpeg),'-v','info','-nostdin','-threads','1','-i',str(webm),'-map','0:v:0','-fps_mode','passthrough','-vf','showinfo','-f','null','-'],capture_output=True,text=True,timeout=20,check=True).stderr
        need(re.search(r'Stream #0:0.*Video: vp8, .*16x16',log) and not re.search(r'Stream #0:[1-9]',log),'independent single actual VP8 stream')
        need('config in time_base: 1/1000' in log,'independent actual millisecond timebase')
        matches=[tuple(map(int,m)) for m in re.findall(r'n:\s*(\d+) pts:\s*(\d+).*?duration:\s*(\d+).*?s:16x16 .*?iskey:(\d+) type:I',log)]
        need(matches==[(i,PTS[i],DUR[i],1) for i in range(COUNT)],'independent exact decoded frame timing and keyframe')
        def decode(leaf):return run([ffmpeg,'-nostdin','-v','error','-threads','1','-i',leaf,'-map','0:v:0','-fps_mode','passthrough','-f','rawvideo','-pix_fmt','rgb24','pipe:1'])
        source_rgb=decode(v.ivf);webm_rgb=decode(webm);need(len(source_rgb)==WIDTH*HEIGHT*3*COUNT and source_rgb==webm_rgb,'independent decoded equality to source encoded packets')
        second=run([ffmpeg,'-nostdin','-v','error','-threads','1','-ss','0.033','-i',webm,'-map','0:v:0','-frames:v','1','-f','rawvideo','-pix_fmt','rgb24','pipe:1']);need(second==source_rgb[WIDTH*HEIGHT*3:WIDTH*HEIGHT*6],'actual seek to second keyframe')
    print(json.dumps({'scope':'actual Wang-generated VP8 mux with independently encoded and independently decoded packets; no Wang encoder claim','bytes':len(b),'sha256':sha(b),'decoded_sha256':sha(webm_rgb),'pts_ms':PTS,'duration_ms':DUR,'frame_count':COUNT,'seek_second':True,'ffmpeg_sha256':v.ffmpeg_sha256,'ivf_sha256':sha(v.ivf.read_bytes())},sort_keys=True))
if __name__=='__main__':main()
