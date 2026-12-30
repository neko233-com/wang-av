"""Developer-only self-generated synthetic AVC framing oracle; no runtime codec."""
import hashlib, json, pathlib, subprocess, sys
if not __debug__: raise SystemExit("assertions required")
import argparse
parser=argparse.ArgumentParser(description=__doc__);parser.add_argument("--ffmpeg",required=True);parser.add_argument("--output",required=True);args=parser.parse_args()
base=pathlib.Path(args.output);ff=pathlib.Path(args.ffmpeg).resolve()
def sha(b): return hashlib.sha256(b).hexdigest()
assert sha(ff.read_bytes())=="591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e"
base.mkdir();out=base/"reference";out.mkdir()
def run(name,args):
    p=subprocess.run([str(ff),"-nostdin","-hide_banner","-loglevel","error","-threads","1",*args],capture_output=True,timeout=15)
    (out/(name+".stdout")).write_bytes(p.stdout); (out/(name+".stderr")).write_bytes(p.stderr)
    assert p.returncode==0, (name,p.returncode,p.stderr)
    return p.stdout
raw=run("encode",["-f","lavfi","-i","testsrc2=size=32x18:rate=30","-frames:v","3","-an","-c:v","libx264","-threads","1","-profile:v","high","-level:v","4.1","-pix_fmt","yuv420p","-g","2","-bf","0","-x264-params","scenecut=0:keyint=2:min-keyint=2","-f","flv","pipe:1"])
assert len(raw)<=65536 and raw[:5]==b"FLV\x01\x01"
(out/"input.flv").write_bytes(raw)
pos=int.from_bytes(raw[5:9],"big"); assert pos==9 and raw[pos:pos+4]==b"\0"*4; pos+=4
cfg=None; frames=[]
while pos<len(raw):
    assert len(raw)-pos>=15
    tag=raw[pos]; n=int.from_bytes(raw[pos+1:pos+4],"big"); dts=int.from_bytes(raw[pos+4:pos+7],"big")+(raw[pos+7]<<24)
    assert raw[pos+8:pos+11]==b"\0"*3 and 0<=n<=len(raw)-pos-15
    b=raw[pos+11:pos+11+n]; assert int.from_bytes(raw[pos+11+n:pos+15+n],"big")==11+n
    pos+=15+n
    if tag!=9: continue
    assert len(b)>=5 and b[0]&15==7
    typ=b[1]; cts=int.from_bytes(b[2:5],"big",signed=True)
    if typ==0:
        assert cfg is None and cts==0; cfg=b[5:]
    elif typ==1:
        assert cfg is not None; frames.append((dts,cts,b[0]>>4,b[5:]))
    else: assert typ==2 and len(b)==5
assert cfg and len(frames)==3 and cfg[0]==1 and cfg[1]==100 and cfg[3]==41 and cfg[4:6]==b"\xff\xe1"
sn=int.from_bytes(cfg[6:8],"big"); sa=8; at=sa+sn; assert cfg[at]==1
pn=int.from_bytes(cfg[at+1:at+3],"big"); pa=at+3; end=pa+pn
assert cfg[sa]&31==7 and cfg[sa+1:sa+4]==cfg[1:4] and cfg[pa]&31==8
assert cfg[end:] in (b"",b"\xfd\xf8\xf8\x00")
def split(b):
    pos=0; units=[]
    while pos<len(b):
        assert len(b)-pos>=4
        n=int.from_bytes(b[pos:pos+4],"big"); pos+=4
        assert 2<=n<=len(b)-pos; units.append(b[pos:pos+n]); pos+=n
    return units
annex=b"\0\0\0\1"+cfg[sa:sa+sn]+b"\0\0\0\1"+cfg[pa:pa+pn]
data={"config":{"bytes":len(cfg),"sha256":sha(cfg),"compatibility":cfg[2],"spsOffset":sa,"spsBytes":sn,"ppsOffset":pa,"ppsBytes":pn,"extension":len(cfg)-end},"frames":[]}
assert [d for d,c,k,b in frames]==[0,33,67]
for i,(d,c,k,b) in enumerate(frames):
    units=split(b); types=[u[0]&31 for u in units]; refs=[(u[0]>>5)&3 for u in units]
    assert all(not u[0]&128 for u in units) and all(t in (1,5,6,9,12) for t in types)
    assert c==0 and (5 in types)==(k==1) and not (1 in types and 5 in types)
    assert k==[1,2,1][i]
    for u in units: annex+=b"\0\0\0\1"+u
    data["frames"].append({"bytes":len(b),"sha256":sha(b),"dts":d,"cts":c,"nalTypes":types,"refIdc":refs})
    (out/f"frame{i}.avcc").write_bytes(b)
(out/"config.avcc").write_bytes(cfg); (out/"stream.264").write_bytes(annex)
dec1=run("decode-flv",["-f","flv","-i",str(out/"input.flv"),"-map","0:v:0","-f","rawvideo","-pix_fmt","yuv420p","pipe:1"])
dec2=run("decode-annexb",["-f","h264","-i",str(out/"stream.264"),"-map","0:v:0","-f","rawvideo","-pix_fmt","yuv420p","pipe:1"])
assert dec1==dec2 and len(dec1)==3*32*18*3//2
data["decoded"]={"bytes":len(dec1),"sha256":sha(dec1),"frames":3,"width":32,"height":18}
data["flv"]={"bytes":len(raw),"sha256":sha(raw)}
data["annexb"]={"bytes":len(annex),"sha256":sha(annex)}
def fn(name,b): return f'pub fn {name}()->bytes{{return Crypto.HexDecodeBytes("{b.hex()}");}}\n'
fixture=fn("Config",cfg)+"".join(fn(f"Frame{i}",row[3]) for i,row in enumerate(frames))
(base/"AvcFramingFixture.wang").write_text(fixture)
(out/"Reference.json").write_text(json.dumps(data,indent=2)+"\n")
print(json.dumps(data,sort_keys=True))
