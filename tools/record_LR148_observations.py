from pathlib import Path
import json,sys
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR148_io import *
from tools.LR148_policy import tool_text,parse,assess,span
verify();s,w=tool_text(read(B+'/00_return.json')['tool_result']);p=parse(s)
assert p['status']=='COMPLETE_HEADERS' and len(p['candidates'])==25 and not any(c['decision']['automatic_fields_eligible'] for c in p['candidates'])
contexts=[]
for c in p['candidates']:
 contexts.append(dict(index=c['index'],state='CITATION_ONLY',anchors=[span(s,c['title'],c['start'])],
 reason='Returned title describes commentary, author, exhibition, thesis, list or another work, not a direct catalogue record for the target book; frozen automatic host/title fields fail independently.'))
d=dict(utc=now(),partial=False,contexts=contexts,wrapper=w,zero_opens=True,single_observer=True,source_or_rules_admitted=False,
 observations=['All25 returned headers are retained in order; none passes frozen automatic host/title fields.',
 'Two Folgerpedia exhibition snippets name the Willis title and STC25744a, but that host is outside the frozen allowlist and the titles are exhibitions.',
 'One scholarly search excerpt distinguishes anonymous1602 from a named revised1617 edition; this is an unverified bibliographic lead, not physical-edition admission.'],
 limitations=['Combined response gives no per-query independent counts or completeness proof.',
 'A restrictive direct-catalogue selector misses relevant institutional exhibition leads; no host/title gate is repaired after exposure.',
 'All sources are documentary DEVELOPMENT, including derivative material; no rules adopted from blog/wiki/search snippets.'],
 unknowns=['First-edition authorship/title-page attribution and complete operational rules remain unverified.',
 'No full literal alphabet/two worked derivations or complete encoder admitted.'],
 incidental_leads=[],no_Voynich_body_or_values_admitted=True)
for n in [4,11]:
 c=p['candidates'][n];lit=c['url'];a=s.index(lit,c['start'],c['end'])
 d['incidental_leads'].append(dict(candidate=n,URL=lit,URL_span=span(s,lit,a),source_role='Institutional exhibition SEARCH METADATA only; excluded by frozen host/title fields',callnumber_search_claim='STC 25744a',does_not_repair_formal_gate=True))
d['decision']=assess(s,d);assert d['decision']['selected']==[] and d['decision']['P1']=='NOT_READY'
write(B+'/observations.json',d);print(json.dumps(dict(candidates=25,selected=[],incidental_Folger_leads=2,P1='NOT_READY',opens=0)))
