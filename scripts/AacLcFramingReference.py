#!/usr/bin/env python3
"""Independent synthetic AAC framing bits only, opaque nonmusical payloads."""
import json,hashlib
sha=lambda x:hashlib.sha256(x).hexdigest()
def asc(index,channels):return ((2<<11)|(index<<7)|(channels<<3)).to_bytes(2,'big')
def header(index,channels,size,profile=1,mid=0,layer=0,crc_absent=1,blocks=0):
    assert 0<=size<8192
    fields=((0xfff,12),(mid,1),(layer,2),(crc_absent,1),(profile,2),(index,4),(0,1),(channels,3),(0,1),(0,1),(0,1),(0,1),(size,13),(0x7ff,11),(blocks,2))
    x=0;n=0
    for v,width in fields:assert 0<=v<1<<width;x=(x<<width)|v;n+=width
    assert n==56
    return x.to_bytes(7,'big')
def main():
    cases=[]
    for index,rate in ((3,48000),(4,44100)):
        for ch in (1,2):
            p1=bytes([0,index,ch,255]);p2=bytes([0xaa,0x55,ch]);f1=header(index,ch,7+len(p1))+p1;f2=header(index,ch,7+len(p2))+p2
            cases.append(dict(index=index,rate=rate,channels=ch,config=asc(index,ch).hex(),wire=(f1+f2).hex(),payloads=[p1.hex(),p2.hex()],frameBytes=[len(f1),len(f2)],sampleStarts=[0,1024]))
    bad=[]
    for name,kw in [('mpeg2',dict(mid=1)),('layer',dict(layer=1)),('crc',dict(crc_absent=0)),('main',dict(profile=0)),('rate',dict(index=4)),('reserved',dict(index=15)),('pce',dict(channels=0)),('channel',dict(channels=2)),('blocks',dict(blocks=1)),('empty',dict(size=7)),('cap',dict(size=11))]:
        args=dict(index=3,channels=1,size=8);args.update(kw);bad.append(dict(name=name,header=header(**args).hex(),error='FrameExtent' if name in ('empty','cap') else 'HeaderProfile'))
    bad.append(dict(name='sync',header=(bytes([0])+header(3,1,8)[1:]).hex(),error='HeaderProfile'))
    maxh=header(3,1,8191);maxp=bytes(8184)
    # Legacy escaped AOT34 and explicit 48k indexed independently.
    def bits(fields):
        x=0;n=0
        for v,w in fields:x=(x<<w)|v;n+=w
        pad=(-n)%8;return (x<<pad).to_bytes((n+pad)//8,'big')
    legacy=[dict(hex=bits([(31,5),(2,6),(3,4),(2,4)]).hex(),objectType=34,rate=48000,channels=2),dict(hex=bits([(2,5),(15,4),(48000,24),(1,4)]).hex(),objectType=2,rate=48000,channels=1)]
    print(json.dumps(dict(cases=cases,invalid=bad,maxFrame=dict(header=maxh.hex(),payloadSha256=sha(maxp),frameBytes=8191),legacy=legacy),sort_keys=True,indent=2))
if __name__=='__main__':main()
