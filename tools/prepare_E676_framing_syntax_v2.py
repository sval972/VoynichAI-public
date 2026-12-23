from pathlib import Path
from datetime import datetime,timezone
import sys,ast
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/E676_framing_freeze.json')['bindings']);g=load('logs/storage_resume_2026_10_03/E676_DOCUMENTARY_TABLE_FRAMING_guard.json');assert g['worker_returncode']==1 and not g['storage_events'] and not g['stop_reason'];assert not Path('results/E676/v1/FRAMING').exists()
old=Path('tools/frame_E676_paper_tables.py').read_text(encoding='utf8');assert old.count('decoded_bytes=len(stream.get_data()))))')==1;fixed=old.replace('decoded_bytes=len(stream.get_data()))))','decoded_bytes=len(stream.get_data())))');ast.parse(fixed)
new=Path('tools/frame_E676_paper_tables_v2.py');assert not new.exists();new.write_text(fixed,encoding='utf8');paths=['tools/prepare_E676_framing_syntax_v2.py',new.as_posix(),'logs/storage_resume_2026_10_03/E676_DOCUMENTARY_TABLE_FRAMING_guard.json','logs/storage_resume_2026_10_03/E676_DOCUMENTARY_TABLE_FRAMING.log'];p=Path('data/metadata/E676_syntax_repair_v2.json');assert not p.exists();dump(p,dict(utc=datetime.now(timezone.utc).isoformat(),bindings={x:sha(x) for x in paths},original_frozen_syntax_error_preserved=True,before_any_source_framing_or_table_views=True,repair='Remove one unmatched parenthesis; ast.parse passes; no method/source change'))
