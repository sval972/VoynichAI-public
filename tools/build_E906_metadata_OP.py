"""Hash-bound mechanics adapters; no source access or old-body parsing."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E906_preregistration.json').exists()
f=read('data/metadata/E905_code_freeze.json')
names=['E905_io.py','E905_request.py','E905_pipeline.py','E905_owned_child.py',
 'E905_extract.py','final_E905.py','prepare_E905_reading.py','record_E905_reading.py',
 'freeze_E905.py','issue_E905_launch_permit.py']
changes=[('E905','E906'),('data/raw/catalogue/E906/entity.bin','data/raw/item_metadata/E906/entity.bin'),
 ('VoynichAI bounded Millspaugh catalogue research','VoynichAI bounded selected Millspaugh item metadata research'),
 ('524288','4194304'),('CATALOGUE_METADATA_ONLY','SELECTED_ITEM_METADATA_ONLY'),
 ('CATALOGUE_METADATA','SELECTED_ITEM_METADATA'),('CATALOGUE_JSON','SELECTED_ITEM_JSON'),
 ("['selected_identifier']","['selected_original_PDF']"),
 ('OP_E906_history_v1','OP_E906_selected_item_preparation_v1')]
rows=[]
for n in names:
 old='tools/'+n;assert sha(old)==f['bindings'][old],old
 b=local(old).read_bytes();s=b.decode('utf8')
 for a,z in changes:s=s.replace(a,z)
 new='tools/'+n.replace('E905','E906');ast.parse(s)
 with local(new).open('xb')as out:out.write(s.encode('utf8'))
 assert local(old).read_bytes()==b
 rows.append(dict(source=old,source_SHA256=sha(old),target=new,target_SHA256=sha(new)))
write('data/metadata/E906_implementation_derivation.json',dict(utc=now(),
 mechanics_origin='data/metadata/E905_code_freeze.json',origin_SHA256=sha('data/metadata/E905_code_freeze.json'),
 transformations=[dict(before=a,after=z)for a,z in changes],files=rows,
 new_metadata_interpretations_and_renderer_written_separately=True,
 old_sources_unchanged=True,before_qualification_and_actual_request=True))
print('E906 ten mechanics adapters written; source metadata not accessed.')
