#!/usr/bin/env python3
# Developer-only independent localhost simple RTMP wire peer. No publish.
import hashlib,json,socket,struct,subprocess,sys,threading,time
from pathlib import Path
exe=Path(sys.argv[1]).resolve(strict=True)
def exact(conn,n):
    out=bytearray()
    while len(out)<n:
        b=conn.recv(n-len(out));assert b;out.extend(b)
    return bytes(out)
def fragmented(conn,data):
    for at in range(0,len(data),113):conn.sendall(data[at:at+113])
rows=[]
for mode in ('ok','bad-echo'):
    errors=[];receipt={}
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(5)
        endpoint='127.0.0.1:'+str(listener.getsockname()[1])
        def peer():
            try:
                with listener.accept()[0] as conn:
                    conn.settimeout(5);hello=exact(conn,1537)
                    random=bytes((i*17+3)%256 for i in range(1528));server=bytes((i*31+9)%256 for i in range(1528))
                    assert hello==b'\x03'+struct.pack('>II',123,0)+random
                    echo=bytearray(random)
                    if mode=='bad-echo':echo[100]^=1
                    fragmented(conn,b'\x03'+struct.pack('>II',456,0)+server+struct.pack('>II',123,777)+echo)
                    if mode=='bad-echo':assert conn.recv(1)==b'';receipt['peerObservedClose']=True;return
                    assert exact(conn,1536)==struct.pack('>II',456,789)+server
                    payload=bytes((i*7+11)%256 for i in range(137));ext=struct.pack('>I',16777217)
                    wire=b'\x05\xff\xff\xff'+len(payload).to_bytes(3,'big')+b'\x12'+struct.pack('<I',1)+ext+payload[:128]+b'\xc5'+ext+payload[128:]
                    assert len(wire)==158 and exact(conn,len(wire))==wire
                    fragmented(conn,wire);assert conn.recv(1)==b'';receipt.update({'wireSha256':hashlib.sha256(wire).hexdigest(),'payloadSha256':hashlib.sha256(payload).hexdigest(),'peerObservedClose':True})
            except BaseException as e:errors.append(repr(e))
        t=threading.Thread(target=peer,daemon=True);t.start()
        r=subprocess.run([str(exe),endpoint,mode],capture_output=True,timeout=8,env={'PATH':'/usr/bin:/bin','HOME':'/tmp'})
        t.join(6);assert not t.is_alive() and not errors,errors
        expected=b'rtmp-handshake-chunk-ok\n' if mode=='ok' else b'bad-echo refused\n'
        assert r.returncode==0 and r.stdout==expected and not r.stderr,(r.returncode,r.stdout,r.stderr)
        rows.append({'mode':mode,'output':r.stdout.decode().strip(),**receipt})
print(json.dumps({'scope':'real localhost simple RTMP handshake and single serial message, not AMF publish or TLS','cases':rows,'externalRuntime':False},separators=(',',':')))
