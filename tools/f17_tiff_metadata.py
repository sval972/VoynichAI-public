"""Read a classic TIFF IFD and its scale tags. Never request strips or tiles."""
import json
import struct
from urllib.request import Request, urlopen

URL = "https://drive.usercontent.google.com/download?id=1GshGaq-0I-mvbLdDxFp04gI1yEed_VD4&export=download"


def byte_range(start, length):
    end = start + length - 1
    request = Request(URL, headers={"Range":f"bytes={start}-{end}","Accept-Encoding":"identity"})
    with urlopen(request, timeout=25) as response:
        if response.status != 206 or not response.headers.get("Content-Range","").startswith(f"bytes {start}-{end}/"):
            raise ValueError("Could not isolate metadata bytes")
        result = response.read(length)
        assert len(result) == length
        return result


def main():
    header = byte_range(0,8)
    assert header[:4] == b"II*\x00"
    off, = struct.unpack("<I", header[4:])
    n, = struct.unpack("<H",byte_range(off,2))
    assert 1 <= n < 200
    tags = {}
    entries = byte_range(off+2,12*n)
    for tag,typ,count,field in struct.iter_unpack("<HHI4s",entries):
        if tag not in {256,257,258,262,274,277,282,283,296}:
            continue
        if count == 1 and typ in {3,4}:
            tags[tag] = struct.unpack("<H",field[:2])[0] if typ==3 else struct.unpack("<I",field)[0]
        elif typ==5 and count==1:
            addr,=struct.unpack("<I",field)
            tags[tag]=struct.unpack("<II",byte_range(addr,8))
    print(json.dumps({"file":URL,"header":header.hex(),"directory_offset":off,
                      "entries":n,"tags":tags},indent=2))


if __name__=="__main__":
    main()
