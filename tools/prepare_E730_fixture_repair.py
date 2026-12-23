from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
old=Path('tools/run_E730_compiler.py');dest=Path('tools/run_E730_compiler_v2.py');assert not dest.exists()
t=old.read_text(encoding='utf8')
for a,b in [('from tests.test_source_rule_components import','from tests.test_source_rule_components_v2 import'),('E730_code_freeze.json','E730_code_v2_freeze.json'),("results/E730/v1","results/E730/v2")]:
    assert t.count(a)==1,(a,t.count(a));t=t.replace(a,b)
dest.write_text(t,encoding='utf8')
dump(Path('logs/E730_v1_fixture_failure.json'),dict(utc=datetime.now(timezone.utc).isoformat(),cause='Unsupported-row fixture replaced the first matching token row in an earlier unselected script table; parser correctly ignored that table. Fixture must target IAST explicitly.',original='results/E730/v1/scientific_tests.json',original_tests=32,original_failures=1,original_production_code_changed=False,original_failed_files_preserved=True,new_outcome_directory='results/E730/v2'))
paths=['src/corpus/source_sound_lexer.py','src/statistics/source_sandhi_rules.py','tests/test_source_rule_components.py','tests/test_source_rule_components_v2.py',dest.as_posix(),'tools/prepare_E730_fixture_repair.py']
p=Path('data/metadata/E730_code_v2_freeze.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),before_repaired_qualification=True,scientific_algorithm_unchanged=True,bindings={p:sha(p) for p in paths}))
