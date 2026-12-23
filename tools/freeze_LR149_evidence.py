from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR149_io import *
from tools.LR149_policy import tool_text,plan,check_observation
verify();reg=read('data/metadata/LR149_preregistration.json');ret=read(B+'/00_record_return.json');intent=read(B+'/00_record_intent.json');s,w=tool_text(ret['tool_result']);d=read(B+'/manual_record_observations.json');assert plan(intent['args']) and ret['args']==reg['open_arguments']==intent['args']
if s is None:
    assert d['unsupported_tool_shape'] is True
else:assert d['unsupported_tool_shape'] is False
gates=check_observation(s,d);out=dict(utc=now(),scope_closed=True,gates=gates,wrapper=w,actual_managed_calls=1,searches_or_followups=0,raw_source_sha256=sha(B+'/00_record_return.json'),no_pointer_follow=True,no_original_manuscript_or_rules_read=True)
write(B+'/ledger.json',out);paths=[p.relative_to(R).as_posix() for p in (R/B).glob('*') if p.is_file()]
write('results/LR149/v1/evidence_freeze.json',dict(utc=now(),ledger=out,bindings={p:sha(p) for p in paths}));print(json.dumps(out))
