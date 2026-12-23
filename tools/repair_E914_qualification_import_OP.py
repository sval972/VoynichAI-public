from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import read,write,sha,local,now
g=read('logs/storage_resume_2026_10_03/OP_E914_qualification_v1_guard.json');assert g['worker_returncode']==1 and not g['stop_reason']and not g['storage_events']
assert not local('results/E914/v1/qualification').exists()and not local('results/E914/v1/raw').exists()
p='tools/qualify_E914.py';old=local(p).read_bytes();saved='tools/qualify_E914_v1_import_failure.py.bin'
with local(saved).open('xb')as f:f.write(old)
before=b'from tools.E843_io import owned,WORKER';after=b'from tools.E844_io import owned,WORKER';assert old.count(before)==1
local(p).write_bytes(old.replace(before,after))
write('data/metadata/E914_pre_source_import_repair.json',dict(utc=now(),failed_guard='OP_E914_qualification_v1',
 preserved_script=saved,preserved_SHA256=sha(saved),corrected_script=p,corrected_SHA256=sha(p),
 failure='ImportError: E843_io does not export WORKER',correction='Use E844_io existing owned/WORKER exports',
 before_any_owned_fixture_or_actual_search=True,no_scientific_criterion_or_fixture_changed=True,
 no_new_P0_partial_or_actual_rerun=True))
print('Original pre-fixture import-failure script retained; qualification import corrected only.')
