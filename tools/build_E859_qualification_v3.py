from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E844_io import read,write,sha,now
g=read('logs/storage_resume_2026_10_03/E859_qualification_v2_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason']
root=R/'results/E859/v1/source_free_failure_v2';root.mkdir();rows=[]
for p in [*(R/'tools').glob('*E859*'),R/'logs/storage_resume_2026_10_03/E859_qualification_v2.log',R/'logs/storage_resume_2026_10_03/E859_qualification_v2_guard.json']:
 if not p.is_file():continue
 dest=root/p.name;dest.open('xb').write(p.read_bytes());rows.append(dict(source=p.relative_to(R).as_posix(),preserved=dest.relative_to(R).as_posix(),SHA256=sha(dest.relative_to(R))))
src='tools/qualify_E859_v2.py';dest='tools/qualify_E859_v3.py';s=(R/src).read_text(encoding='utf8').replace("'/qualification/v2'","'/qualification/v3'").replace("'/qualification_v2.json'","'/qualification_v3.json'").replace("rs[0][key]=value","rs[next(i for i,r in enumerate(rs) if r['name']==fixed[0]['path'])][key]=value").replace("rs.append(copy.deepcopy(rs[0]))","rs.append(copy.deepcopy(next(r for r in rs if r['name']==fixed[0]['path'])))")
(R/dest).open('xb').write(s.encode());write('data/metadata/E859_source_free_failure_v2.json',dict(utc=now(),cause='Negative fixture mutated inventory row0 METADATA instead of targeted code member; extractors correctly ignored irrelevant row; assertion exposed fixture targeting error',actual_source_module_workers=0,actual_module_views=0,no_actual_P0_partial_added=True,preserved_code_and_guard=rows,source=src,source_SHA256=sha(src),destination=dest,destination_SHA256=sha(dest),prospective_fix='v3 negatives select fixed module path explicitly; full requalification required'))
for p in ['data/metadata/E859_code_freeze.json','results/E859/v1/run','results/E859/v1/independent_audit.json']:assert not (R/p).exists()
print('Original v2 failure preserved; v3 fixture path selection corrected before source')
