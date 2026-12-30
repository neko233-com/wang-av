"""Independent tiny H.222.0-aligned metadata fixture. No codec payloads."""
from pathlib import Path
import struct,json,hashlib,argparse
parser=argparse.ArgumentParser(description="Generate a new owned scratch directory of tiny synthetic TS reference data");parser.add_argument("--output",required=True,type=Path);p=parser.parse_args().output.resolve();p.mkdir(exist_ok=False)

def crc(b):
    # Standard MPEG-2 CRC-32 direct bitwise oracle (not Wang table arithmetic).
    x=0xffffffff
    for a in b:
        x^=a<<24
        for _ in range(8): x=((x<<1)^(0x04c11db7 if x&0x80000000 else 0))&0xffffffff
    return x

def section(table,body):
    n=len(body)+4; s=bytes([table,0xb0|(n>>8),n&255])+body
    s+=struct.pack('>I',crc(s)); assert crc(s)==0
    return s

def psi(pid,cc,s):return bytes([0x47,0x40|(pid>>8),pid&255,0x10|cc,0])+s+b'\xff'*(183-len(s))
def pat(v=0,pmt=256):return section(0,struct.pack('>HBBBHH',1,0xc1|(v<<1),0,0,7,0xe000|pmt))
def pmt(v=0):
    d=bytes([0x52,1,0x01]); e=bytes([0x0a,1,0x65]); body=struct.pack('>HBBBHH',7,0xc1|(v<<1),0,0,0xe000|257,0xf000|len(d))+d
    body+=struct.pack('>BHH',2,0xe000|257,0xf000)+struct.pack('>BHH',15,0xe000|258,0xf000|len(e))+e
    return section(2,body)
def stamp(t,prefix):
    assert 0<=t<1<<33
    return bytes([(prefix<<4)|((t>>29)&14)|1,(t>>22)&255,((t>>14)&254)|1,(t>>7)&255,((t<<1)&254)|1])
def pcr(base,ext): return (base<<15|0x7e00|ext).to_bytes(6,'big')
def packet(pid,cc,data=None,start=False,clock=None,random=False):
    if data is None:
        af=2; body=bytes([0x10 if clock else 0])+(pcr(*clock) if clock else b''); n=183; payload=b''
    elif len(data)==184 and clock is None and not random:
        af=1; return bytes([0x47,(0x40 if start else 0)|(pid>>8),pid&255,0x10|cc])+data
    else:
        af=3; n=183-len(data); body=bytes([(0x40 if random else 0)|(0x10 if clock else 0)])+(pcr(*clock) if clock else b'') if n else b''; payload=data
    assert len(body)<=n and 0<=n<=183
    result=bytes([0x47,(0x40 if start else 0)|(pid>>8),pid&255,(af<<4)|cc,n])+body+b'\xff'*(n-len(body))+payload
    assert len(result)==188; return result

def pes(sid,length,data,pts=None,dts=None):
    h=b'' if pts is None else stamp(pts,3 if dts is not None else 2)+(stamp(dts,1) if dts is not None else b'')
    return b'\0\0\1'+bytes([sid])+struct.pack('>H',length)+bytes([0x84,0xc0 if dts is not None else 0x80 if pts is not None else 0,len(h)])+h+data

max33=(1<<33)-1
rows=[psi(0,15,pat()),psi(256,0,pmt()),packet(257,4,pes(0xe0,193,bytes(range(150)),max33,max33-1),True,(max33-1,299),True),packet(257,5,b'x'*30),packet(257,5),packet(258,8,pes(0xc0,12,b'ABCD',90000),True),packet(257,6,pes(0xe0,0,b'UVW',0),True),packet(257,7,b'abcde'),psi(0,0,pat()),psi(256,1,pmt()),packet(17,3,b'\xff'*184,True),packet(8191,12,b'\xff'*184)]
assert all(len(x)==188 for x in rows)
full=b''.join(rows)
# Independent raw-field witnesses. Each tuple is manually chosen from known
# construction; time and extent are evaluated by standard bitwise parsing.
record=[]
for ix,x in enumerate(rows):
    pid=((x[1]&31)<<8)|x[2];cc=x[3]&15;af=(x[3]>>4)&3;at=4 if af==1 else 5+x[4]
    payload=188-at if af&1 else 0
    record.append((ix,pid,cc,bool(x[1]&0x40),payload))
assert record==[(0,0,15,True,184),(1,256,0,True,184),(2,257,4,True,169),(3,257,5,False,30),(4,257,5,False,0),(5,258,8,True,18),(6,257,6,True,17),(7,257,7,False,5),(8,0,0,True,184),(9,256,1,True,184),(10,17,3,True,184),(11,8191,12,False,184)]
ps=5+rows[2][4]; q=int.from_bytes(rows[2][6:12],'big');assert (q>>15)*300+(q&511)==(max33-1)*300+299
assert rows[2][ps:ps+3]==b'\0\0\1' and int.from_bytes(rows[2][ps+4:ps+6],'big')==193

def changed(i,j,mask):
    v=bytearray(full);v[188*i+j]^=mask;return bytes(v)
variants={'Valid':full,'Crc':changed(0,12,1),'Continuity':changed(3,3,1),'Scramble':changed(1,3,128),'Tei':changed(0,1,128),'Marker':changed(2,ps+9,1),'Discontinuity':changed(2,5,128),'PcrReserved':changed(2,10,2),'Overrun':b''.join(rows[:3]+[packet(257,5,b'x'*31)]+rows[4:]),'PatVersion':b''.join(rows[:8]+[psi(0,0,pat(1))]+rows[9:]),'PmtVersion':b''.join(rows[:9]+[psi(256,1,pmt(1))]+rows[10:])}
for n,b in variants.items(): assert len(b)==len(full)
fixture='// Exact developer-generated syntax bytes; opaque ES payloads only.\n'+''.join(f'pub fn {n}()->bytes{{return Crypto.HexDecodeBytes("{b.hex()}");}}\n' for n,b in variants.items())
(p/'TsFixture.wang').write_text(fixture)
receipt=dict(packetCount=len(rows),bytes=len(full),sha256=hashlib.sha256(full).hexdigest(),packetHeaders=record,patCrc=pat()[-4:].hex(),pmtCrc=pmt()[-4:].hex(),videoPts=max33,videoDts=max33-1,pcr=(max33-1)*300+299,finiteVideoBytes=180,finiteAudioBytes=4,unboundedVideoBytes=8,scope='independent synthetic aligned TS metadata; no actual encoded elementary stream')
(p/'ReferenceReceipt.json').write_text(json.dumps(receipt,indent=2)+'\n');print(json.dumps(receipt,sort_keys=True))
