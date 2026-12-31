from pathlib import Path
import hashlib,struct,json,argparse
ap=argparse.ArgumentParser();ap.add_argument('--zero',type=Path,required=True);ap.add_argument('--trim30',type=Path,required=True);ap.add_argument('--trim32',type=Path,required=True);ap.add_argument('--external',type=Path,required=True);ap.add_argument('--output',type=Path,required=True);args=ap.parse_args();d=args.output;d.mkdir(parents=True,exist_ok=False)
h=lambda b:hashlib.sha256(b).hexdigest()
external=args.external
raws=[('Zero',args.zero,'7e0873a68f30ef3a1fe4da7d6cffad3591eedfee797993a8997c031db940a844'),('T30',args.trim30,'de678c0769cbe44a70cffb47e4b9fe388624f7ec476557156e82406e7c126d56'),('T32',args.trim32,'9e92b7f57708cfc1e3bd666a5e1f2b6ce66eece38a6199698e44815b51829fb0')]
def u32(b,a):return struct.unpack_from('>I',b,a)[0]
def children(b,start,end):
    out=[]
    while start<end:
        n,t=struct.unpack_from('>I4s',b,start);assert n>=8 and start+n<=end
        out.append((t.decode(),start,start+n));start+=n
    assert start==end
    return out
def child(b,a,t):
    out=[x for x in children(b,a[1]+8,a[2]) if x[0]==t];assert len(out)==1;return out[0]
def fn(name,data):return f'pub fn {name}()->bytes{{return Crypto.HexDecodeBytes("{data.hex()}");}}\n'
text='// Exact own diagnostic media and independent struct sample-table oracle.\n';evidence={}
for name,p,pin in raws:
    b=p.read_bytes();assert h(b)==pin
    ft,mo,mdat=children(b,0,len(b));assert [x[0] for x in (ft,mo,mdat)]==['ftyp','moov','mdat']
    mv,video,audio=children(b,mo[1]+8,mo[2]);assert [x[0] for x in (mv,video,audio)]==['mvhd','trak','trak'];duration=u32(b,mv[1]+24)
    configs=[];tables=[];rows=[];digests=[];mut={};cursor=mdat[1]+8
    for ti,track in enumerate((video,audio)):
        md=child(b,track,'mdia');mh=child(b,md,'mdhd');st=child(b,child(b,md,'minf'),'stbl');sd,ts,sc,sz,co=children(b,st[1]+8,st[2]);assert [x[0] for x in (sd,ts,sc,sz,co)]==['stsd','stts','stsc','stsz','stco']
        entry=sd[1]+16
        if ti==0:
            cfg=entry+94;cfgend=sd[2];priming=0
            mut['videoConfig']=cfg;mut['videoStsz']=sz[1]+20;mut['videoStco']=co[1]+16;mut['videoStts']=ts[1]+20;mut['videoUnknown']=sc[1]+4
        else:
            cfg=entry+70;cfgend=cfg+2;edit=[i for i in children(b,track[1]+8,track[2]) if i[0]=='edts'];priming=0
            if edit:
                el=child(b,edit[0],'elst');priming=u32(b,el[1]+20);mut['audioEdit']=el[1]+20
            mut['audioStco']=co[1]+16;mut['audioStsz']=sz[1]+20;mut['audioStts']=ts[1]+20
            if u32(b,ts[1]+12)==2:mut['audioTail']=ts[1]+28
        configs.append(b[cfg:cfgend]);count=u32(b,sz[1]+16);assert u32(b,co[1]+16)==cursor and count==u32(b,sc[1]+20)
        ds=[]
        for i in range(u32(b,ts[1]+12)):
            n,dt=struct.unpack_from('>II',b,ts[1]+16+i*8);ds.extend([dt]*n)
        assert len(ds)==count and sum(ds)==u32(b,mh[1]+24);clock=0
        for i,dt in enumerate(ds):
            n=u32(b,sz[1]+20+i*4);assert n>0 and cursor+n<=mdat[2];payload=b[cursor:cursor+n]
            if ti==0 and i==0:
                q=0
                while q<len(payload):
                    length=u32(payload,q);assert length>0 and q+4+length<=len(payload)
                    if payload[q+4]&31==5:mut['firstIdr']=cursor+q+4;break
                    q+=4+length
                assert 'firstIdr' in mut
            rows.append(struct.pack('>IIIII',cursor,n,clock,clock-priming+1024,dt));digests.append(hashlib.sha256(payload).digest());cursor+=n;clock+=dt
        tables.append(dict(count=count,delta=ds[0],final=ds[-1],priming=priming,media=clock))
    assert cursor==len(b);row=b''.join(rows);hashes=b''.join(digests)
    text+=fn(name,b)+fn(name+'Rows',row)+fn(name+'Hashes',hashes)+fn(name+'Config',configs[0])+fn(name+'Asc',configs[1])
    evidence[name]={'sha256':pin,'bytes':len(b),'mdatOffset':mdat[1]+8,'duration':duration,'tracks':tables,'rowsSha256':h(row),'hashesSha256':h(hashes),'configSha256':h(configs[0]),'ascSha256':h(configs[1]),'mutations':mut}
ex=external.read_bytes();assert len(ex)==4107 and h(ex)=="c19f5ec337ea5ebef04979c372c1a9f123f1171c57584cd03b589d44ffe5865a"
text+=fn('External',ex);evidence['External']={'sha256':h(ex),'bytes':len(ex),'top':[v[0] for v in children(ex,0,len(ex))]}
(d/'ClassicInspectFixture.wang').write_text(text);(d/'Oracle.json').write_text(json.dumps(evidence,sort_keys=True,indent=2)+'\n')
print(json.dumps(evidence,sort_keys=True))
