from pathlib import Path
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load
guard=load('logs/storage_resume_2026_10_03/E377_known_cases_constructor_v1_guard.json');assert guard['worker_returncode']==1 and not guard['storage_events'] and not guard['stop_reason']
assert not Path('results/E377').exists() and not Path('data/metadata/E377_case_freeze.json').exists()
old=Path('tools/construct_and_freeze_E377_cases.py').read_text(encoding='utf-8');needle="with gzip.open(reg['source_lexicon'],'rt',encoding='utf-8') as f:source=[json.loads(l) for l in f]";assert old.count(needle)==1
replacement=needle+"\nsource=[r for r in source if r['view'] in reg['views']] # Exact registered header projection; other source views remain in immutable raw archive."
new=old.replace(needle,replacement);needle2="reg=load('data/metadata/E377_preregistration.json');verify_bindings(reg['bindings'])";assert new.count(needle2)==1;new=new.replace(needle2,needle2+";amend=load('data/metadata/E377_source_view_amendment.json');verify_bindings(amend['bindings'])")
p=Path('tools/construct_and_freeze_E377_cases_v2.py');assert not p.exists();p.write_text(new,encoding='utf-8')
old=Path('tools/verify_E377_known_lexical.py').read_text(encoding='utf-8');needle="for row in raw:";assert old.count(needle)==1
new=old.replace(needle,"raw=[row for row in raw if row['view'] in reg['views']] # Same declared source-header projection, no word changes.\n"+needle).replace("E377_known_cases_constructor_v1","E377_known_cases_constructor_v2")
needle2="reg=load('data/metadata/E377_preregistration.json');freeze=load('data/metadata/E377_case_freeze.json');verify_bindings(reg['bindings']);verify_bindings(freeze['bindings'])";assert new.count(needle2)==1;new=new.replace(needle2,needle2+";amend=load('data/metadata/E377_source_view_amendment.json');verify_bindings(amend['bindings'])")
p=Path('tools/verify_E377_known_lexical_v2.py');assert not p.exists();p.write_text(new,encoding='utf-8')
print('E377 v2 exact source-header projection adapters prepared; no construction/solver run')
