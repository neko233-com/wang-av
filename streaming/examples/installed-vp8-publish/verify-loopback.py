#!/usr/bin/env python3
# Independent localhost developer peer. Never broadcast or capture user data.
import hashlib,json,socket,struct,subprocess,sys,threading,tempfile
from pathlib import Path
exe=Path(sys.argv[1]).resolve(strict=True);ff=Path(sys.argv[2]).resolve(strict=True)
assert hashlib.file_digest(ff.open('rb'),'sha256').hexdigest()==sys.argv[3]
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
rows=[]
for mode in ('publish','unnegotiated'):
 errors=[];receipt={};packets=[]
 with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
  listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(5);endpoint='127.0.0.1:'+str(listener.getsockname()[1])
  def peer():
   try:
    with listener.accept()[0] as conn:
     conn.settimeout(5);hello=exact(conn,1537);random=bytes((i*17+3)%256 for i in range(1528));server=bytes((i*31+9)%256 for i in range(1528));assert hello==b'\x03'+struct.pack('>II',123,0)+random
     fragmented(conn,b'\x03'+struct.pack('>II',456,0)+server+struct.pack('>II',123,777)+random);assert exact(conn,1536)==struct.pack('>II',456,789)+server
     sent_total=0;client_total=0;last_ack=0;ack_values=[]
     def send(w):
      nonlocal sent_total
      sent_total+=len(w);fragmented(conn,w)
     def take():
      nonlocal client_total
      m=receive(conn);client_total+=len(wire(*m[:4],128,m[4]));return m
     def ack_due():
      nonlocal last_ack
      if sent_total-last_ack>=128:
       assert take()==(2,3,0,0,struct.pack('>I',sent_total%4294967296))
       last_ack=sent_total;ack_values.append(last_ack)
     connect=t('connect')+n(1)+o(('app',t('live')),('tcUrl',t('rtmp://'+endpoint+'/live')),('objectEncoding',n(0)),('videoFourCcInfoMap',o(('vp08',n(2)))))
     assert take()==(3,20,0,0,connect)
     send(wire(2,1,0,0,128,struct.pack('>I',64)))
     send(wire(2,6,0,0,64,struct.pack('>IB',8192,0)));assert take()==(2,5,0,0,struct.pack('>I',8192))
     send(wire(2,3,0,0,64,struct.pack('>I',client_total)))
     send(wire(2,5,0,0,64,struct.pack('>I',128)));ack_due()
     flags=5 if mode=='publish' else 2
     result=t('_result')+n(1)+o(('videoFourCcInfoMap',o(('vp08',n(flags)))))+status('NetConnection.Connect.Success')
     send(wire(3,20,0,0,64,result))
     if mode=='unnegotiated':assert conn.recv(1)==b'';receipt.update({'peerObservedClose':True,'media':False});return
     assert take()==(3,20,0,0,t('createStream')+n(2)+null);ack_due()
     send(wire(3,20,0,0,64,t('_result')+n(2)+null+n(1)))
     assert take()==(3,20,1,0,t('publish')+n(0)+null+t('camera')+t('live'));ack_due()
     send(wire(2,4,0,0,64,struct.pack('>HI',0,1)));ack_due()
     send(wire(2,4,0,0,64,struct.pack('>HI',6,0x12345678)));assert take()==(2,4,0,0,struct.pack('>HI',7,0x12345678));ack_due()
     send(wire(3,20,1,0,64,t('onStatus')+n(0)+null+status('NetStream.Publish.Start')));ack_due();assert ack_values;receipt.update({'serverReceivedAckValues':ack_values,'peerAckSent':True})
     assert receive(conn)==(6,9,1,0,bytes.fromhex('90767030380000820606060000'))
     csid,kind,stream,ts,data=receive(conn);assert (csid,kind,stream,ts)==(6,9,1,0) and data[:5]==b'\x91vp08' and len(data)==1450
     packet=data[5:];assert sha(packet)=='c1daa02e48e6a2351a720966f2340903d7962eadff6d6f55a33688e02779378d';packets.append(packet)
     assert receive(conn)==(6,9,1,33,b'\x92vp08');assert conn.recv(1)==b''
     receipt.update({'peerObservedClose':True,'media':True,'packetSha256':sha(packet),'packetBytes':len(packet),'ptsMs':[0,33],'streamId':1})
   except BaseException as e:errors.append(repr(e))
  thread=threading.Thread(target=peer,daemon=True);thread.start()
  r=subprocess.run([str(exe),endpoint,mode],capture_output=True,timeout=8,env={'PATH':'/usr/bin:/bin','HOME':'/tmp'});thread.join(6);assert not thread.is_alive() and not errors,errors
  expected=b'rtmp-local-publish-vp8-ok\n' if mode=='publish' else b'vp8-not-negotiated\n';assert r.returncode==0 and r.stdout==expected and not r.stderr,(r.returncode,r.stdout,r.stderr)
  if packets:
   packet=packets[0];ivf=struct.pack('<4sHH4sHHIIII',b'DKIF',0,32,b'VP80',32,32,30000,1001,1,0)+struct.pack('<IQ',len(packet),0)+packet
   with tempfile.TemporaryDirectory(prefix='rtmp-vp8-oracle-') as td:
    f=Path(td)/'packet.ivf';f.write_bytes(ivf);d=subprocess.run([str(ff),'-v','error','-nostdin','-f','ivf','-i',str(f),'-pix_fmt','yuv420p','-f','rawvideo','-'],capture_output=True,cwd=td,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':td});assert d.returncode==0 and len(d.stdout)==1536 and sha(d.stdout)=='deaa1c769fc7263493a74077682e27e0853a6e2daabe7045f7fcad397598612d' and not d.stderr;receipt.update({'decodedBytes':len(d.stdout),'decodedSha256':sha(d.stdout)})
  rows.append({'mode':mode,'output':r.stdout.decode().strip(),**receipt})
print(json.dumps({'scope':'localhost synthetic simple RTMP serial command publish and negotiated VP8 payload, no TLS or external broadcast','cases':rows,'externalRuntime':False},separators=(',',':')))
