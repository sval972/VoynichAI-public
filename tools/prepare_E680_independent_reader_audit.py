from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E678_audit_code_freeze.json')['bindings']);old=Path('tools/verify_E678_supplied_reader.py').read_text(encoding='utf8');new=old.replace('E678','E680')
before="['preregistration','code_freeze','qualification_freeze','source_code_freeze','source_output_freeze','evaluation_output_freeze','audit_code_freeze']";after="['preregistration','code_freeze','qualification_freeze','bridge_code_freeze','bridge_output_freeze','runtime_adapter_v2','source_code_freeze','source_output_freeze','evaluation_output_freeze','baseline_output_freeze','audit_code_freeze']";assert new.count(before)==1;new=new.replace(before,after)
new=new.replace("['E680_SUPPLIED_READER_QUALIFICATION','E680_SOURCE_ONLY_LATTICES','E680_FROZEN_LITERAL_ANSWER_COMPARISON']","['E678_SUPPLIED_READER_QUALIFICATION','E680_ALIAS_EXTENSION_QUALIFICATION','E680_SOURCE_ONLY_LATTICES','E680_FROZEN_LITERAL_ANSWER_COMPARISON','E680_BASELINE_PAIRED_COMPARISON']")
new=new.replace("q=read('results/E680/v1/QUALIFICATION/all_cases.jsonl.gz')","q=read('results/E678/v1/QUALIFICATION/all_cases.jsonl.gz')")
start=new.index("bridge=load('results/E676");end=new.index("sources=read(",start);new=new[:start]+"key=load('results/E680/v1/BRIDGE/supplied_code_relation.json');assert key==load('results/E680/v1/SOURCE/supplied_code_relation.json') and len(key)==77\n"+new[end:]
p=Path('tools/verify_E680_supplied_reader.py');assert not p.exists();ast.parse(new);p.write_text(new,encoding='utf8');paths=[p.as_posix(),'tools/prepare_E680_independent_reader_audit.py','tools/verify_E678_supplied_reader.py','tools/E680_independent_bridge.py','tools/verify_E680_bridge_and_baseline.py'];[ast.parse(Path(p).read_text(encoding='utf8')) for p in paths];f=Path('data/metadata/E680_audit_code_freeze.json');assert not f.exists();dump(f,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},before_independent_audits=True,reader_auditor_reuses_original2048cases_binds_new_source_relation_and_separate1024alias_audit=True,no_producer_reader_extension_or_matcher_imports=True))
