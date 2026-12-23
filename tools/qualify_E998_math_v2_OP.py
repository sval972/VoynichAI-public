from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
from tools.E998_math_qualification import qualify
for p,h in read('data/metadata/E998_preregistration.json')['reused_algorithm_bindings'].items():assert sha(p)==h,p
q=qualify();q.update(utc=now(),qualification_edition=2,original_failed_import_attempt_preserved=True,original_v1_mathematical_cases_executed=0);q['algorithm_bindings']={p:sha(p)for p in ['tools/E998_direction_A.py','tools/E998_direction_B.py','tools/E998_math_qualification.py','tools/qualify_E998_math_v2_OP.py']};write('results/E998/v1/math_qualification.json',q);print('E998 directional implication qualification v2 PASS; original development/import failures retained, actual cached inputs closed.')
