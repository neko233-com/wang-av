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
with tempfile.TemporaryDirectory(prefix='wang-secure-installed-peer.') as folder:
 root=pathlib.Path(folder);certs(root)
 for mode in ('ok','bad-ca'):
  ctx=ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER);ctx.minimum_version=ssl.TLSVersion.TLSv1_3;ctx.maximum_version=ssl.TLSVersion.TLSv1_3;ctx.load_cert_chain(root/'server.pem',root/'server.key')
  record={};errors=[]
  with socket.socket(socket.AF_INET,socket.SOCK_STREAM) as listener:
   listener.bind(('127.0.0.1',0));listener.listen(1);listener.settimeout(5);endpoint='127.0.0.1:'+str(listener.getsockname()[1])
   def peer():
    raw=None;secure=None
    try:
     raw,_=listener.accept();raw.settimeout(8)
     try:secure=ctx.wrap_socket(raw,server_side=True,suppress_ragged_eofs=False)
     except ssl.SSLError:
      assert mode=='bad-ca';record['bytes']=0;return
     assert mode=='ok' and secure.version()=='TLSv1.3' and secure.selected_alpn_protocol() is None
     request=receive_exact(secure,len(b'independent-hello'));assert request==b'independent-hello';record['bytes']=len(request)
     secure.sendall(b'fresh-');time.sleep(.001);secure.sendall(b'response');plain=secure.unwrap();secure=None;plain.close();record['closeNotify']=True
    except BaseException as e:errors.append(repr(e))
    finally:
     if secure is not None:secure.close()
     if raw is not None:raw.close()
   thread=threading.Thread(target=peer,daemon=True);thread.start()
   ca=root/('bad.der' if mode=='bad-ca' else 'ca.der');child=subprocess.run([str(exe),endpoint,mode,ca.read_bytes().hex()],capture_output=True,timeout=10,env={'PATH':'/usr/bin:/bin','HOME':str(root)})
   thread.join(8);assert not thread.is_alive() and not errors,(mode,errors)
   assert child.returncode==0 and not child.stderr and child.stdout==(b'installed-secure-ok\n' if mode=='ok' else b'bad-ca-ok\n'),(mode,child.returncode,child.stdout,child.stderr)
   rows.append({'mode':mode,**record})
print(json.dumps({'scope':'independent installed native Wang secure package, synthetic localhost TLS1.3, no external broadcast','cases':rows},separators=(',',':')))
