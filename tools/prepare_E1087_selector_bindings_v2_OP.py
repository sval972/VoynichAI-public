"""Complete prospective selector-chain pins before freeze; preserve qualification v1."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1087_io as io
assert io.read('data/metadata/E1087_qualification.json')['status']=='PASS';io.guard('OP_E1087_qualification_v1');life=io.local('tools/E1087_lifecycle.py');old=life.read_text();io.local('tools/E1087_lifecycle_pre_selector_binding_v1.py').open('x',encoding='utf8',newline='\n').write(old)
t=old.replace('E1087_qualification.json','E1087_qualification_v2.json').replace('OP_E1087_qualification_v1','OP_E1087_qualification_v2').replace("paths.update(['tools/E1074_partial_preservation.py'","paths.update(['tools/E1054_io.py','tools/E1013_lifecycle.py','data/metadata/E1056_dependency_installation.json','data/metadata/E1056_selected_engine_runtime.json','tools/E1074_partial_preservation.py'")
assert t!=old and "'tools/E1054_io.py'"in t;life.write_text(t,encoding='utf8',newline='\n')
t=io.local('tools/qualify_E1087_OP.py').read_text().replace("folder=root+'/qualification'","folder=root+'/qualification_v2'").replace('E1087_qualification.json','E1087_qualification_v2.json');io.local('tools/qualify_E1087_v2_OP.py').open('x',encoding='utf8',newline='\n').write(t)
io.local('experiments/E1087_PRE_FREEZE_SELECTOR_CHAIN_BINDING_NOTE.md').open('x',encoding='utf8',newline='\n').write('''# E1087 prospective selector-chain binding supplement

Owned qualification v1 passed; before freeze/final owned production run, code
review identified two nested selector modules and two selected-engine metadata
files that should be direct freeze bindings. The current lifecycle adds them
without changing the selector, runtime records, gate, callbacks or predictions.
The original lifecycle and v1 qualification remain preserved. Fresh qualification
v2 uses distinct owned output paths and binds the revised complete code set.
No source operation, original E1086 retry, dependency deletion or permission
change occurred. Freeze requires completed v2; v1 is not claimed to bind changes.
''')
print('E1087 complete nested selector-chain pins added prospectively; v1 preserved and fresh v2 prepared.')
