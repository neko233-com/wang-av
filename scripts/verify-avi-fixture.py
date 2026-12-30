#!/usr/bin/env python3
"""Independent tiny RIFF/AVI structure and FFmpeg pixel oracle; no shipped FFmpeg."""
import argparse
import hashlib
import json
from fractions import Fraction
from pathlib import Path
import struct
import subprocess
import tempfile

RATE = Fraction(30000, 1001)
MATTE = (32, 64, 96)
FRAMES_3X2 = [bytes.fromhex(s) for s in (
    "ff0000ff00ff00800000ff00ffffffff000000ff0a141e80",
    "112233ff445566ff778899ffaabbccffddeeffff000000ff",
    "000000000000000000000000000000000000000000000000",
)]

def input_frames(kind):
    if kind == "3x2":
        return 3, 2, FRAMES_3X2
    frames = []
    for f in range(3):
        frame = bytearray()
        for y in range(5):
            for x in range(7):
                frame.extend(((17+71*f+29*x+11*y)%256,
                              (39+43*f+7*x+37*y)%256,
                              (101+19*f+13*x+23*y)%256,
                              (0,64,128,255)[(x+y+f)%4]))
        frames.append(bytes(frame))
    return 7, 5, frames

def require(ok, why):
    if not ok:
        raise ValueError(why)

def u32(data, at):
    return struct.unpack_from("<I", data, at)[0]

def chunks(data, start, end):
    while start < end:
        require(start+8 <= end, "truncated chunk header")
        size = u32(data, start+4)
        stop = start+8+size
        require(stop+(size&1) <= end, "chunk bounds")
        if size&1:
            require(data[stop] == 0, "nonzero RIFF padding")
        yield data[start:start+4], start, start+8, stop
        start = stop+(size&1)
    require(start == end, "chunk end")

def expected_rgb(frame):
    return bytes((frame[i+c]*frame[i+3]+MATTE[c]*(255-frame[i+3])+127)//255
                 for i in range(0,len(frame),4) for c in range(3))

def verify_structure(data, w, h, frames):
    stride = (3*w+3)//4*4
    payload = stride*h
    require(len(data)==232+len(frames)*(payload+24), "exact output size")
    require(data[:4]==b"RIFF" and u32(data,4)==len(data)-8 and data[8:12]==b"AVI ", "RIFF envelope")
    top=list(chunks(data,12,len(data)))
    require([r[0] for r in top]==[b"LIST",b"LIST",b"idx1"], "top-level layout")
    _,_,hd,end=top[0]
    require(data[hd:hd+4]==b"hdrl", "hdrl")
    head=list(chunks(data,hd+4,end));require([r[0] for r in head]==[b"avih",b"LIST"], "header layout")
    _,_,av,e=head[0];require(e-av==56, "avih length")
    require((u32(data,av),u32(data,av+12),u32(data,av+16),u32(data,av+24),u32(data,av+28),u32(data,av+32),u32(data,av+36))==(33367,16,3,1,payload,w,h), "avih values")
    _,_,st,e=head[1];require(data[st:st+4]==b"strl", "strl")
    stream=list(chunks(data,st+4,e));require([r[0] for r in stream]==[b"strh",b"strf"], "stream header layout")
    _,_,sh,e=stream[0];require(e-sh==56 and data[sh:sh+8]==b"vidsDIB ", "stream header")
    require((u32(data,sh+20),u32(data,sh+24),u32(data,sh+32),u32(data,sh+36))==(1001,30000,3,payload), "exact stream rate/count/size")
    require(struct.unpack_from("<hhhh",data,sh+48)==(0,0,w,h), "stream rectangle")
    _,_,sf,e=stream[1]
    require(e-sf==40 and struct.unpack_from("<IiiHHII",data,sf)==(40,w,h,1,24,0,payload), "BI_RGB24")
    _,_,mv,e=top[1];require(data[mv:mv+4]==b"movi", "movi")
    video=list(chunks(data,mv+4,e));require(len(video)==len(frames), "frame count")
    _,_,ix,e=top[2];require(e-ix==16*len(frames), "index length")
    for n,(kind,header,a,b) in enumerate(video):
        require(kind==b"00db" and b-a==payload, "raw frame chunk")
        rgb=expected_rgb(frames[n])
        for y in range(h):
            row=data[a+y*stride:a+(y+1)*stride]
            target=rgb[(h-1-y)*w*3:(h-y)*w*3]
            require(row[:w*3]==b"".join(target[i:i+3][::-1] for i in range(0,len(target),3)), "BGR/matte/orientation")
            require(row[w*3:]==bytes(stride-w*3), "zero row padding")
        require(struct.unpack_from("<4sIII",data,ix+16*n)==(b"00db",16,header-mv,payload), "idx1 address/length/keyframe")

def player(data,w,h,frames):
    with tempfile.TemporaryDirectory(prefix="wang-avi-oracle-") as tmp:
        path=Path(tmp)/"fixture.avi";path.write_bytes(data)
        probe=json.loads(subprocess.check_output(["ffprobe","-v","error","-select_streams","v:0","-count_frames","-show_streams","-show_frames","-of","json",str(path)],timeout=20))
        streams=probe["streams"];require(len(streams)==1,"one stream")
        s=streams[0];require(s["codec_name"]=="rawvideo" and s["pix_fmt"]=="bgr24" and (s["width"],s["height"])==(w,h),"player codec/dimensions")
        require(int(s["nb_read_frames"])==3 and Fraction(s["r_frame_rate"])==RATE,"player frame count/rate")
        tb=Fraction(s["time_base"])
        times=[int(f["pts"])*tb for f in probe["frames"]]
        require(times==[Fraction(i,1)/RATE for i in range(3)],"player exact PTS")
        require(int(s["duration_ts"])*tb==3/RATE,"player exact duration")
        decoded=subprocess.check_output(["ffmpeg","-v","error","-threads","1","-i",str(path),"-map","0:v:0","-vsync","0","-f","rawvideo","-pix_fmt","rgb24","pipe:1"],timeout=20)
        require(decoded==b"".join(map(expected_rgb,frames)),"independent decoded RGB")
        return {"pts":[str(x) for x in times],"duration":str(3/RATE),"decoded_sha256":hashlib.sha256(decoded).hexdigest()}

def main():
    p=argparse.ArgumentParser();p.add_argument("kind",choices=["3x2","7x5"]);p.add_argument("hexfile",type=Path);args=p.parse_args()
    require(args.hexfile.stat().st_size<=2048,"bounded fixture")
    data=bytes.fromhex(args.hexfile.read_text());w,h,frames=input_frames(args.kind)
    verify_structure(data,w,h,frames)
    print(json.dumps({"fixture":args.kind,"bytes":len(data),"sha256":hashlib.sha256(data).hexdigest(),**player(data,w,h,frames)},sort_keys=True))
if __name__=="__main__":
    main()
