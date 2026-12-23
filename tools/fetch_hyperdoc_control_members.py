"""Fetch only the registered external HDF5 members, verifying ZIP CRC and the total transfer budget."""
import io
import json
from pathlib import Path
import urllib.request
import zipfile
import zlib


ROOT = Path("literature/raw/HYPERDOC_META")
SAMPLE_IDS = (109,110,117,124,125,127,131,141)


class PublicArchive(io.RawIOBase):
    def __init__(self, url, size):
        self.url = url
        self.size = size
        self.position = 0

    def seekable(self):
        return True

    def tell(self):
        return self.position

    def seek(self, offset, whence=0):
        self.position = (0, self.position, self.size)[whence] + offset
        return self.position

    def read(self, count=-1):
        if count < 0:
            count = self.size-self.position
        if not count:
            return b""
        assert 0 < count < 50_000_000
        start = self.position
        end = min(self.size,start+count)-1
        uri = f"{self.url}?segment={start}-{end}"
        req = urllib.request.Request(uri, headers={"Range":f"bytes={start}-{end}"})
        with urllib.request.urlopen(req,timeout=45) as response:
            assert response.status == 206
            assert response.getheader("Content-Range") == f"bytes {start}-{end}/{self.size}"
            data = response.read(end-start+2)
        assert len(data) == end-start+1
        self.position += len(data)
        return data


def main():
    catalog = json.loads((ROOT/"release.json").read_bytes())
    assert catalog["version"] == 1
    source, = [f for f in catalog["files"] if f["name"] == "minicubes.zip"]
    selected = {f"{i:05d}-VNIR-mock-up.h5" for i in SAMPLE_IDS}
    with zipfile.ZipFile(PublicArchive(source["download_url"],source["size"])) as archive:
        files = [f for f in archive.infolist() if Path(f.filename).name in selected]
        assert len(files) == len(selected) and sum(f.compress_size for f in files) < 300*1024**2
        for f in files:
            path = ROOT/(Path(f.filename).name+".zlib")
            if path.exists():
                original = zlib.decompress(path.read_bytes())
            else:
                original = archive.read(f)
                with path.open("xb") as out:
                    out.write(zlib.compress(original,2))
            assert len(original) == f.file_size and zlib.crc32(original) == f.CRC


if __name__ == "__main__":
    main()
