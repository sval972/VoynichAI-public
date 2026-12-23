from pathlib import Path
from datetime import datetime,timezone
import sys
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings,check_guard
verify_bindings(load('data/metadata/LR067_preregistration.json')['bindings']);check_guard('LR067_DIRECT_PUBLIC_CATALOG_DELIVERY');out=Path('results/LR067/v1');rows=load(out/'request_receipts.json');assert len(rows)==1;row=rows[0];body=Path(row['body_path']).read_text(encoding='utf8');clause='<title>Making sure you&#39;re not a bot!</title>';assert row['http_status']==200 and clause in body and 'id="anubis_challenge"' in body
dump(out/'documentary_role_decision.json',dict(status='NOT_READY_SOURCE_ACCESS',reason='HTTP_200_DELIVERED_ANUBIS_CHALLENGE_NOT_CATALOG',selected_leaf=None,canvas_id=None,support_body_path=row['body_path'],diagnostic_clause=clause,diagnostic_clause_is_not_catalog_evidence=True,images=0,views=0,H012_native_comparison='UNTESTED',no_challenge_execution_or_subordinate_request=True,prior_LR066_failures_and_E593_closed_views_preserved=True))
p=Path('data/metadata/LR067_output_freeze.json');assert not p.exists();paths=[s.as_posix() for s in out.iterdir() if s.is_file()]+[s.as_posix() for s in Path('literature/raw/LR067').iterdir() if s.is_file()];dump(p,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_independent_delivery_audit=True,bindings={s:sha(s) for s in paths}))
