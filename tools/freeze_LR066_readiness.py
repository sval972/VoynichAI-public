from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
verify_bindings(load('data/metadata/LR066_preregistration.json')['bindings']);out=Path('results/LR066/v1');out.mkdir(parents=True,exist_ok=False)
ledger=[dict(attempt=1,url='https://south-asian.bodleian.ox.ac.uk/catalog/manuscript_00162',snapshot='literature/raw/LR066_catalog_open.json',outcome='TOOL_INACCESSIBLE'),dict(attempt=2,url='https://digital.bodleian.ox.ac.uk/objects/f6e2a7fa-dba5-44fc-accb-3d376ea29106/',snapshot='literature/raw/LR066_object_open.json',outcome='TOOL_TIMEOUT')];dump(out/'request_ledger.json',ledger);dump(out/'documentary_role_decision.json',dict(status='NOT_READY_SOURCE_ACCESS',selected_leaf=None,supporting_primary_text_clause=None,manifest_canvas_match=None,page_open_attempts=2,image_requests=0,manual_views=0,E593_original_ornament_and_exhausted_budget_unchanged=True,H012_native_comparison_still_untested=True,no_language_inference=True));p=Path('data/metadata/LR066_output_freeze.json');assert not p.exists();paths=[r['snapshot'] for r in ledger]+[s.as_posix() for s in out.iterdir() if s.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_byte_budget_audit=True,bindings={s:sha(s) for s in paths},snapshots_are_parsed_tool_representations_not_raw_HTTP=True))
