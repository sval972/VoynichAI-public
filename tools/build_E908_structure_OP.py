"""Exact scientific-method adapters, prospective caps, no source format parse."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E908_preregistration.json').is_file()
f=read('data/metadata/E851_code_freeze.json');rows=[]
names=['E851_contract.py','E851_reference.py','E851_metadata_worker.py','E851_verify.py',
 'run_E851.py','E851_reader.py','qualify_E851_v2.py','qualify_E851_final_branches.py',
 'prepare_E851_reading.py','record_E851_reading.py']
changes=[('E851','E908'),('512','2048'),('513','2049'),('50000','200000'),
 ('131072','1048576'),('131073','1048577'),('128*1024','1024*1024'),('229','1096')]
for name in names:
 old='tools/'+name;assert sha(old)==f['bindings'][old],old
 s=local(old).read_text(encoding='utf8')
 for a,b in changes:s=s.replace(a,b)
 target='tools/'+name.replace('E851','E908').replace('qualify_E908_v2.py','qualify_E908.py')
 ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=old,source_SHA256=sha(old),target=target,initial_adapter_SHA256=sha(target)))
write('data/metadata/E908_implementation_derivation.json',dict(utc=now(),origin='data/metadata/E851_code_freeze.json',
 origin_SHA256=sha('data/metadata/E851_code_freeze.json'),files=rows,
 transformations=[dict(before=a,after=b)for a,b in changes],
 old_source_failures_and_closed_views_unchanged=True,
 qualification_subtree_v2_is_inherited_name_not_new_failure=True,
 prospective_caps_from_known_imagecount_not_actual_parse=True,
 final_release_binds_final_preaccess_revisions=True,no_source_format_parse=True))
print('E908 ten new-scope independent metadata method adapters written; no source parse.')
