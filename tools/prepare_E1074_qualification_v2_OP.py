from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now,read
g=read('logs/storage_resume_2026_10_03/OP_E1074_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
assert not(R/'data/metadata/E1074_qualification.json').exists()and not(R/'data/raw/external_methods/E1074').exists()
old=['tools/qualify_E1074.py','tools/E1074_owned_factory.py','logs/storage_resume_2026_10_03/OP_E1074_qualification_v1.log','logs/storage_resume_2026_10_03/OP_E1074_qualification_v1_guard.json']
old += [p.relative_to(R).as_posix()for p in(R/'results/E1074/v1/qualification').rglob('*')if p.is_file()]
write('data/metadata/E1074_owned_qualification_v1_failure.json',dict(utc=now(),status='FINAL_BOOKKEEPING_MISSING_CLARIFICATION_REFERENCE',actual_source_requests=0,old_files_preserved={p:sha(p)for p in old},correction='Fresh nested owned rerun binds unchanged E1073 clarification, no scientific change.'))
text=(R/'tools/qualify_E1074.py').read_text().replace("root=io.BASE+'/qualification'","root=io.BASE+'/qualification/v2'").replace('tools/E1074_owned_factory.py','tools/E1074_owned_factory_v2.py').replace('data/metadata/E1074_text_API_scope_clarification.json','data/metadata/E1073_text_API_scope_clarification.json')
(R/'tools/qualify_E1074_v2.py').open('x',encoding='utf8',newline='\n').write(text)
text=(R/'tools/E1074_owned_factory.py').read_text().replace('/qualification/','/qualification/v2/')
(R/'tools/E1074_owned_factory_v2.py').open('x',encoding='utf8',newline='\n').write(text)
path=R/'tools/E1074_lifecycle.py';text=path.read_text();assert text.count("io.guard('OP_E1074_qualification_v1')")==1;path.write_text(text.replace("io.guard('OP_E1074_qualification_v1')","io.guard('OP_E1074_qualification_v2')"),encoding='utf8',newline='\n')
print('E1074 original owned qualification failure/fixtures preserved; v2 uses correct existing clarification and fresh nested fixtures.')
