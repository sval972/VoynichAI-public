"""New-scope adapters of independently qualified full-frame methods, no source pixels."""
from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
assert local('data/metadata/E909_preregistration.json').exists()
f=read('data/metadata/E852_code_freeze.json')
names=['E852_contract.py','E852_reference.py','E852_png_worker.py','E852_verify.py',
 'E852_reading.py','E852_view_intent.py','run_E852.py','record_E852_observation.py',
 'qualify_E852.py','qualify_E852_bounds.py']
edits=[('E852','E909'),('E851','E908'),
 ('predicted_PDF6_has_complete_HIGH_title','complete_HIGH_title_in_fixed_window'),
 ("x['PDF_page']==6 and x['role']=='TITLE'","x['role']=='TITLE'"),
 ("ref['PDF_page']==6 and ref['role']=='TITLE'","ref['role']=='TITLE'")]
rows=[]
for name in names:
 old='tools/'+name;assert sha(old)==f['bindings'][old],old
 s=local(old).read_text(encoding='utf8')
 for a,b in edits:s=s.replace(a,b)
 target='tools/'+name.replace('E852','E909');ast.parse(s)
 with local(target).open('xb')as out:out.write(s.encode('utf8'))
 rows.append(dict(source=old,source_SHA256=sha(old),target=target,initial_adapter_SHA256=sha(target)))
write('data/metadata/E909_implementation_derivation.json',dict(utc=now(),origin='data/metadata/E852_code_freeze.json',
 origin_SHA256=sha('data/metadata/E852_code_freeze.json'),files=rows,
 transformations=[dict(before=a,after=b)for a,b in edits],
 no_old_PDF6_title_prediction_carried=True,independent_E908_PDF_geometry_only=True,
 E908_failed_cross_file_alignment_gate_unchanged=True,old_sources_failures_and_windows_unchanged=True,
 final_release_binds_final_preaccess_revisions=True,no_actual_render_views_or_new_source_parse=True))
print('E909 ten method adapters written; no source render/view.')
