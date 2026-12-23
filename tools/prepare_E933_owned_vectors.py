from pathlib import Path
import sys,hashlib,base64,json
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E933_io as io
from PIL import Image
root=io.BASE+'/qualification/js_helpers';io.local(root).mkdir(parents=True,exist_ok=False)
vectors=[]
for n in [0,1,3,55,56,63,64,65,1024,1000000,33554432]:
 b=bytes((i*7+3)%256 for i in range(n));vectors.append(dict(recipe='cycle7plus3',length=n,SHA256=hashlib.sha256(b).hexdigest(),base64=base64.b64encode(b).decode()if n<=1024 else None))
vectors.append(dict(recipe='abc',length=3,SHA256=hashlib.sha256(b'abc').hexdigest(),base64='YWJj'))
fixture=root+'/tool_fixture.png';im=Image.new('RGB',(8,5));im.putdata([((i*7)%256,(i*13)%256,(i*29)%256)for i in range(40)]);im.save(io.local(fixture),format='PNG')
io.write(root+'/vectors.json',dict(vectors=vectors,fixture=dict(path=fixture,bytes=io.local(fixture).stat().st_size,SHA256=io.sha(fixture),dimensions=[8,5]),helpers_SHA256=io.sha('data/metadata/E933_view_helpers.js.txt')))
print('Owned SHA/base64 vectors and tinyPNG prepared; no actual source pixels/read/display.')
