"""Preserve failed first preparation; version only path API and guard references."""
from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers import registration_commit
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E611_preregistration.json');verify_bindings(p['bindings']);g=load('logs/storage_resume_2026_10_03/E611_EIGHTEEN_INPUT_PREPARATION_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and g['stop_reason'] is None;assert "AttributeError: 'str' object has no attribute 'write_text'" in Path('logs/storage_resume_2026_10_03/E611_EIGHTEEN_INPUT_PREPARATION.log').read_text(encoding='utf8');assert not Path('data/metadata/E611_input_freeze.json').exists()
sources={};new=[]
for original,target in [('tools/E611_eighteen_support.py','tools/E611_eighteen_support_v2.py'),('tools/run_E611_ordinary.py','tools/run_E611_ordinary_v2.py'),('tools/run_E611_UD.py','tools/run_E611_UD_v2.py'),('tools/freeze_E611_eighteen.py','tools/freeze_E611_eighteen_v2.py'),('tools/verify_E611_eighteen.py','tools/verify_E611_eighteen_v2.py')]:
    s=Path(original).read_text(encoding='utf8');t=s.replace("'E611_EIGHTEEN_INPUT_PREPARATION'","'E611_EIGHTEEN_INPUT_PREPARATION_V2'").replace('from tools.E611_eighteen_support import','from tools.E611_eighteen_support_v2 import').replace("dump('data/metadata/E611_input_freeze.json',","dump(Path('data/metadata/E611_input_freeze.json'),");assert t!=s;dest=Path(target);assert not dest.exists();dest.write_text(t,encoding='utf8');sources[original]=sha(original);new.append(target)
paths=new+['tools/complete_E611_preparation_v2.py','tools/amend_E611_path_api_v2.py','logs/storage_resume_2026_10_03/E611_EIGHTEEN_INPUT_PREPARATION.log','logs/storage_resume_2026_10_03/E611_EIGHTEEN_INPUT_PREPARATION_guard.json']+[x.as_posix() for x in Path('results/E611/v1').iterdir() if x.is_file()];m=Path('data/metadata/E611_path_api_amendment_v2.json');assert not m.exists();dump(m,dict(created_utc=datetime.now(timezone.utc).isoformat(),reason='Output helper requires pathlib.Path; all prepared data existed before receipt-only failure',before_fresh_cipher_search=True,original_sources_unchanged=sources,bindings={x:sha(x) for x in paths},no_model_evidence_or_parameter_change=True,prepared_data_not_regenerated=True));registration_commit('E611V2',paths+[m.as_posix()],'Preserve E611 preparation receipt failure and freeze path-only versioned repair')
