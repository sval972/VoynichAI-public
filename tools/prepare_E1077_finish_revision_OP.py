from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/OP_E1077_finish_build_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
for p in ['tools/E1077_finish.py','tools/close_E1077_OP.py','tools/checkpoint_E1077_OP.py','results/E1077/v1/tool_intent.json']:assert not(R/p).exists()
text=(R/'tools/build_E1077_finish_OP.py').read_text();a=text.index('needle=');b=text.index("assert 'E1077 REGISTERED ONLY:'",a)
text=text[:a]+"assert text.count(\"state.index('E1077 REGISTERED ONLY:')\")==1\n"+text[b:]
(R/'tools/build_E1077_finish_v2_OP.py').open('x',encoding='utf8',newline='\n').write(text)
paths=['tools/build_E1077_finish_OP.py','logs/storage_resume_2026_10_03/OP_E1077_finish_build_v1.log','logs/storage_resume_2026_10_03/OP_E1077_finish_build_v1_guard.json','tools/build_E1077_finish_v2_OP.py']
write('data/metadata/E1077_finish_build_revision.json',dict(utc=now(),status='PRE_SOURCE_STATE_MARKER_BOOKKEEPING_CORRECTION',source_calls=0,old_builder_outputs_absent=True,old_code_and_failure_preserved=True,scientific_contract_unchanged=True,bindings={p:sha(p)for p in paths}))
print('E1077 failed pre-source report builder preserved; v2 validates the already inherited correct state marker without replacing it.')
