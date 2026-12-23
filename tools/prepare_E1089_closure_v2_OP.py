"""Prospective reporting edition binds the fresh v2 engine qualification."""
from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1089_io as io
p='tools/close_E1089_OP.py';text=io.local(p).read_text();assert text.count('data/metadata/E1089_engine_qualification.json')==1
text=text.replace('data/metadata/E1089_engine_qualification.json','data/metadata/E1089_engine_qualification_v2.json')
anchor='Failed owned\neditions remain unchanged if any.'
assert anchor in text
text=text.replace(anchor,'The successful first owned engine edition and its original manifest/code snapshots\nremain unchanged. Before source use, v2 added explicit two-raster ordering and\nBoolean provenance requirements to the final link check, then requalified the\nproduction paths under a new manifest. This was source-free hardening, not a\nchange after source results. Other failed owned editions remain unchanged if any.')
io.local('tools/close_E1089_v2_OP.py').open('x',encoding='utf8',newline='\n').write(text)
print('E1089 additive reporting helper for current qualified v2 created; original helper preserved. No source.')
