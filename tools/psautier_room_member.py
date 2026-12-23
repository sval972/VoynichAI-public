"""Retrieve a single licensed TEI member; ZIP reads perform bounded HTTP ranges."""
import io
import json
from hashlib import sha256
from pathlib import Path
from urllib.request import Request, urlopen
from zipfile import ZipFile

root = Path("literature/sources/psautierims")
record = json.loads((root/"record.json").read_bytes())
archive = record["files"][0]


class Source(io.RawIOBase):
    pos = 0

    def seek(self, offset, whence=0):
        self.pos = (0, self.pos, archive["size"])[whence] + offset
        return self.pos

    def tell(self):
        return self.pos

    def seekable(self):
        return True

    def read(self, size=-1):
        end = min(archive["size"], self.pos+size) if size >= 0 else archive["size"]
        if end <= self.pos:
            return b""
        span = f"{self.pos}-{end-1}"
        req = Request(archive["links"]["self"]+"?span="+span, headers={"Range":"bytes="+span})
        with urlopen(req, timeout=30) as resp:
            if resp.status != 206 or resp.headers["Content-Range"] != f"bytes {span}/{archive['size']}":
                raise ValueError("Server did not honor the exact byte range")
            data = resp.read(end-self.pos+1)
        assert len(data)==end-self.pos
        self.pos=end
        return data


if __name__ == "__main__":
    member="texts/PsautierIMS-w-merged.xml"
    with ZipFile(Source()) as z:
        info=z.getinfo(member)
        raw=z.read(member)
    assert len(raw)==json.loads((root/"PsautierIMS.zip.index.json").read_bytes())[member]
    dest=Path("tmp/psautier-room")
    dest.mkdir(exist_ok=True)
    (dest/Path(member).name).write_bytes(raw)
    print(member, len(raw), info.compress_size, sha256(raw).hexdigest())
