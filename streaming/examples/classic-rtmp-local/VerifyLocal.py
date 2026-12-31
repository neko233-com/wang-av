#!/usr/bin/env python3
"""Independent literal-local classic RTMP receiver; pure diagnostic bodies only."""
import hashlib,json,socket,struct,subprocess,sys,threading,tempfile
from pathlib import Path
if not __debug__:raise SystemExit("assertions required")
exe=Path(sys.argv[1]).resolve(strict=True)
def sha(x):return hashlib.sha256(x).hexdigest()
def exact(conn,n):
    out=bytearray()
    while len(out)<n:
        b=conn.recv(n-len(out));assert b;out.extend(b)
    return bytes(out)
def fragmented(conn,data):
    for at in range(0,len(data),37):conn.sendall(data[at:at+37])
def wire(csid,kind,stream,timestamp,chunk,payload):
    assert 2<=csid<=63 and 0<len(payload)<=4096 and 0<=timestamp<=0xffffffff
    short=min(timestamp,0xffffff);ext=struct.pack('>I',timestamp) if timestamp>=0xffffff else b''
    out=bytes([csid])+short.to_bytes(3,'big')+len(payload).to_bytes(3,'big')+bytes([kind])+struct.pack('<I',stream)+ext+payload[:chunk]
    for pos in range(chunk,len(payload),chunk):out+=bytes([192+csid])+ext+payload[pos:pos+chunk]
    return out
def receive(conn):
    chunk=128;head=exact(conn,12);csid=head[0];assert 2<=csid<=63
    timestamp=int.from_bytes(head[1:4],'big');n=int.from_bytes(head[4:7],'big');kind=head[7];stream=struct.unpack_from('<I',head,8)[0];assert 0<n<=4096
    ext=b''
    if timestamp==0xffffff:ext=exact(conn,4);timestamp=int.from_bytes(ext,'big');assert timestamp>=0xffffff
    data=exact(conn,min(n,chunk));raw=head+ext+data
    while len(data)<n:
        nh=exact(conn,1);nx=exact(conn,len(ext));assert nh==bytes([192+csid]) and nx==ext
        part=exact(conn,min(chunk,n-len(data)));data+=part;raw+=nh+nx+part
    assert raw==wire(csid,kind,stream,timestamp,chunk,data)
    return (csid,kind,stream,timestamp,data),len(raw)
k=lambda s:struct.pack('>H',len(s))+s.encode();t=lambda s:b'\x02'+k(s);n=lambda x:b'\x00'+struct.pack('>d',x);o=lambda *pairs:b'\x03'+b''.join(k(key)+value for key,value in pairs)+b'\x00\x00\x09';null=b'\x05'
status=lambda code:o(('level',t('status')),('code',t(code)),('description',t('synthetic peer')))
# The five exact video bodies are from the already independent original
# synthetic High4.1 FLV vectors. Audio is opaque synthetic nonmusical data
# from the strict AAC framing tests, not decoded or real AAC qualification.
expected=[
 (6,9,0,49,'1c4c486bc66587b44f1fcb50386bff6570ba6a55886dfaaac9a6c72a6fa3f9d9'),
 (4,8,0,4,sha(bytes.fromhex('af001188'))),
 (6,9,0,972,'98bd2c45769b7ff8b455d9dabc6f5269ab2e8cfa28bc656be92c6ecefbb5aa33'),
 (4,8,0,6,sha(bytes.fromhex('af01000301ff'))),
 (4,8,21,5,sha(bytes.fromhex('af01aa5501'))),
 (6,9,33,22,'8815d47e3bee788f1e4ea49407d32df54dcb8cbe7aa23fdfc87c078a2d13b44f'),
 (6,9,67,322,'da9cfca0f23cd9b8d3f25453e7b403e3c65c5c9bb04f76ca02145475ccd33371'),
 (6,9,67,5,'c55aa507882b692cd51a4685cba4cf0f01e99451cf6edbc30facf76a72f00a60')]
rows=[]
for mode in ('publish','cancel'):
    errors=[];receipt={};lines=[]
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(5);endpoint='127.0.0.1:'+str(listener.getsockname()[1])
        def peer():
            try:
                with listener.accept()[0] as conn:
                    conn.settimeout(5);hello=exact(conn,1537);random=bytes((i*17+3)%256 for i in range(1528));server=bytes((i*31+9)%256 for i in range(1528))
                    assert hello==b'\x03'+struct.pack('>II',123,0)+random
                    fragmented(conn,b'\x03'+struct.pack('>II',456,0)+server+struct.pack('>II',123,777)+random)
                    assert exact(conn,1536)==struct.pack('>II',456,789)+server
                    sent=0
                    def take():
                        nonlocal sent
                        m,count=receive(conn);sent+=count;return m,count
                    connect=t('connect')+n(1)+o(('app',t('live')),('tcUrl',t('rtmp://'+endpoint+'/live')),('objectEncoding',n(0)))
                    assert take()[0]==(3,20,0,0,connect)
                    fragmented(conn,wire(2,1,0,0,128,struct.pack('>I',64)))
                    fragmented(conn,wire(2,6,0,0,64,struct.pack('>IB',8192,0)));assert take()[0]==(2,5,0,0,struct.pack('>I',8192))
                    result=t('_result')+n(1)+o()+status('NetConnection.Connect.Success')
                    fragmented(conn,wire(3,20,0,0,64,result));assert take()[0]==(3,20,0,0,t('createStream')+n(2)+null)
                    fragmented(conn,wire(3,20,0,0,64,t('_result')+n(2)+null+n(1)));assert take()[0]==(3,20,1,0,t('publish')+n(0)+null+t('classic')+t('live'))
                    fragmented(conn,wire(2,4,0,0,64,struct.pack('>HI',0,1)))
                    fragmented(conn,wire(2,4,0,0,64,struct.pack('>HI',6,0x12345678)));assert take()[0]==(2,4,0,0,struct.pack('>HI',7,0x12345678))
                    fragmented(conn,wire(3,20,1,0,64,t('onStatus')+n(0)+null+status('NetStream.Publish.Start')))
                    commands=sent
                    if mode=='cancel':
                        assert conn.recv(1)==b'';receipt.update(dict(peerObservedClose=True,commandsWireBytes=commands,media=[],acks=[]));return
                    media=[];acks=[]
                    for csid,kind,ts,size,digest in expected:
                        (actual_csid,actual_kind,stream,timestamp,body),count=take()
                        assert (actual_csid,actual_kind,stream,timestamp,len(body),sha(body))==(csid,kind,1,ts,size,digest)
                        assert sent-(acks[-1] if acks else 0)<=8192 and sent<=0xffffffff
                        fragmented(conn,wire(2,3,0,0,64,struct.pack('>I',sent)))
                        media.append(dict(csid=csid,kind=kind,stream=1,dtsMs=ts,bodyBytes=size,bodySha256=digest,wireBytes=count));acks.append(sent)
                        lines.append(f'body|{kind}|{ts}|{digest}|{sent}')
                    assert conn.recv(1)==b'';receipt.update(dict(peerObservedClose=True,commandsWireBytes=commands,media=media,acks=acks,finalWireBytes=sent))
            except BaseException as e:errors.append(repr(e))
        thread=threading.Thread(target=peer,daemon=True);thread.start()
        with tempfile.TemporaryDirectory(prefix='classic-rtmp-local-') as home:
            r=subprocess.run([str(exe),endpoint,mode],capture_output=True,timeout=8,env={'PATH':'/usr/bin:/bin','HOME':home})
        thread.join(6);assert not thread.is_alive() and not errors,errors
        want='\n'.join(lines+['classic-rtmp-local-ok' if mode=='publish' else 'classic-cancel-before-media-ok'])+'\n'
        assert r.returncode==0 and r.stdout==want.encode() and not r.stderr,(r.returncode,r.stdout,r.stderr)
        rows.append(dict(mode=mode,output=r.stdout.decode().splitlines(),**receipt))
print(json.dumps(dict(scope='actual literal-local native classic opaque body RTMP peer, exact independent command/body and cumulative wire ACK; no codec/TLS/Steam/account/external broadcast',cases=rows),sort_keys=True,indent=2))
