from pathlib import Path
import sys,hashlib
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import local,write,now
p=R/'tools/qualify_E896.py';b=p.read_bytes();a=local('results/E896/pre_freeze_editions/qualify_E896_before_parent_fix.py.bin');a.parent.mkdir(parents=True,exist_ok=True);a.open('xb').write(b)
assert not local('results/E896/v1/qualification').exists()
s=b.decode('utf8').replace("BASE+'/qualification", "BASE+'/qualification_v2").replace('D.mkdir(exist_ok=False)','D.mkdir(parents=True,exist_ok=False)')
p.write_bytes(s.encode('utf8'))
write('data/metadata/E896_qualification_parent_refinement.json',dict(utc=now(),old_source_path=a.relative_to(R).as_posix(),old_SHA256=hashlib.sha256(b).hexdigest(),new_SHA256=hashlib.sha256(s.encode()).hexdigest(),original_failure='FileNotFoundError before fixture execution; parent v1 absent',old_qualification_directory_absent=True,new_qualification_directory='results/E896/v1/qualification_v2',scientific_normalization_transfer_and_projection_code_unchanged=True,no_network_or_actual_source_read=True))
print('Preserved pre-source fixture parent failure; new qualification_v2 only')
