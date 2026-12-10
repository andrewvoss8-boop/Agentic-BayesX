"""Fetch the four required members of the published CC BY 4.0 Delft v2 ZIP."""
import hashlib
import json
from pathlib import Path
import struct
import sys
from urllib.request import Request, urlopen
import zlib
root = Path(__file__).resolve().parent
source = json.loads((root / 'source.json').read_text())
dest = Path(sys.argv[1])
dest.mkdir(exist_ok=True, parents=True)
for member, size, compressed, offset, crc, method in source['members']:
    output = dest / Path(member).name
    if output.exists() and zlib.crc32(output.read_bytes()) == crc:
        continue
    end = min(source['bytes']-1, offset+compressed+4095)
    request = Request(source['url'], headers={'Range':f'bytes={offset}-{end}'})
    with urlopen(request, timeout=80) as reply:
        assert reply.status==206 and reply.headers['Content-Range'].startswith(f'bytes {offset}-{end}/')
        blob=reply.read(end-offset+2)
    assert len(blob)==end-offset+1
    header=struct.unpack_from('<4sHHHHHIIIHH',blob)
    n,e=header[-2:]
    assert header[0]==b'PK\x03\x04' and header[3]==method==8 and blob[30:30+n].decode()==member
    data=zlib.decompress(blob[30+n+e:30+n+e+compressed],-15)
    assert len(data)==size and zlib.crc32(data)==crc
    output.write_bytes(data)
    print(output.name,len(data),hashlib.sha256(data).hexdigest(),flush=True)
