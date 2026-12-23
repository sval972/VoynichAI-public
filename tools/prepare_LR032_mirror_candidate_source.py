"""Source adaptation only; does not fetch or consult a document."""
from pathlib import Path
import ast
source=Path('tools/acquire_LR032_Kansas_reference_candidate.py').read_text(encoding='utf-8');out=Path('tools/acquire_LR032_CORE_candidate_v2.py');assert not out.exists()
for a,b in [("receipt=O/'ordinary_request1.json'","receipt=O/'ordinary_request2.json'"),("target=O/'Kansas_Cappelli_reference_candidate.body'","target=O/'CORE_Cappelli_reference_candidate.body'"),('https://kuscholarworks.ku.edu/bitstream/handle/1808/1821/47cappelli.pdf','https://files01.core.ac.uk/download/pdf/213385262.pdf'),('request_index=1','request_index=2')]:assert source.count(a)==1;source=source.replace(a,b)
source=source.replace("reg=load('data/metadata/LR032_scope_registration.json')","amend=load('data/metadata/LR032_mirror_amendment_v2.json')\nfor p,h in amend['bindings'].items():assert sha(p)==h,p\nreg=load('data/metadata/LR032_scope_registration.json')")
ast.parse(source);out.write_text(source,encoding='utf-8');print('Single mirror request source written, no acquisition')
