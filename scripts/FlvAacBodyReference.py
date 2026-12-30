#!/usr/bin/env python3
"""Independent FLV AAC body goldens over opaque synthetic nonmusical data."""
import hashlib,json
from fractions import Fraction
sha=lambda b:hashlib.sha256(b).hexdigest()
rows=[]
for rate,index in ((48000,3),(44100,4)):
 for channels in (1,2):
  asc=((2<<11)|(index<<7)|(channels<<3)).to_bytes(2,'big')
  seq=bytes([10*16+3*4+2+1,0])+asc
  raw=bytes([0xaf,1,0,index,channels,255]); sync_looking=bytes.fromhex('af01fff100')
  rows.append(dict(rate=rate,channels=channels,asc=asc.hex(),sequence=seq.hex(),raw=raw.hex(),raw_sha256=sha(raw),opaque_sync_prefix=sync_looking.hex(),clocks=[int(Fraction(i*1024*1000,rate)) for i in (0,1,2,3,999999)],max_body_sha256=sha(bytes([0xaf,1])+bytes(8184))))
print(json.dumps(rows,sort_keys=True,indent=2))
