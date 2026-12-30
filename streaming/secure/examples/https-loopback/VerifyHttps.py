#!/usr/bin/env python3
# Developer-only independent localhost peer. Cert generator adapted from
# official Wang TlsRawFacadePeer.py synthetic disposable P-256 scheme.
import pathlib,ssl,sys,socket,subprocess,tempfile,threading,os,time,json
def certs(root):
    # Fresh throwaway synthetic identities; no user trust store or system writes.
    def run(*args):subprocess.run(['/usr/bin/openssl',*args],check=True,stdout=subprocess.DEVNULL,stderr=subprocess.DEVNULL,timeout=10,cwd=root)
    for stem,name in [('ca','Local Domain CA'),('bad','Independent Untrusted CA')]:
        run('req','-x509','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-pkeyopt','ec_param_enc:named_curve','-nodes','-days','1','-sha256','-subj',f'/CN={name}','-addext','basicConstraints=critical,CA:TRUE','-addext','keyUsage=critical,keyCertSign,cRLSign','-keyout',f'{stem}.key','-out',f'{stem}.pem')
        run('x509','-in',f'{stem}.pem','-outform','DER','-out',f'{stem}.der')
    (root/'server.ext').write_text('basicConstraints=critical,CA:FALSE\nkeyUsage=critical,digitalSignature\nextendedKeyUsage=serverAuth\nsubjectAltName=DNS:localhost,IP:127.0.0.1\n')
    run('req','-newkey','ec','-pkeyopt','ec_paramgen_curve:P-256','-pkeyopt','ec_param_enc:named_curve','-nodes','-subj','/CN=localhost','-keyout','server.key','-out','server.csr')
    run('x509','-req','-in','server.csr','-CA','ca.pem','-CAkey','ca.key','-set_serial','1','-days','1','-sha256','-extfile','server.ext','-out','server.pem')

exe=pathlib.Path(sys.argv[1]).resolve(strict=True);rows=[]
with tempfile.TemporaryDirectory(prefix='wang-https-segment-peer.') as folder:
 root=pathlib.Path(folder);certs(root)
 for mode in ('full','range','name','ca','alpn','truncated','extra','bad-range','redirect'):
  ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.minimum_version=ssl.TLSVersion.TLSv1_3;ctx.maximum_version=ssl.TLSVersion.TLSv1_3;ctx.load_cert_chain(root/'server.pem',root/'server.key')
  if mode!='alpn':ctx.set_alpn_protocols(['http/1.1'])
  record={};errors=[]
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
   listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(5);port=listener.getsockname()[1];endpoint='127.0.0.1:'+str(port)
   def peer():
    raw=None;secure=None
    try:
     raw,_=listener.accept();raw.settimeout(8)
     try:secure=ctx.wrap_socket(raw,server_side=True,suppress_ragged_eofs=False)
     except ssl.SSLError:
      assert mode in ('name','ca','alpn');record['requestBytes']=0;return
     if mode in ('name','ca','alpn'):
      try:assert secure.recv(1)==b''
      except ssl.SSLError:pass
      record['requestBytes']=0;return
     assert secure.version()=='TLSv1.3' and secure.selected_alpn_protocol()=='http/1.1'
     request=bytearray()
     while b'\r\n\r\n' not in request:
      x=secure.recv(4096);assert x;request.extend(x);assert len(request)<=65536
     head,tail=bytes(request).split(b'\r\n\r\n',1);assert tail==b''
     lines=head.split(b'\r\n');assert lines[0]==b'GET /media/segment.bin HTTP/1.1'
     fields=dict(x.split(b': ',1) for x in lines[1:]);fields={k.lower():v for k,v in fields.items()}
     assert fields[b'host']==f'localhost:{port}'.encode() and fields[b'accept-encoding']==b'identity' and fields[b'connection'].lower()==b'close'
     ranged=mode in ('range','bad-range');length=8193 if ranged else 32769
     if ranged:assert fields[b'range']==b'bytes=123-8315'
     else:assert b'range' not in fields
     record['requestBytes']=len(request)
     if mode=='redirect':response=b'HTTP/1.1 302 Found\r\nLocation: /other\r\nContent-Length: 1\r\n\r\nx'
     elif ranged:
      start=124 if mode=='bad-range' else 123
      response=f'HTTP/1.1 206 Partial Content\r\nContent-Length: {length}\r\nContent-Range: bytes {start}-8315/100000\r\nConnection: close\r\n\r\n'.encode()
     else:response=f'HTTP/1.1 200 OK\r\nContent-Length: {length}\r\nConnection: close\r\n\r\n'.encode()
     if mode=='redirect':secure.sendall(response);return
     body=bytes((i*31+7)%251 for i in range(length));secure.sendall(response[:11]);time.sleep(.001);secure.sendall(response[11:])
     if mode=='bad-range':return
     for at in range(0,length,4097):
      part=body[at:at+4097]
      if mode=='extra' and at+len(part)==length:part+=b'X'
      secure.sendall(part);time.sleep(.001)
     if mode=='extra':return
     if mode=='truncated':fd=secure.detach();os.close(fd);secure=None;return
     plain=secure.unwrap();secure=None;plain.close();record['closeNotify']=True
    except BaseException as e:errors.append(repr(e))
    finally:
     if secure is not None:secure.close()
     if raw is not None:raw.close()
   thread=threading.Thread(target=peer,daemon=True);thread.start()
   ca=root/('bad.der' if mode=='ca' else 'ca.der')
   child=subprocess.run([str(exe),endpoint,mode,ca.read_bytes().hex()],capture_output=True,timeout=12,env={'PATH':'/usr/bin:/bin','HOME':str(root)})
   thread.join(8);assert not thread.is_alive() and not errors,(mode,errors);assert child.returncode==0 and not child.stderr,(mode,child.returncode,child.stdout,child.stderr)
   parts=child.stdout.decode().strip().split(' ',2);assert parts[0]==mode+'-ok';delivered=int(parts[1]);record.update(mode=mode,delivered=delivered,error=parts[2] if len(parts)>2 else '')
   if mode in ('full','range'):assert delivered==(32769 if mode=='full' else 8193) and record['closeNotify']
   else:assert delivered<(8193 if mode=='bad-range' else 32769)
   rows.append(record)
print(json.dumps({'scope':'synthetic localhost TLS1.3 HTTP1 fixed-length range and authenticated final chunk','cases':rows,'externalRuntime':False},separators=(',',':')))
