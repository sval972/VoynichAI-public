from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
stage=sys.argv[1];assert stage in ['qualification','pair'];verify_bindings(load('data/metadata/E547_preregistration.json')['bindings']);check_guard('E547_FIXED_COMPARISON_QUALIFICATION' if stage=='qualification' else 'E547_FIXED_PRIMARY_NATIVE_PAIR');root='results/E547/qualification' if stage=='qualification' else 'results/E547/native_pair';target=Path(f'data/metadata/E547_{stage}_output_binding.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_audit=True,bindings={s.as_posix():sha(s) for s in Path(root).rglob('*') if s.is_file()}))
