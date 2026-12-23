from pathlib import Path
import sys
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
old='tools/qualify_E1063.py';s=(R/old).read_text();root="root=io.BASE+'/qualification';io.local(root).mkdir(parents=True,exist_ok=False)";assert s.count(root)==1;s=s.replace(root,"root=io.BASE+'/qualification/v2';io.local(root).mkdir(parents=True,exist_ok=False)")
needle=" a=flow(i,fault=fault);assert a['all_owned_children_ended']and(a['P0']=='PASS_SCOPED_PROVENANCE')is(fault is None)\n if fault is None:assert a['primary']is True and a['projection']['item_count']==1"
assert s.count(needle)==1
s=s.replace(needle," a=flow(i,fault=fault);assert a['all_owned_children_ended']\n if fault is None:assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['primary']is True and a['projection']['item_count']==1\n elif fault.endswith(':disagreement'):assert a['P0']=='PASS_SCOPED_PROVENANCE'and a['status']=='WITNESS_DISAGREEMENT'and a['primary']is None and a['projection']is None and a['complete_ledgers_identical']is False\n else:assert a['P0']!='PASS_SCOPED_PROVENANCE'")
new='tools/qualify_E1063_v2.py';(R/new).open('x',encoding='utf8',newline='\n').write(s)
write('data/metadata/E1063_qualification_v1_failure.json',dict(utc=now(),stage='OWNED_DISAGREEMENT_FAULT_EXPECTATION',original_qualifier=old,original_SHA256=sha(old),original_guard='logs/storage_resume_2026_10_03/OP_E1063_qualification_v1_guard.json',original_guard_SHA256=sha('logs/storage_resume_2026_10_03/OP_E1063_qualification_v1_guard.json'),reason='controller preserves P0 scoped provenance and marks witness disagreement scientific unassessed; owned test incorrectly expected P0 failure',new_qualifier=new,new_SHA256=sha(new),driver_transport_selectors_unchanged=True,actual_source_requests=0,actual_actors_started=0,failed_owned_fixtures_preserved=True))
print('E1063 original owned disagreement expectation failure retained; v2 accepts only explicit unassessed technical nonpass.')
