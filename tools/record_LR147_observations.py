from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR147_io import *
from tools.LR147_policy import tool_text,decision
verify();s,w=tool_text(read(B+'/00_return.json')['tool_result']);assert '(403) Forbidden' in s
a=decision(s);assert a['P1']=='LITERAL_PDF_POINTER_ONLY' and len(a['candidate_occurrences'])==1
d=dict(utc=now(),decision=a,wrapper=w,no_followup=True,source_admitted=False,rules_evaluated=False,
 single_observer=True,managed_failure='(403) Forbidden',response_body_or_book_bytes_admitted=False,
 refused_PDF_route_closed_no_direct_GET_or_alternate_tool=True,
 observations=['The managed click supplied one literal Google Books PDF URI and reported (403) Forbidden.',
 'The supplied query contains a signature; it is preserved exactly, not regenerated or stripped.'],
 inferences=['Only the failed literal pointer is documented; no book container or physical page was admitted.'],
 unknowns=['No complete volume, facsimile content, image geometry, rules or historical encoder verified.',
 'No global source availability conclusion; prior EPUB Cache miss and page-count conflict remain unchanged.'])
write(B+'/observations.json',d);print(json.dumps(dict(P1=a['P1'],failure=d['managed_failure'],no_followup=True)))
