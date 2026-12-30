#!/usr/bin/env python3
"""Developer-only synthetic HTTP peer, no runtime dependency or WAN."""
import hashlib,json,socket,subprocess,sys,threading,time
from pathlib import Path
if len(sys.argv)<2:raise SystemExit('usage: verify-loopback.py ABSOLUTE_BUILT_CONSUMER [PREFIX_ARGS...]')
exe=Path(sys.argv[1]).resolve(strict=True)
assert exe.is_file()
command=[str(exe),*sys.argv[2:]]
body=bytes(range(11));cases=[]
for mode in ('full','range','bad-range','truncated','cancel','deadline','clock-regression','take-deadline'):
    issues=[];records={}
    with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
        listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(8)
        endpoint=f'127.0.0.1:{listener.getsockname()[1]}'
        def peer():
            try:
                with listener.accept()[0] as conn:
                    conn.settimeout(5);request=b''
                    if mode in ('clock-regression','take-deadline'):
                        assert conn.recv(1)==b'';records['peerObservedClose']=True;return
                    while not request.endswith(b'\r\n\r\n'):
                        chunk=conn.recv(512);assert chunk;request+=chunk;assert len(request)<4096
                    head=request.decode('ascii').split('\r\n');assert head[0]=='GET /media/clip.m4s HTTP/1.1',head[0]
                    fields={}
                    for line in head[1:]:
                        if line:
                            key,value=line.split(':',1);key=key.lower();assert key not in fields;fields[key]=value.strip().lower()
                    assert fields['host']==endpoint and fields['connection']=='close' and fields['accept-encoding']=='identity'
                    assert ('range' in fields)==(mode in ('range','bad-range'))
                    if 'range' in fields:assert fields['range']=='bytes=5-8'
                    records['requestSha256']=hashlib.sha256(request).hexdigest()
                    if mode=='deadline':
                        assert conn.recv(1)==b'';records['peerObservedClose']=True;return
                    if mode in ('range','bad-range'):
                        response=b'HTTP/1.1 206 Partial Content\r\nContent-Length: 4\r\nContent-Range: bytes '+(b'5-8/20' if mode=='range' else b'6-9/20')+b'\r\nConnection: close\r\n\r\n';payload=body[5:9]
                    else:
                        response=b'HTTP/1.1 200 OK\r\nContent-Length: 11\r\nConnection: close\r\n\r\n';payload=body
                    # Deliberately separate header boundaries including CRLF.
                    for i in range(0,len(response),7):conn.sendall(response[i:i+7]);time.sleep(.001)
                    if mode=='bad-range':
                        # No payload required; exact mismatched response fails first.
                        assert conn.recv(1)==b'';records['peerObservedClose']=True;return
                    if mode=='cancel':
                        conn.sendall(payload[:3]);assert conn.recv(1)==b'';records['peerObservedClose']=True;return
                    if mode=='truncated':payload=payload[:3]
                    for i in range(0,len(payload),2):conn.sendall(payload[i:i+2]);time.sleep(.002)
                    conn.shutdown(socket.SHUT_WR)
            except BaseException as e:issues.append(repr(e))
        worker=threading.Thread(target=peer);worker.start()
        result=subprocess.run([*command,endpoint,mode],capture_output=True,timeout=10)
        worker.join(8);assert not worker.is_alive() and not issues,(mode,issues,result.returncode,result.stdout[:1024],result.stderr[:1024])
        assert result.returncode==0 and not result.stderr and len(result.stdout)<=1024,(mode,result.returncode,result.stdout,result.stderr)
        output=result.stdout.decode().strip()
        if mode=='full':assert output=='done '+body.hex(),output
        elif mode=='range':assert output=='done '+body[5:9].hex(),output
        elif mode=='bad-range':assert output=='failed InvalidContentRange' and records['peerObservedClose'],output
        elif mode=='truncated':assert output=='failed TruncatedResponse '+body[:3].hex(),output
        elif mode=='cancel':assert output.startswith('cancelled ') and 0<len(bytes.fromhex(output.split()[1]))<=3 and body.startswith(bytes.fromhex(output.split()[1])) and records['peerObservedClose'],output
        elif mode in ('deadline','take-deadline'):assert output=='failed Deadline' and records['peerObservedClose'],output
        else:assert output=='failed ClockRegression' and records['peerObservedClose'],output
        cases.append({'mode':mode,'output':output,**records})
print(json.dumps({'scope':'literal IPv4 loopback HTTP fixed-length media segment transport','cases':cases,'externalRuntime':False},separators=(',',':')))
