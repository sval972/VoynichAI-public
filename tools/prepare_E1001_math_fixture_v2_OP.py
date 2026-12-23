from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
p=R/'tools/qualify_E1001_math_OP.py';s=p.read_text();old=s
s=s.replace('for fn,forms_index in [(A,0),(B,1)]:','all_seventeen=([{c:[0]for c in range(17)}],[[]])\nfor fn,forms_index in [(A,0),(B,1)]:',1).replace('fn(forms(all_words)[forms_index],forms(all_words)[forms_index],17,41','fn(forms(all_seventeen)[forms_index],forms(all_seventeen)[forms_index],17,41',1).replace("'/owned_tiny_cap_'","'/owned_tiny_cap_v2_'",1).replace("'results/E1001/v1/math_qualification.json'","'results/E1001/v1/math_qualification_v2.json'",1).replace("'tools/qualify_E1001_math_OP.py'","'tools/qualify_E1001_math_v2_OP.py'",1)
assert s!=old;ast.parse(s);(R/'tools/qualify_E1001_math_v2_OP.py').open('x',encoding='utf8').write(s)
write('data/metadata/E1001_math_fixture_v2_preparation.json',dict(utc=now(),original_qualifier_SHA256=sha('tools/qualify_E1001_math_OP.py'),original_guard='logs/storage_resume_2026_10_03/OP_E1001_math_qualification_v1_guard.json',failure='Owned all-words automaton contained only labels0,1 but assertion requested all17; no source/core result',core_algorithms_unchanged={p:sha(p)for p in ['tools/E1001_count_A.py','tools/E1001_count_B.py']},before_actual_input=True,original_script_log_guard_preserved=True))
print('E1001 prospective v2 fixes owned alphabet fixture only; core unchanged and original failure retained.')
