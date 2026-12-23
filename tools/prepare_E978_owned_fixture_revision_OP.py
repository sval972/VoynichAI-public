from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
assert not(R/'data/metadata/E978_stage_manifest.json').exists()
folder=R/'results/E978/prequalification';folder.mkdir(parents=True,exist_ok=False);changes=[]
for name in ['tools/E978_blob_csv_cases.txt','tools/qualify_E978.py']:
 p=R/name;b=p.read_bytes();old=sha(name);(folder/(p.name+'.initial-unrun')).open('xb').write(b);s=b.decode();needle="x['content'].replace('YQ','Yg',1)";assert s.count(needle)==1;s=s.replace(needle,"'A'+x['content'][1:]");s=s.replace("'base64 missing padding'","'base64 truncated encoding'");p.write_bytes(s.encode());changes.append(dict(path=name,old_SHA256=old,new_SHA256=sha(name)))
write('data/metadata/E978_owned_fixture_revision.json',dict(utc=now(),changes=changes,before_manifest_qualification_freeze_or_source=True,initial_unrun_editions_preserved=True,reason='A negative fixture replacement substring need not occur; change first encoded character deterministically. Rename truncated-encoding case precisely.',scientific_criteria_unchanged=True))
print('E978 unrun owned negative fixture made deterministic; first editions preserved before qualification or source.')
