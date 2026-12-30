#!/usr/bin/env python3
# Independent synthetic localhost TLS1.3 and RTMP peer; FFmpeg developer oracle only.
import hashlib,json,socket,ssl,struct,subprocess,sys,threading,tempfile,os
from pathlib import Path
exe=Path(sys.argv[1]).resolve(strict=True);ff=Path(sys.argv[2]).resolve(strict=True)
assert hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[3]
def certs(root):
    # Fresh throwaway synthetic identities; no user trust store or system writes.
    def run(*args):subprocess.run(['/usr/bin/openssl',*args],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10,cwd=root)
    for stem,name in [('ca','Local Domain CA'),('bad','Independent Untrusted CA')]:
        run('req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-pkeyopt','ec_param_enc:named_curve','-nodes','-days','1','-sha256','-subj',f'/CN={name}','-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign,cRLSign','-keyout',f'{stem}.key','-out',f'{stem}.pem')
        run('x509','-in',f'{stem}.pem','-outform','DER','-out',f'{stem}.der')
    (root/'server.ext').write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\n')
    run('req','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-pkeyopt','ec_param_enc:named_curve','-nodes','-subj','/CN=localhost','-keyout','server.key','-out','server.csr')
    run('x509','-req','-in','server.csr','-CA','ca.pem','-CAkey','ca.key','-set_serial','1','-days','1','-sha256','-extfile','server.ext','-out','server.pem')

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
def receive(conn,chunk=128):
 head=exact(conn,12);csid=head[0];assert 2<=csid<=63
 timestamp=int.from_bytes(head[1:4],'big');n=int.from_bytes(head[4:7],'big');kind=head[7];stream=struct.unpack_from('<I',head,8)[0];assert 0<n<=4096
 ext=b''
 if timestamp==0xffffff:ext=exact(conn,4);timestamp=int.from_bytes(ext,'big');assert timestamp>=0xffffff
 data=exact(conn,min(n,chunk))
 while len(data)<n:
  assert exact(conn,1)==bytes([192+csid]);assert exact(conn,len(ext))==ext
  data+=exact(conn,min(chunk,n-len(data)))
 return csid,kind,stream,timestamp,data
k=lambda s:struct.pack('>H',len(s))+s.encode();t=lambda s:b'\x02'+k(s);n=lambda x:b'\x00'+struct.pack('>d',x);o=lambda *pairs:b'\x03'+b''.join(k(key)+value for key,value in pairs)+b'\x00\x00\x09';null=b'\x05'
status=lambda code:o(('level',t('status')),('code',t(code)),('description',t('synthetic peer')))
def observe_empty(conn):
 try:assert conn.recv(1)==b''
 except ssl.SSLError:pass
rows=[]
with tempfile.TemporaryDirectory(prefix='wang-rtmps-peer.') as td:
 root=Path(td);certs(root)
 for mode in ('publish','unnegotiated','bad-ca','bad-name','bad-echo'):
  ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.minimum_version=ssl.TLSVersion.TLSv1_3;ctx.maximum_version=ssl.TLSVersion.TLSv1_3;ctx.load_cert_chain(root/'server.pem',root/'server.key')
  errors=[];receipt={};packets=[]
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
   listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(5);port=listener.getsockname()[1];endpoint='127.0.0.1:'+str(port)
   def peer():
    raw=None;conn=None
    try:
     raw,_=listener.accept();raw.settimeout(8)
     try:conn=ctx.wrap_socket(raw,server_side=True,suppress_ragged_eofs=False)
     except ssl.SSLError:
      assert mode in ('bad-ca','bad-name');receipt.update(tlsApplicationBytes=0,media=False);return
     if mode in ('bad-ca','bad-name'):
      observe_empty(conn);receipt.update(tlsApplicationBytes=0,media=False);return
     assert conn.version()=='TLSv1.3' and conn.selected_alpn_protocol() is None
     hello=exact(conn,1537);random=bytes((i*17+3)%256 for i in range(1528));server=bytes((i*31+9)%256 for i in range(1528));assert hello==b'\x03'+struct.pack('>II',123,0)+random
     echo=random if mode!='bad-echo' else bytes([random[0]^1])+random[1:]
     fragmented(conn,b'\x03'+struct.pack('>II',456,0)+server+struct.pack('>II',123,777)+echo)
     if mode=='bad-echo':observe_empty(conn);receipt.update(tlsApplicationBytes=1537,media=False);return
     assert exact(conn,1536)==struct.pack('>II',456,789)+server
     received=[0]
     def take():
      row=receive(conn);received[0]+=len(wire(*row[:4],128,row[4]));return row
     connect=t('connect')+n(1)+o(('app',t('live')),('tcUrl',t(f'rtmps://localhost:{port}/live')),('objectEncoding',n(0)),('videoFourCcInfoMap',o(('vp08',n(2)))))
     assert take()==(3,20,0,0,connect)
     fragmented(conn,wire(2,1,0,0,128,struct.pack('>I',64)))
     fragmented(conn,wire(2,6,0,0,64,struct.pack('>IB',8192,0)));assert take()==(2,5,0,0,struct.pack('>I',8192))
     fragmented(conn,wire(2,5,0,0,64,struct.pack('>I',10000)))
     flags=5 if mode=='publish' else 2
     result=t('_result')+n(1)+o(('videoFourCcInfoMap',o(('vp08',n(flags)))))+status('NetConnection.Connect.Success')
     fragmented(conn,wire(3,20,0,0,64,result))
     if mode=='unnegotiated':observe_empty(conn);receipt.update(media=False,negotiated=False,wireBytes=received[0]);return
     assert take()==(3,20,0,0,t('createStream')+n(2)+null)
     fragmented(conn,wire(3,20,0,0,64,t('_result')+n(2)+null+n(1)))
     assert take()==(3,20,1,0,t('publish')+n(0)+null+t('camera')+t('live'))
     fragmented(conn,wire(2,4,0,0,64,struct.pack('>HI',0,1)))
     fragmented(conn,wire(2,4,0,0,64,struct.pack('>HI',6,0x12345678)));assert take()==(2,4,0,0,struct.pack('>HI',7,0x12345678))
     fragmented(conn,wire(3,20,1,0,64,t('onStatus')+n(0)+null+status('NetStream.Publish.Start')))
     assert take()==(6,9,1,0,bytes.fromhex('90767030380000820606060000'))
     fragmented(conn,wire(2,3,0,0,64,struct.pack('>I',received[0])))
     csid,kind,stream,ts,data=take();assert (csid,kind,stream,ts)==(6,9,1,0) and data[:5]==b'\x91vp08' and len(data)==396
     packet=data[5:];assert sha(packet)=='395764f3c49390c41c21b4f09debeb3dfe126e273b32762a5c52f6a60d6cf952';packets.append(packet)
     ack=received[0];fragmented(conn,wire(2,3,0,0,64,struct.pack('>I',ack)))
     assert take()==(6,9,1,33,b'\x92vp08');plain=conn.unwrap();conn=None;plain.close()
     receipt.update(media=True,packetSha256=sha(packet),packetBytes=len(packet),peerAckBytes=ack,wireBytes=received[0],closeNotify=True)
    except BaseException as e:errors.append(repr(e))
    finally:
     if conn is not None:conn.close()
     if raw is not None:raw.close()
   thread=threading.Thread(target=peer,daemon=True);thread.start();ca=root/('bad.der' if mode=='bad-ca' else 'ca.der')
   r=subprocess.run([str(exe),endpoint,mode,ca.read_bytes().hex()],capture_output=True,timeout=15,env={'PATH':'/usr/bin:/bin','HOME':str(root)});thread.join(8);assert not thread.is_alive() and not errors,(mode,errors)
   expected=b'rtmps-local-publish-vp8-ok\n' if mode=='publish' else (mode+'-ok\n').encode();assert r.returncode==0 and r.stdout==expected and not r.stderr,(mode,r.returncode,r.stdout,r.stderr)
   if packets:
    packet=packets[0];ivf=struct.pack('<4sHH4sHHIIII',b'DKIF',0,32,b'VP80',16,16,30000,1001,1,0)+struct.pack('<IQ',len(packet),0)+packet
    f=root/'packet.ivf';f.write_bytes(ivf);d=subprocess.run([str(ff),'-v','error','-nostdin','-f','ivf','-i',str(f),'-pix_fmt','yuv420p','-f','rawvideo','-'],capture_output=True,cwd=root,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':str(root)});assert d.returncode==0 and len(d.stdout)==384 and not d.stderr and sha(d.stdout)=='9a28ebe5322a0d00b8da23457bd9136f6e9bed918a11bfb40f72f099d8647e1a'
    receipt.update(decodedBytes=len(d.stdout),decodedSha256=sha(d.stdout))
   rows.append({'mode':mode,**receipt})
print(json.dumps({'scope':'native TLS1.3 raw verified localhost RTMPS serial VP8 publish and authenticated close, no external broadcast','cases':rows,'externalRuntime':False},separators=(',',':')))
