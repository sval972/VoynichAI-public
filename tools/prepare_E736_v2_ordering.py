from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,sha
source=Path('tools/run_E736_root_diagnostic.py').read_text(encoding='utf8')
changes=[('from src.statistics.root_branching_diagnostic import root_rows,profile','from src.statistics.root_branching_diagnostic_v2 import root_rows,profile'),('from tests.test_root_branching_diagnostic import TestRootBranchingDiagnostic','from tests.test_root_branching_diagnostic_v2 import TestRootBranchingDiagnosticV2 as TestRootBranchingDiagnostic'),('E736_code_freeze.json','E736_code_freeze_v2.json'),("Path('results/E736/v1')","Path('results/E736/v2')")]
for old,new in changes:assert source.count(old)==1;source=source.replace(old,new)
p=Path('tools/run_E736_root_diagnostic_v2.py');assert not p.exists();p.write_text(source,encoding='utf8')
paths=['src/statistics/root_branching_diagnostic.py','src/statistics/root_branching_diagnostic_v2.py','src/statistics/inverse_word_junction.py','tests/test_root_branching_diagnostic.py','tests/test_root_branching_diagnostic_v2.py','tools/run_E736_root_diagnostic.py',p.as_posix(),'tools/prepare_E736_v2_ordering.py','logs/E736_v1_ordering_failure.md']
p=Path('data/metadata/E736_code_freeze_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),reason='Registered-order correctness repair; same rows and counts, no new search',before_v2_outcomes=True,bindings={q:sha(q) for q in paths}))
