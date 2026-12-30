"""Independent exact byte-span oracle over the known synthetic aligned TS fixture."""
from pathlib import Path
import hashlib,re,struct,json,argparse
parser=argparse.ArgumentParser(description="Generate independent declared PES span fixture in a fresh directory");parser.add_argument("--fixture",required=True,type=Path);parser.add_argument("--output",required=True,type=Path);args=parser.parse_args();p=args.output.resolve();p.mkdir(exist_ok=False)
fixture=args.fixture.read_bytes();assert hashlib.sha256(fixture).hexdigest()=='e7c4b9201b18b34d6e82c1f3c462de4a7f65f73d16a6d6d5deb344345166ac46'
m=re.search(rb'pub fn Valid\(\)->bytes\{return Crypto.HexDecodeBytes\("([0-9a-f]+)"\);\}',fixture);assert m
raw=bytes.fromhex(m.group(1).decode());assert len(raw)==2256 and hashlib.sha256(raw).hexdigest()=='3358f1c06e41c91a04a4fadabbed734dda8d2c9b2d2659f0f93546d67e17dca8'
# An additional finite audio PES start has no first-packet ES bytes, then
# four bytes in its continuation. Timestamp directly bit-packed (180000).
def packet(pid,cc,start,data):
    n=183-len(data);assert 1<=n<=182
    return bytes([0x47,(0x40 if start else 0)|(pid>>8),pid&255,0x30|cc,n,0])+b'\xff'*(n-1)+data
def timestamp(t):return bytes([0x21|((t>>29)&14),(t>>22)&255,((t>>14)&254)|1,(t>>7)&255,((t<<1)&254)|1])
extra=packet(258,9,True,b'\x00\x00\x01\xc0'+struct.pack('>H',12)+b'\x80\x80\x05'+timestamp(180000))+packet(258,10,False,b'\x01\x02\x03\x04')
full=raw+extra;assert len(full)==2632
# Separate standard bit operations and packet header walk. Exact known ES
# PIDs are the independent fixture's declared types, not inferred codecs.
spans=[];positions={};remaining={}
for i in range(0,len(full),188):
    b=full[i:i+188]; assert b[0]==0x47
    pid=((b[1]&31)<<8)|b[2];af=(b[3]>>4)&3;start=bool(b[1]&0x40)
    if pid not in (257,258) or not af&1:continue
    a=4 if af==1 else 5+b[4];sid=0;pts=dts=-1;plen=-1
    def readts(t):return ((t[0]>>1)&7)<<30|t[1]<<22|(t[2]>>1)<<15|t[3]<<7|t[4]>>1
    if start:
        assert b[a:a+3]==b'\x00\x00\x01';sid=b[a+3];plen=int.from_bytes(b[a+4:a+6],'big'); h=b[a+8]; flags=b[a+7]>>6
        if flags>=2:pts=readts(b[a+9:a+14])
        if flags==3:dts=readts(b[a+14:a+19])
        remaining[pid]=-1 if plen==0 else plen-3-h;positions[pid]=0;a+=9+h
    data=b[a:];offset=positions[pid];positions[pid]+=len(data)
    if remaining[pid]>=0:remaining[pid]-=len(data);assert remaining[pid]>=0
    spans.append(dict(index=i//188,pid=pid,counter=b[3]&15,start=start,streamId=sid,pts=pts,dts=dts,packetLength=plen,remaining=remaining[pid],offset=offset,bytes=len(data),hex=data.hex(),sha256=hashlib.sha256(data).hexdigest()))
assert [(x['index'],x['offset'],x['bytes'],x['remaining']) for x in spans]==[(2,0,150,30),(3,150,30,0),(5,0,4,0),(6,0,3,-1),(7,3,5,-1),(12,0,0,4),(13,0,4,0)]
assert [x['hex'] for x in spans]==[bytes(range(150)).hex(),(b'x'*30).hex(),'41424344','555657','6162636465','','01020304']
(p/'PesSpanFixture.wang').write_text('pub fn WithEmptyStart()->bytes{return Crypto.HexDecodeBytes("'+full.hex()+'");}\n')
r=dict(fixtureBytes=len(full),sha256=hashlib.sha256(full).hexdigest(),spans=spans,scope='seven opaque declared ES packet spans, no access units or codec data');(p/'SpanReferenceReceipt.json').write_text(json.dumps(r,indent=2)+'\n');print(json.dumps(r,sort_keys=True))
