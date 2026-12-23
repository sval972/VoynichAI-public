from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR144_io import *
from tools.LR144_policy import tool_text,parse,stop,gates,validate,span
verify();s,_=tool_text(read(BASE+'/00_search_return.json')['tool_result']);selection=read(BASE+'/candidate_decisions.json');p=parse(s);assert all(selection[k]==v for k,v in p.items())
urls=[p['candidates'][i]['url'] for i in p['selected']];args=read('data/metadata/LR144_preregistration.json')['search_arguments'];calls=[dict(kind='search',args=args,intent=BASE+'/00_search_intent.json',response=BASE+'/00_search_return.json')];d=None
if urls:
    assert not stop(s);raw=read(BASE+'/01_record_return.json');t,_=tool_text(raw['tool_result']);d=read(BASE+'/01_record_decision.json');assert d['shared_stop']==stop(t)
    for key in ['readable','explicit_Arundel165_identifier','relevant_treatise','record_specific_public_pointer']:assert type(d[key]) is bool
    assert not d['original_manuscript_or_rules_read'] and d['anchors']
    for a in d['anchors']:assert span(t,a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']}
    calls.append(dict(kind='record',args=dict(open=[dict(ref_id=urls[0])],response_length='long'),intent=BASE+'/01_record_intent.json',response=BASE+'/01_record_return.json',decision=BASE+'/01_record_decision.json'))
assert validate(calls,args,urls);out=dict(utc=now(),scope_closed=True,calls=calls,selected_URLs=urls,decision=d,gates=gates(p,s,d),no_pointer_follow=True,no_per_query_absence_inference=True)
write(BASE+'/ledger.json',out);paths=[p.relative_to(R).as_posix() for p in (R/BASE).glob('*') if p.is_file()]
write('results/LR144/v1/evidence_freeze.json',dict(utc=now(),ledger=out,bindings={p:sha(p) for p in paths}));print(json.dumps(dict(calls=len(calls),gates=out['gates'])))
