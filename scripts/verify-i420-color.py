#!/usr/bin/env python3
# Developer independent integer reference. No external codec/runtime required.
from pathlib import Path
import hashlib,json,subprocess,sys,tempfile
root=Path(__file__).resolve().parent;wang=Path(sys.argv[1]).resolve(strict=True)
assert hashlib.sha256(wang.read_bytes()).hexdigest()==sys.argv[2]
def sha(b):return hashlib.sha256(b).hexdigest()
def convert(raw,w,h,matte):
    rgb=[tuple((raw[i+k]*raw[i+3]+matte[k]*(255-raw[i+3])+127)//255 for k in range(3)) for i in range(0,len(raw),4)]
    y=bytes((66*r+129*g+25*b+128)//256+16 for r,g,b in rgb);u=[];v=[]
    for j in range(0,h,2):
        for i in range(0,w,2):
            r,g,b=map(sum,zip(*(rgb[(j+dy)*w+i+dx] for dy in range(2) for dx in range(2))))
            u.append(128+(-38*r-74*g+112*b+512)//1024);v.append(128+(112*r-94*g-18*b+512)//1024)
    return y+bytes(u)+bytes(v)
def run(args,w):
    r=subprocess.run([str(x) for x in args],cwd=w,env={'PATH':'/usr/bin:/bin','HOME':str(w),'CWANG':'0','GIT_ALLOW_PROTOCOL':'none'},capture_output=True,timeout=15);assert r.returncode==0,(args[0],r.stderr[:1000]);return r
cases=[(bytes.fromhex('ff0000ff00ff00ff0000ffffffffffff010203000a141e801122334455667788'),4,2,(17,34,51)),(bytes([0,0,0,255])*4,2,2,(0,0,0)),(bytes([255,255,255,255])*4,2,2,(0,0,0)),(bytes([255,0,0,255])*4,2,2,(0,0,0)),(bytes([0,0,255,255])*4,2,2,(0,0,0)),(bytes.fromhex('01020300aabbcc0001020300aabbcc00'),2,2,(17,34,51))]
# Additional odd chroma rounding and checkerboard alpha fixtures with exact tiny 16x16 geometry.
raw=bytes((i*37+19)%256 for i in range(16*16*4));cases.append((raw,16,16,(23,137,211)))
with tempfile.TemporaryDirectory(prefix='wang-i420-color-oracle-') as td:
    w=Path(td);src=root/'I420Color.wang'
    if not src.exists():src=root.parent/'src'/'I420Color.wang'
    (w/'I420Color.wang').write_bytes(src.read_bytes());code='import "I420Color.wang" as C;\nfn main(){\n';expected=[]
    for n,(raw,width,height,matte) in enumerate(cases):
        m=matte[0]*65536+matte[1]*256+matte[2];o=convert(raw,width,height,matte);expected.append(o.hex());code+=f'const r{n}=C.Rgba8ToI420Bt601Limited(Crypto.HexDecodeBytes("{raw.hex()}"),{width},{height},{m},{width*height},{len(o)});Assert(r{n}.Ok);Io.Println(Crypto.HexEncode(r{n}.I420));\n'
    code+='}\n';entry=w/'Main.wang';entry.write_text(code);strict=json.loads(run([wang,'check',entry,'--ownership','--json'],w).stdout);assert strict['ok'] and strict['diagnostics']==[]
    vm=run([wang,'run',entry],w).stdout;built=w/'built';run([wang,'build',entry,'--target','macos','-o',built],w);native=run([built/'Main'],w).stdout;assert vm==native==('\n'.join(expected)+'\n').encode()
    print(json.dumps({'scope':'independent integer BT.601 limited-range, straight-alpha caller matte, 2x2 chroma basis one rounding','strict':strict,'sourceNativeIdentical':True,'cases':len(cases),'outputSha256':sha(vm),'lastI420Sha256':sha(bytes.fromhex(expected[-1]))},separators=(',',':')))
