from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E907_preregistration.json').exists()
f=read('data/metadata/E906_code_freeze.json');rows=[]
for name in ['E906_io.py','E906_owned_child.py','freeze_E906.py','issue_E906_launch_permit.py',
 'prepare_E906_reading.py','record_E906_reading.py']:
 source='tools/'+name;assert sha(source)==f['bindings'][source],source
 s=local(source).read_text(encoding='utf8').replace('E906','E907')
 s=s.replace('data/raw/item_metadata/E907/entity.bin','data/raw/asset_bytes/E907')
 s=s.replace('OP_E907_selected_item_preparation_v1','OP_E907_exact_asset_preparation_v1')
 s=s.replace('OP_E907_qualification_v2','OP_E907_qualification_v1')
 s=s.replace("paths.update('logs/storage_resume_2026_10_03/OP_E907_qualification_v1'+s for s in ['.log','_guard.json'])",'')
 s=s.replace('cap=18000','cap=12000')
 target='tools/'+name.replace('E906','E907');ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=source,source_SHA256=sha(source),target=target,initial_adapter_SHA256=sha(target)))
write('data/metadata/E907_mechanics_derivation.json',dict(utc=now(),origin='data/metadata/E906_code_freeze.json',
 origin_SHA256=sha('data/metadata/E906_code_freeze.json'),files=rows,
 scope_paths_guardtags_cap_replaced=True,new_request_bytecheck_controller_reader_separate=True,
 final_release_hashes_bind_prospective_edits=True,no_actual_source=True))
print('E907 mechanics adapters instantiated; no asset access.')
