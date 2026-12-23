from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,local
assert read('data/metadata/E921_preregistration.json')['before_implementation_request_or_reading']
for source,target in [('tools/E918_io.py','tools/E921_io.py'),('tools/E915_request.py','tools/E921_request.py')]:
 old='E918'if'E918'in source else'E915';s=local(source).read_text(encoding='utf8').replace(old,'E921')
 if target.endswith('_io.py'):s+="\nRAW='data/raw/annotation_metadata/E921/entity.bin'\n"
 ast.parse(s)
 with local(target).open('xb')as f:f.write(s.encode('utf8'))
print('E921 strictIO and exact HTMLcapture entry created; no request.')
