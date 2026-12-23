from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1094_io as io
io.original();root=io.BASE+'/qualification/binary_window';io.local(root).mkdir(parents=True,exist_ok=False)
io.local(root+'/.gitattributes').open('x',encoding='ascii').write('common_ascii.txt -text -diff -whitespace\n')
raw=b'E1094 OWNED BINARY WRAPPER\nASCII exact line\r\n\nEND OWNED E1094\n';p=root+'/common_ascii.txt';io.local(p).open('xb').write(raw)
io.write(root+'/intent.json',dict(utc=io.now(),path=p,bytes=len(raw),SHA256=io.sha(p),once=True,owned=True))
pins=dict(io.read('data/metadata/E1087_code_freeze.json')['bindings']);pins.update(io.read(io.REG)['bindings']);pins[io.REG]=io.sha(io.REG)
paths=set(pins)|{'tools/console_ascii_bytes_v1.py','tools/E1083_assessment.py','data/metadata/E1087_code_freeze.json','tools/E1087_runtime.py','tools/E1087_io.py','tools/E1092_partial_preservation.py','data/metadata/E1092_process_partial.json','tools/E1000_frame_A.py','tools/E1000_frame_B.py','tools/E991_ledger_io.py','tools/E1010_process_tree_v2.py'}
for folder,pattern in [('tools','*E1094*'),('data/metadata','E1094*'),('experiments','E1094*'),(root,'*')]:paths.update(p.relative_to(R).as_posix() for p in (R/folder).rglob(pattern) if p.is_file() and p.suffix not in ['.pyc','.pyo'])
for p in paths:
    if p.endswith('.py'):ast.parse(io.local(p).read_text())
io.write(io.OWNED,dict(utc=io.now(),bindings={p:io.sha(p) for p in sorted(paths)},production_controller_capsule_mandatory=True,owned_input_root=io.BASE+'/qualification',source_calls=0))
print('E1094 prospective production owned manifest/fixed binary wrapper marker prepared; no source/owned execution.')
