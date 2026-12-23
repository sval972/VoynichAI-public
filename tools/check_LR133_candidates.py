from pathlib import Path
import json,sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.LR133_identity_policy import decision,first
v=json.loads((R/'literature/notes/LR133/03_candidates.json').read_text())
for c in v['candidates']:assert decision(c)==c['decision']
assert first(v['candidates'])==v['selected_candidate_indices']==[0]
print('Three returned candidates, only first JSTOR article eligible; rejected incidental Hermes book hits')
