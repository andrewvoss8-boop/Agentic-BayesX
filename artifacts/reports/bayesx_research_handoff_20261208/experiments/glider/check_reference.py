"""Read the reference archive stream and retain only comparable accelerance spectra."""
import json
import sys
from pathlib import Path
import re
import struct
import zlib
import tempfile
from urllib.request import Request,urlopen
ROOT=Path(__file__).resolve().parent
def main(dest):
    source=json.loads((ROOT/'source.json').read_text())
    name,usize,csize,offset,crc,method=json.loads((ROOT/'reference-source.json').read_text())
    end=offset+csize+1023
    req=Request(source['url'],headers={'Range':f'bytes={offset}-{end}'})
    with urlopen(req,timeout=90) as response:
        assert response.status==206 and response.headers['Content-Range'].startswith(f'bytes {offset}-{end}/')
        header=response.read(30); h=struct.unpack('<4sHHHHHIIIHH',header)
        assert h[0]==b'PK\x03\x04' and method==h[3]==8
        assert response.read(h[-2]).decode()==name
        response.read(h[-1])
        compressed=csize; check=0;total=0
        unzip=zlib.decompressobj(-15)
        # The reference export mixes FRFs, coherence and repeated individual impacts.
        with tempfile.TemporaryFile() as temp:
            while compressed:
                blob=response.read(min(compressed,1048576))
                if not blob:raise EOFError()
                compressed-=len(blob)
                raw=unzip.decompress(blob);check=zlib.crc32(raw,check);total+=len(raw)
                temp.write(raw)
            assert unzip.eof and check==crc and total==usize
            temp.seek(0)
            record_count=0
            with (dest/'ref_selected.unv').open('wb') as out:
                for line in temp:
                    if line.strip()!=b'58':continue
                    head=[next(temp) for _ in range(11)]
                    if record_count<3:print([h.strip().decode(errors='replace') for h in head])
                    record_count+=1
                    # Use single-axis and triaxial vertical responses to every hammer input.
                    if b'+Z/' in head[0] and b'FRF' in head[0]:
                        out.write(line);out.writelines(head)
                        for data in temp:
                            out.write(data)
                            if data.strip()==b'-1':break
            print('Complete archive CRC, number of curve records:',record_count,flush=True)
if __name__=='__main__':main(Path(sys.argv[1]))
