#!/usr/bin/env python3
"""Developer-only independent synthetic fMP4 source/packet oracle and literal HTTP peer."""
from pathlib import Path
import hashlib, json, os, re, socket, struct, subprocess, sys, tempfile, threading, time
if not __debug__: raise SystemExit("assertions must remain enabled")
ff=Path(sys.argv[1]).resolve(strict=True); exe=Path(sys.argv[2]).resolve(strict=True)
sha=lambda b:hashlib.sha256(b).hexdigest()
assert sha(ff.read_bytes())=='591260c945d0eef150e3bf82b0ef988bd36a9cecc18ff05d6679617159f0a95e'
with tempfile.TemporaryDirectory(prefix='hls-fmp4-independent-') as td:
    p=Path(td); mp4=p/'fixture.mp4'; elementary=p/'elementary.bin'
    def oracle(args):
        r=subprocess.run([str(ff),*args],cwd=p,env={'PATH':'/usr/bin:/bin','HOME':td},capture_output=True,timeout=10);assert r.returncode==0,(r.returncode,r.stderr[:3000]);return r
    oracle(['-v','error','-nostdin','-f','lavfi','-i','testsrc2=size=16x16:rate=2','-frames:v','2','-c:v','mpeg4','-bf','0','-g','2','-movflags','empty_moov+default_base_moof+frag_keyframe','-f','mp4',str(mp4)])
    asset=mp4.read_bytes();assert len(asset)==1564 and sha(asset)=='17127441546babba7bc4743eb7c4d1711cc81f74e07e942d5d6211eb92167812'
    def boxes(data,start,end):
        at=start; rows=[]
        while at<end:
            assert end-at>=8;n,typ=struct.unpack_from('>I4s',data,at);assert 8<=n<=end-at;rows.append((typ,at,n));at+=n
        assert at==end;return rows
    outer=boxes(asset,0,len(asset));assert [x[0] for x in outer]==[b'ftyp',b'moov',b'moof',b'mdat',b'mfra']
    assert outer[2][1]==839 and outer[2][2]==112 and outer[3][1]==951 and outer[3][2]==546
    init=asset[:839];fragment=asset[839:1497];assert len(fragment)==658 and sha(fragment)=='f0ed803f10e0baff0ee79fd20615511e8e1358825aa9babda89112635f371730'
    moov=outer[1];tracks=[r for r in boxes(asset,moov[1]+8,moov[1]+moov[2]) if r[0]==b'trak'];assert len(tracks)==1
    track=tracks[0];mdia=[r for r in boxes(asset,track[1]+8,track[1]+track[2]) if r[0]==b'mdia'];assert len(mdia)==1
    m=mdia[0];mdhd=[r for r in boxes(asset,m[1]+8,m[1]+m[2]) if r[0]==b'mdhd'];assert len(mdhd)==1
    m=mdhd[0];assert asset[m[1]+8]==0 and struct.unpack_from('>I',asset,m[1]+20)[0]==16384
    oracle(['-v','error','-nostdin','-i',str(mp4),'-map','0:v:0','-c:v','copy','-f','data',str(elementary)])
    diag=oracle(['-v','info','-nostdin','-debug_ts','-dump','-i',str(mp4),'-map','0:v:0','-c:v','copy','-f','null','-']).stderr.decode()
    sizes=list(map(int,re.findall(r'^\s+size=(\d+)\s*$',diag,re.M)));ticks=[tuple(map(int,x)) for x in re.findall(r'demuxer -> .*?pkt_pts:(\d+) .*?pkt_dts:(\d+) .*?duration:(\d+)',diag)]
    payload=elementary.read_bytes();assert sizes==[321,217] and ticks==[(0,0,8192),(8192,8192,8192)] and sha(payload)=='3de7d1999a8b6a570a8b107fe5b4f14e8c8c9613579418eb9c1e906e67e72153'
    assert fragment[120:]==payload and sum(x[2] for x in ticks)==16384
    expected_samples=f"120,0,0,8192,321,{sha(payload[:321])};441,8192,8192,8192,217,{sha(payload[321:])};"
    playlist=b'#EXTM3U\n#EXT-X-VERSION:6\n#EXT-X-TARGETDURATION:1\n#EXT-X-MEDIA-SEQUENCE:42\n#EXT-X-MAP:URI="asset.mp4",BYTERANGE="839@0"\n#EXTINF:1,\n#EXT-X-BYTERANGE:658@839\nasset.mp4\n#EXT-X-ENDLIST\n'
    cases=[]
    for mode in ('full','bad-range','truncate'):
        requests=[]; errors=[]; planned=[('playlist',None),('map',(0,838)),('media',(839,1496))]
        if mode!='full':planned += [('map',(0,838)),('media',(839,1496))]
        with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
            listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(8)
            endpoint=f'127.0.0.1:{listener.getsockname()[1]}'
            def peer():
                try:
                    for idx,(kind,extent) in enumerate(planned):
                        with listener.accept()[0] as conn:
                            conn.settimeout(4);request=b''
                            while not request.endswith(b'\r\n\r\n'):
                                b=conn.recv(256);assert b;request+=b;assert len(request)<4096
                            lines=request.decode('ascii').split('\r\n');assert lines[0]==('GET /media/index.m3u8 HTTP/1.1' if kind=='playlist' else 'GET /media/asset.mp4 HTTP/1.1')
                            fields={}
                            for line in lines[1:]:
                                if line:k,v=line.split(':',1);assert k.lower() not in fields;fields[k.lower()]=v.strip().lower()
                            assert fields['host']==endpoint and fields['connection']=='close' and fields['accept-encoding']=='identity'
                            if extent is None:assert 'range' not in fields
                            else:assert fields['range']==f'bytes={extent[0]}-{extent[1]}'
                            record={'kind':kind,'requestSha256':sha(request),'range':extent};requests.append(record)
                            if kind=='playlist':payload_bytes=playlist;status='200 OK';range_header=''
                            else:
                                a,z=extent;payload_bytes=asset[a:z+1];status='206 Partial Content';wrong=mode=='bad-range' and idx==2
                                range_header=f'Content-Range: bytes {a+int(wrong)}-{z+int(wrong)}/{len(asset)}\r\n'
                            head=f'HTTP/1.1 {status}\r\nContent-Length: {len(payload_bytes)}\r\n{range_header}Connection: close\r\n\r\n'.encode()
                            for j in range(0,len(head),13):conn.sendall(head[j:j+13]);time.sleep(.001)
                            if mode=='bad-range' and idx==2:
                                assert conn.recv(1)==b'';record['rejectedBeforeBody']=True;continue
                            if mode=='truncate' and idx==2:payload_bytes=payload_bytes[:451] # one sample + partial second, no commit
                            for j in range(0,len(payload_bytes),17):conn.sendall(payload_bytes[j:j+17])
                            record['bodyBytes']=len(payload_bytes);record['bodySha256']=sha(payload_bytes)
                            conn.shutdown(socket.SHUT_WR)
                except BaseException as ex:errors.append(repr(ex))
            t=threading.Thread(target=peer);t.start()
            r=subprocess.run([str(exe),endpoint,mode],cwd=p,env={'PATH':'/usr/bin:/bin','HOME':td},capture_output=True,timeout=12)
            t.join(10);assert not t.is_alive() and not errors,(mode,errors,r.stdout[:2000],r.stderr[:2000]);assert r.returncode==0 and not r.stderr and len(r.stdout)<=1024
        expected=[]
        if mode!='full':expected.append('retry '+('InvalidContentRange' if mode=='bad-range' else 'TruncatedResponse'))
        expected+=['map '+sha(init),'samples '+expected_samples,'complete 43 1000000']
        assert r.stdout.decode().splitlines()==expected,(mode,r.stdout,expected)
        assert len(requests)==len(planned);cases.append({'mode':mode,'requests':requests,'output':expected})
    print(json.dumps({'scope':'developer-only local HLS metadata cursor + exact HTTP ranges and single-track finite fMP4 sample extraction; opaque MPEG-4 Part2 elementary payload; no codec decode/RFC media compliance/DRM/device/external runtime claim','assetSha256':sha(asset),'mapSha256':sha(init),'fragmentSha256':sha(fragment),'sampleStreamSha256':sha(payload),'trackTimescale':16384,'durationUs':1000000,'cases':cases},sort_keys=True,separators=(',',':')))
