"""Exact append-only native output accounting without repeated directory walks."""
import time,json,gzip
from tools import E1171 as io
class NativeBudget:
    def __init__(self,root,out,start,seconds=900,limit=128*1024**2):
        self.root=root;self.out=out;self.start=start;self.seconds=seconds;self.limit=limit
        self.used=self.scan()
    def scan(self):return sum(p.stat().st_size for p in (self.root/self.out).rglob('*') if p.is_file())
    def check(self):
        assert time.monotonic()-self.start<self.seconds,'Frozen native hard time cap'
        assert self.used<self.limit,'Frozen native storage cap'
    def write(self,path,packet,z=False):
        assert path.startswith(self.out+'/') and (self.root/path).resolve().is_relative_to((self.root/self.out).resolve())
        # Same serializer/compressor as the existing exclusive writer. Check size
        # before writing, charge every marker/checkpoint/receipt, never overwrite.
        body=(json.dumps(packet,sort_keys=True,indent=None if z else 2)+'\n').encode('utf8');encoded=gzip.compress(body,mtime=0) if z else body
        self.check();assert self.used+len(encoded)<self.limit,'Frozen native storage cap before write'
        p=self.root/path;p.parent.mkdir(parents=True,exist_ok=True)
        with p.open('xb') as f:f.write(encoded)
        self.used+=len(encoded);self.check()
    def verify(self):assert self.used==self.scan(),'All native output writes must be charged';self.check()
