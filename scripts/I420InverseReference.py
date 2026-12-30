"""Independent bounded integer fixtures for explicit BT.601 limited I420.
Developer oracle only; no runtime dependency, device/display claim, or codec.
"""
import json

def reference(frame, width, height):
    count = width * height
    quarter = count // 4
    output = bytearray()
    for y in range(height):
        for x in range(width):
            chroma = (y // 2) * (width // 2) + x // 2
            c = frame[y * width + x] - 16
            d = frame[count + chroma] - 128
            e = frame[count + quarter + chroma] - 128
            for n in (298*c + 409*e + 128, 298*c - 100*d - 208*e + 128, 298*c + 516*d + 128):
                output.append(max(0, min(255, n // 256)))
            output.append(255)
    return output.hex()

fixtures = [
    ('101010108080',2,2,'000000ff000000ff000000ff000000ff'),
    ('ebebebeb8080',2,2,'ffffffffffffffffffffffffffffffff'),
    ('525252525af0',2,2,'ff0100ffff0100ffff0100ffff0100ff'),
    ('29292929f06e',2,2,'0000ffff0000ffff0000ffff0000ffff'),
    ('529029eb2a252a4969a18177',4,2,'4e551eff979d67ff0f1860fff1f9ffff202600ff1a2100ff101961ff343d85ff'),
    ('0001feff00ff',2,2,'b80000ffb90000ffffe013ffffe114ff'),
    ('102030405060708090a0b0c0d0e0f0001011223344556677',4,4,'005d00ff006f00ff007400ff008600ff00a700ff00ba00ff2bbe00ff3ed100ff6bcf00ff7ee100fface01fffbef232ffb6ff22ffc9ff35fff6ff6aff001300ff'),
]
results = []
for field,width,height,expected in fixtures:
    frame = bytes.fromhex(field)
    assert len(frame) == width * height * 3 // 2
    actual = reference(frame,width,height)
    assert actual == expected
    results.append(dict(width=width,height=height,i420=field,rgba=actual))
print(json.dumps(dict(scope='seven independent integer floor/clamp fixtures; no device or color management',cases=results),separators=(',',':')))
