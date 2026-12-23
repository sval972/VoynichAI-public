"""Record the single supplied denial; no follow-up or source access."""
from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR146_io import *
from tools.LR146_policy import tool_text,span,stop
verify();s,w=tool_text(read(B+'/00_record_return.json')['tool_result'])
assert type(s) is str and 'Access Denied: error code 9e4edb5b6b850c41.' in s
anchors=[]
for role,literal in [('DENIAL','Access Denied: error code 9e4edb5b6b850c41.'),('PROTECTION','Protected by'),('VERSION','This website is running Anubis version `1.25.0`.')]:
 anchors.append(dict(role=role,**span(s,literal,s.index(literal))))
d=dict(utc=now(),unsupported_tool_shape=False,shared_stop=stop(s),readable=False,
 explicit_wrong_identity=False,partial_coverage=False,explicit_ZDB_identifier=False,
 periodical_catalogue_purpose=False,public_search_or_documentation_context=False,
 public_pointer_literal=None,original_manuscript_or_rules_read=False,anchors=anchors,
 manual_refusal_observed=True,manual_stop_without_retry=True,
 automated_shared_stop_pattern_did_not_match_plain_Access_Denied=not stop(s),
 no_HTTP_status_inferred_from_managed_rendering=True,
 observations=['The supplied representation explicitly says Access Denied and names Anubis protection.',
 'No catalogue identity, purpose, holdings, search form or relevant documentation pointer is supplied.'],
 inferences=['The scoped request cannot establish a public catalogue navigation route.'],
 unknowns=['Actual HTTP status and wider public catalogue availability are unknown.',
 'The missing Mentz edition and serial57/67 conflict remain unresolved.'],
 source_role='Constructed-root documentary DEVELOPMENT; denial only',single_observer=True)
write(B+'/manual_record_observations.json',d)
print(json.dumps(dict(manual_refusal=True,automated_shared_stop=d['shared_stop'],anchors=len(anchors),no_followup=True)))
