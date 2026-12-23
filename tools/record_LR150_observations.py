from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR150_io import *
from tools.LR150_policy import tool_text,parse,assess
verify();s,w=tool_text(read(B+'/00_return.json')['tool_result']);p=parse(s)
assert p['status']=='KNOWN_COMBINED_NO_RESULTS' and p['candidates']==[]
d=dict(utc=now(),partial=False,contexts=[],wrapper=w,zero_opens=True,single_observer=True,source_or_rules_admitted=False,observations=['The single combined call returned an explicit empty-search result for the two fixed institutional queries. No candidate URL was supplied.'],limitations=['No per-query count, complete catalogue coverage, institution holding absence or source nonexistence can be inferred.','Search-service interpretation/indexing remain unverified.'],unknowns=['Mentz1912operative rules, actual holding/delivery and57/67citation remain unresolved.'],query_family_closed=True,closed_SLUB_Bavarian_Archive_families_unchanged=True,no_Voynich_body_or_values_admitted=True)
d['decision']=assess(s,d);assert d['decision']['P1']=='NOT_READY' and d['decision']['selected']==[]
write(B+'/observations.json',d);print(json.dumps(dict(P1=d['decision']['P1'],candidates=0,selected=[],opens=0,query_family_closed=True)))
