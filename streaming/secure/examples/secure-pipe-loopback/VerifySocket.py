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

def receive_exact(conn,n):
    out=bytearray()
    while len(out)<n:
        x=conn.recv(n-len(out));assert x,"unexpected EOF";out.extend(x)
    return bytes(out)
exe=pathlib.Path(sys.argv[1]).resolve(strict=True);rows=[]
with tempfile.TemporaryDirectory(prefix='wang-secure-pipe-peer.') as folder:
 root=pathlib.Path(folder);certs(root)
 for mode in ('raw','http1','name','ca','alpn','truncated','deadline','cancel','clock-regression','bad-config'):
  ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.minimum_version=ssl.TLSVersion.TLSv1_3;ctx.maximum_version=ssl.TLSVersion.TLSv1_3;ctx.load_cert_chain(root/'server.pem',root/'server.key')
  if mode=='http1':ctx.set_alpn_protocols(['http/1.1'])
  errors=[];record={}
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
   listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(.4 if mode=='bad-config' else 5);endpoint='127.0.0.1:'+str(listener.getsockname()[1])
   def peer():
    raw=None;secure=None
    try:
     try:raw,_=listener.accept()
     except socket.timeout:
      assert mode=='bad-config';record.update({'accepted':False,'applicationBytes':0});return
     assert mode!='bad-config';raw.settimeout(8);record['accepted']=True
     if mode in ('deadline','cancel','clock-regression'):assert raw.recv(1)==b'';record['applicationBytes']=0;record['peerObservedEof']=True;return
     try:secure=ctx.wrap_socket(raw,server_side=True,suppress_ragged_eofs=False)
     except ssl.SSLError:
      assert mode in ('name','ca','alpn');record['applicationBytes']=0;return
     if mode in ('name','ca','alpn'):
      try:assert secure.recv(1)==b''
      except ssl.SSLError:pass
      record['applicationBytes']=0;return
     assert secure.version()=='TLSv1.3';assert secure.selected_alpn_protocol()==('http/1.1' if mode=='http1' else None)
     data=receive_exact(secure,32769);assert data==bytes((i*31+7)%251 for i in range(32769));record['applicationBytes']=len(data);record['alpn']=secure.selected_alpn_protocol()
     if mode=='truncated':secure.sendall(data[:16384]);fd=secure.detach();os.close(fd);secure=None;record['sentPrefix']=16384;return
     for at in range(0,len(data),4097):secure.sendall(data[at:at+4097]);time.sleep(.001)
     # unwrap sends close_notify and requires the exact peer authenticated
     # reciprocal close rather than treating raw EOF as clean shutdown.
     plain=secure.unwrap();secure=None;plain.close();record['closeNotify']=True
    except BaseException as e:errors.append(repr(e))
    finally:
     if secure is not None:secure.close()
     if raw is not None:raw.close()
   thread=threading.Thread(target=peer,daemon=True);thread.start();ca=root/('bad.der' if mode=='ca' else 'ca.der')
   child=subprocess.run([str(exe),endpoint,mode,ca.read_bytes().hex()],capture_output=True,timeout=12,env={'PATH':'/usr/bin:/bin','HOME':str(root)})
   thread.join(8);assert not thread.is_alive() and not errors,(mode,errors);assert child.returncode==0 and child.stdout==(mode+'-ok\n').encode() and not child.stderr,(mode,child.returncode,child.stdout,child.stderr)
   assert record['applicationBytes']==(32769 if mode in ('raw','http1','truncated') else 0);rows.append({'mode':mode,**record})
print(json.dumps({'scope':'independent synthetic localhost stock native TLS1.3 nonblocking raw and HTTP1 record transport, no application protocol or external broadcast','cases':rows,'externalRuntime':False},separators=(',',':')))
