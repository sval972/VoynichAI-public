from pathlib import Path
import sys,hashlib,base64
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E936_io as io
vectors=[]
for n in [0,1,3,55,56,63,64,65,1024,1000000,33554432]:
 b=bytes((i*7+3)%256 for i in range(n));vectors.append(dict(recipe='cycle7plus3',length=n,SHA256=hashlib.sha256(b).hexdigest(),base64=base64.b64encode(b).decode()if n<=1024 else None))
vectors.append(dict(recipe='abc',length=3,SHA256=hashlib.sha256(b'abc').hexdigest(),base64='YWJj'))
io.write(io.BASE+'/qualification/vectors.json',dict(vectors=vectors,fixture=io.read('data/metadata/E934_owned_fixture.json'),helpers_SHA256=io.sha('data/metadata/E936_view_helpers.js.txt'),raw_owned_return='results/E934/v1/raw/0.json',raw_owned_return_SHA256=io.sha('results/E934/v1/raw/0.json'),source_free=True))
print('E936 independentknownvectors through32MiB prepared; no actual source.')
