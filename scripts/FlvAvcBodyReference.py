"""Independent classic AVC tag body golden extraction from exact own synthetic FLV."""
import argparse,pathlib,hashlib,json
if not __debug__:raise SystemExit("assertions required")
p=argparse.ArgumentParser(description=__doc__);p.add_argument("--input",required=True);a=p.parse_args()
raw=pathlib.Path(a.input).read_bytes();h=lambda b:hashlib.sha256(b).hexdigest()
assert h(raw)=="2d4bbfd1c48d7a6c2e291c574eb3dfa9d082f8b733bd9b3f878c1c700adfe19e" and len(raw)==1656
assert raw[:9]==b"FLV\x01\x01\0\0\0\x09" and raw[9:13]==b"\0"*4
at=13;tags=[]
while at<len(raw):
 assert len(raw)-at>=15;kind=raw[at];n=int.from_bytes(raw[at+1:at+4],"big");dts=int.from_bytes(raw[at+4:at+7],"big")+(raw[at+7]<<24)
 assert raw[at+8:at+11]==b"\0"*3 and n<=len(raw)-at-15
 body=raw[at+11:at+11+n];assert int.from_bytes(raw[at+11+n:at+15+n],"big")==11+n;at+=15+n
 if kind==9:
  assert len(body)>=5 and body[0]&15==7
  tags.append(dict(kind=kind,dts=dts,bytes=n,prefix=body[:5].hex(),sha256=h(body),data_sha256=h(body[5:])))
assert [r["dts"] for r in tags]==[0,0,33,67,67]
assert [r["prefix"] for r in tags]==["1700000000","1701000000","2701000000","1701000000","1702000000"]
print(json.dumps(tags,indent=2,sort_keys=True))
