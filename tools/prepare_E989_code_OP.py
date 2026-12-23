from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,now
for p,h in read('data/metadata/E989_preregistration.json')['bindings'].items():assert sha(p)==h,p
names=['E988_io.py','E988_worker.py','E988_driver.py','E988_private.py','E988_actual_driver_entry.py','final_E988.py','qualify_E988_outer.py','issue_E988_launch_permit.py','prepare_E988_reading.py','record_E988_reading.py','E988_runtime.py','prepare_E988_owned_presentation_OP.py','prepare_E988_stage_manifest_OP.py','E988_content_A.py','E988_content_B.py','E988_view.py','E988_report.py','E988_qualification_helpers.py','qualify_E988.py']
for name in names:
 s=(R/'tools'/name).read_text(encoding='utf8').replace('E988','E989')
 s=s.replace('from tools.E989_universal_A','from tools.E988_universal_A').replace('from tools.E989_universal_B','from tools.E988_universal_B').replace('results/E989/v1/math_qualification.json','results/E988/v1/math_qualification.json')
 if name=='E988_io.py':
  needle=" old=read('data/metadata/E983_process_partial.json');assert all(not local(path).exists()for path in old['original_missing_paths'])"
  assert needle in s;s=s.replace(needle,needle+"\n old=read('data/metadata/E988_process_partial.json');assert old['actual_source_controllers_started']==old['actual_source_actors_started']==0 and all(not local(path).exists()for path in old['original_missing_paths'])")
 if name=='E988_report.py':s=s.replace('All25originalpartials','All26originalpartials').replace('E984original uniquenessFalse/result/costs remain unchanged.','E984original uniquenessFalse/result/costs remain unchanged. E988original freeze partial/absent outputs remain unchanged; this is the separately registered first source computation.')
 ast.parse(s);(R/'tools'/name.replace('E988','E989')).open('xb').write(s.encode())
s=(R/'tools/build_E988_OP_v2.py').read_text(encoding='utf8').replace('E988','E989');ast.parse(s);(R/'tools/build_E989_OP.py').open('xb').write(s.encode())
source='results/E988/v1/prebuild_v2/close_E988.py';s=(R/source).read_text(encoding='utf8').replace('E988','E989')
s=s.replace("math=io.read(io.BASE+'/math_qualification.json')","math=io.read('results/E988/v1/math_qualification.json')")
s=s.replace("'288 closed scopes'","'289 closed scopes'").replace("'287 closed scopes'","'288 closed scopes'").replace('288closed/25originalpartials','289closed/26originalpartials').replace("at=s.index('## Latest E987')","at=s.index('## Latest E988')")
s=s.replace("'registration','math_qualification','code_preparation'","'registration','release_classification_qualification','code_preparation'")
s=s.replace('E987unavailable-source route/E985outside-window code remain closed.','E988original freeze partial and absent outputs/E987unavailable-source route/E985outside-window code remain closed.')
ast.parse(s);(R/'tools/close_E989.py').open('xb').write(s.encode())
write('data/metadata/E989_code_preparation.json',dict(utc=now(),templates={('tools/'+n):sha('tools/'+n)for n in names},valid_original_closer_template=dict(path=source,sha256=sha(source)),unchanged_math_bindings={p:sha(p)for p in ['tools/E988_universal_A.py','tools/E988_universal_B.py','results/E988/v1/math_qualification.json']},E988_original_absences_checked_by_new_IO=True,no_source_decode_or_computation=True))
print('E989 new orchestration prepared from qualified working modules; unchanged E988math reused, original E988missing outputs protected.')
