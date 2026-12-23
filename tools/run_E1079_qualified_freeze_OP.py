from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools import E1079_io as io
io.guard('OP_E1079_oracle_qualification_v1');q=io.read('data/metadata/E1079_oracle_qualification.json');assert q['status']=='PASS'and q['complete_hand_specified_oracles']==2 and q['ledger_only_mutation_detected_with_identical_summary']is True
for p,h in q['bindings'].items():assert io.sha(p)==h,p
origin=io.read('data/metadata/E1079_parameter_origin_proof.json');assert origin['status']=='PASS_EXACT_LITERAL_PARAMETER_SUBSTRING'and origin['whole_proofs_identical']is True and origin['new_network_requests']==0
from tools.E1079_lifecycle import freeze
freeze()
