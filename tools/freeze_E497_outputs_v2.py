from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E497_preregistration.json');c=load('data/metadata/E497_fixture_correction_v2.json');verify_bindings(p['bindings']);verify_bindings(c['bindings']);binding=Path('data/metadata/E497_output_binding_v2.json');assert not binding.exists()
source=Path('tools/verify_E497_forward.py').read_text(encoding='utf8');entry=Path('tools/verify_E497_forward_v2.py');assert not entry.exists();entry.write_text(source.replace('E497_output_binding_v1','E497_output_binding_v2').replace('results/E497/v1','results/E497/v2'),encoding='utf8')
paths=[q.as_posix() for root in ['results/E497/v1','results/E497/v2'] for q in Path(root).iterdir() if q.is_file()]+[entry.as_posix()]
dump(binding,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),bindings={s:sha(s) for s in paths},before_independent_audit=True,failed_v1_fixture_preserved=True,fixture_correction=c['bindings']))
