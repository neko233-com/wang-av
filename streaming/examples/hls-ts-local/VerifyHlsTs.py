#!/usr/bin/env python3
"""Maintainer-only exact independent HLS TS syntax/span oracle and literal HTTP peer.
No media generation, user content, external service or external codec runtime.
"""
from pathlib import Path
import argparse,hashlib,json,os,re,socket,subprocess,threading,time
if not __debug__:raise SystemExit('assertions must remain enabled')
ap=argparse.ArgumentParser();ap.add_argument('--repo-root',required=True,type=Path);ap.add_argument('--exe',required=True,type=Path);ap.add_argument('--output',required=True,type=Path);args=ap.parse_args();repo=args.repo_root.resolve(strict=True);exe=args.exe.resolve(strict=True);d=args.output.resolve();sha=lambda b:hashlib.sha256(b).hexdigest()
def fixture(rel,source_sha,raw_sha,fn):
    b=(repo/rel).read_bytes();assert sha(b)==source_sha
    m=re.search(rb'pub fn '+fn.encode()+rb'\(\)->bytes\{return Crypto.HexDecodeBytes\("([0-9a-f]+)"\);\}',b);assert m
    raw=bytes.fromhex(m.group(1).decode());assert sha(raw)==raw_sha and len(raw)%188==0;return raw
first=fixture('examples/installed-v0100/RealTsFixture.wang','9401b3794bda18522015ff8e9672a828e30ac571cc32cf0c3af5a6f9100a3381','dd606a3fbf05906abbd8b212d27928f669ddb714452afae2d14fbb3e4bb281eb','RealTs')
second=fixture('tests/MpegTsSpanFixture.wang','d3e6564c4358ff835e2a8c3d7a333d50d78d63cae93ea83ae9af5e0720b56010','b2650a6be6e6e37f76c96664fc23c482c750527670dc4b4e179d8c26cbea798e','WithEmptyStart')
assert len(first)==1880 and len(second)==2632;asset=first+second
# Independent bitwise walk only over known declared fixture PIDs; no reuse
# of the Wang parser and no claim of generic TS schema/codec decoding.
def ticks(x):assert len(x)==5 and all(x[i]&1 for i in (0,2,4));return ((x[0]>>1)&7)<<30|x[1]<<22|(x[2]>>1)<<15|x[3]<<7|x[4]>>1
def spans(raw,pids):
    pos={};remaining={};data=[];rows=[]
    for i in range(0,len(raw),188):
        b=raw[i:i+188];assert b[0]==0x47;pid=((b[1]&31)<<8)|b[2];start=bool(b[1]&64);af=(b[3]>>4)&3
        if pid not in pids or not af&1:continue
        a=4 if af==1 else 5+b[4];pts=dts=pcr=-1
        if af&2 and b[4]>0 and b[5]&16:
            t=int.from_bytes(b[6:12],'big');pcr=(t>>15)*300+(t&511)
        if start:
            assert b[a:a+3]==b'\0\0\1';plen=int.from_bytes(b[a+4:a+6],'big');flags=b[a+7]>>6;h=b[a+8]
            if flags>=2:pts=ticks(b[a+9:a+14])
            if flags==3:dts=ticks(b[a+14:a+19])
            remaining[pid]=-1 if plen==0 else plen-3-h;pos[pid]=0;a+=9+h
        q=b[a:];at=pos[pid];pos[pid]+=len(q)
        if remaining[pid]>=0:remaining[pid]-=len(q);assert remaining[pid]>=0
        row=(i//188,pid,at,pts,dts,pcr,remaining[pid],len(q),sha(q));rows.append(row);data.append(q)
    return rows,b''.join(data)
a,ad=spans(first,{256});b,bd=spans(second,{257,258});assert len(a)==4 and len(ad)==539 and sha(ad)=='8a8e595747111a12047e1e60f646760b4e88018b026ed66af0567e78f94100ac';assert len(b)==7 and len(bd)==196 and [r[7] for r in b]==[150,30,4,3,5,0,4]
assert [(r[0],r[2],r[3],r[4],r[5],r[7]) for r in a]==[(3,0,180000,135000,40500000,157),(4,157,-1,-1,-1,102),(8,0,225000,180000,54000000,157),(9,157,-1,-1,-1,123)]
playlist=b'#EXTM3U\n#EXT-X-VERSION:6\n#EXT-X-TARGETDURATION:3\n#EXT-X-MEDIA-SEQUENCE:42\n#EXT-X-DISCONTINUITY-SEQUENCE:3\n#EXTINF:1.25,\n#EXT-X-BYTERANGE:1880@0\nasset.ts\n#EXT-X-DISCONTINUITY\n#EXTINF:2.75,\n#EXT-X-BYTERANGE:2632\nasset.ts\n#EXT-X-ENDLIST\n'
if os.getloadavg()[0]>=5:raise SystemExit('load cap')
d.mkdir(mode=0o700);(d/'home').mkdir();cases=[]
for mode in ('full','bad-range','truncate'):
    if os.getloadavg()[0]>=5:raise SystemExit('load cap')
    planned=[('playlist',None),('first',(0,1879))]
    if mode!='full':planned.append(('first',(0,1879)))
    planned.append(('second',(1880,4511)));requests=[];errors=[]
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(8);endpoint=f'127.0.0.1:{listener.getsockname()[1]}'
        def peer():
            try:
                for i,(kind,extent) in enumerate(planned):
                    with listener.accept()[0] as conn:
                        conn.settimeout(4);request=b''
                        while not request.endswith(b'\r\n\r\n'):
                            q=conn.recv(256);assert q;request+=q;assert len(request)<4096
                        lines=request.decode('ascii').split('\r\n');assert lines[0]==('GET /media/index.m3u8 HTTP/1.1' if kind=='playlist' else 'GET /media/asset.ts HTTP/1.1')
                        fields={}
                        for line in lines[1:]:
                            if line:k,v=line.split(':',1);assert k.lower() not in fields;fields[k.lower()]=v.strip().lower()
                        assert fields['host']==endpoint and fields['connection']=='close' and fields['accept-encoding']=='identity'
                        if extent is None:assert 'range' not in fields
                        else:assert fields['range']==f'bytes={extent[0]}-{extent[1]}'
                        record={'kind':kind,'requestSha256':sha(request),'range':extent};requests.append(record)
                        if kind=='playlist':payload=playlist;status='200 OK';range_header=''
                        else:
                            x,z=extent;payload=asset[x:z+1];status='206 Partial Content';wrong=mode=='bad-range' and i==1
                            range_header=f'Content-Range: bytes {x+int(wrong)}-{z+int(wrong)}/{len(asset)}\r\n'
                        head=f'HTTP/1.1 {status}\r\nContent-Length: {len(payload)}\r\n{range_header}Connection: close\r\n\r\n'.encode()
                        for j in range(0,len(head),13):conn.sendall(head[j:j+13]);time.sleep(.001)
                        if mode=='bad-range' and i==1:
                            assert conn.recv(1)==b'';record['rejectedBeforeBody']=True;continue
                        if mode=='truncate' and i==1:payload=payload[:1000]
                        for j in range(0,len(payload),17):conn.sendall(payload[j:j+17])
                        record['bodyBytes']=len(payload);record['bodySha256']=sha(payload);conn.shutdown(socket.SHUT_WR)
            except BaseException as ex:errors.append(repr(ex))
        t=threading.Thread(target=peer,daemon=True);t.start()
        q=subprocess.run([str(exe),endpoint,mode],cwd=d,env={'PATH':'/usr/bin:/bin','HOME':str(d/'home'),'CWANG':'0'},capture_output=True,timeout=15)
        (d/(mode+'.out')).write_bytes(q.stdout);(d/(mode+'.err')).write_bytes(q.stderr);t.join(10);assert not t.is_alive() and not errors,(mode,errors,q.stdout[:4000],q.stderr[:1000]);assert q.returncode==0 and not q.stderr and len(q.stdout)<=4096
    lines=[]
    if mode=='bad-range':lines.append('retry InvalidContentRange 0')
    if mode=='truncate':lines.append('retry TruncatedResponse 2')
    fmt=lambda r:''.join(','.join(map(str,x))+';' for x in r)
    lines.extend([f'segment 42 {1 if mode=="full" else 2} 10 4 539 '+fmt(a),'segment 43 1 14 7 196 '+fmt(b),'complete 44 4000100']);assert q.stdout.decode().splitlines()==lines,(mode,q.stdout,lines)
    assert len(requests)==len(planned);cases.append(dict(mode=mode,requests=requests,output=lines,stdoutSha256=sha(q.stdout),stderrSha256=sha(q.stderr)))
receipt=dict(scope='developer-only literal local HTTP exact ranges, one genuine synthetic MPEG2 TS and one independent opaque syntax TS body; provisional spans, bad range/truncate no Ack then exact caller retry, no codec/general TS/HLS/runtime external claim',firstSha256=sha(first),secondSha256=sha(second),assetSha256=sha(asset),playlistSha256=sha(playlist),firstRows=a,secondRows=b,cases=cases);(d/'Receipt.json').write_text(json.dumps(receipt,sort_keys=True,indent=2)+'\n');print(json.dumps(receipt,sort_keys=True))
