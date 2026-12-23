from pathlib import Path
import sys,json
sys.path.insert(0,str(Path(__file__).resolve().parents[1]))
from tools.LR143_io import R,BASE,read,write,verify,now,sha
from tools.LR143_policy import tool_text,parse,shared_stop,url_host,validate,span
verify();reg=read('data/metadata/LR143_preregistration.json');search=read(BASE+'/00_search_return.json');searchtext,_=tool_text(search['tool_result']);selection=read(BASE+'/candidate_decisions.json');pure=parse(searchtext)
assert all(selection[k]==v for k,v in pure.items());urls=[selection['candidates'][i]['url'] for i in selection['selected']]
calls=[dict(kind='search',index=-1,args=reg['search_arguments'],intent=BASE+'/00_search_intent.json',response=BASE+'/00_search_return.json')];decisions=[];previous_block=shared_stop(searchtext)
for i in range(2):
    stem=f'{i+1:02d}_holding';response=BASE+'/'+stem+'_return.json'
    if not (R/response).exists():break
    assert i<len(urls) and not previous_block
    raw=read(response);t,_=tool_text(raw['tool_result']);d=read(BASE+'/'+stem+'_decision.json');assert d['index']==i and d['shared_block']==shared_stop(t)
    assert type(d['readable']) is bool and type(d['catalogue_identity_supported']) is bool and type(d['volume2_explicit']) is bool and not d['full_volume_read']
    if d['readable']:assert not d['shared_block'] and url_host(d['actual_resolved_url']) is not None
    assert d['anchors']
    for a in d['anchors']:assert span(t,a['literal'],a['start'])=={k:a[k] for k in ['start','end','literal']}
    calls.append(dict(kind='holding',index=i,args=dict(open=[dict(ref_id=urls[i])],response_length='long'),intent=BASE+'/'+stem+'_intent.json',response=response,decision=BASE+'/'+stem+'_decision.json'))
    decisions.append(d);previous_block=d['shared_block']
assert len(calls)-1==len(urls) or previous_block
assert validate(calls,reg['search_arguments'],urls)
P1='PRIMARY_HOLDING_METADATA_ONLY' if any(d['readable'] for d in decisions) else 'NOT_READY'
P2='VOLUME2_SCAN_LEAD_ONLY' if any(d['readable'] and d['catalogue_identity_supported'] and d['volume2_explicit'] for d in decisions) else 'NOT_READY'
ledger=dict(utc=now(),calls=calls,selected_URLs=urls,decisions=decisions,scope_closed=True,gates=dict(P1=P1,P2=P2,full_catalogue_read=False,manuscript_folio_range=False),combined_pool_not_perquery=True,no_destination_image_or_manuscript_body=True,old_routes_closed=True)
write(BASE+'/ledger.json',ledger)
paths=[p.relative_to(R).as_posix() for p in (R/BASE).rglob('*') if p.is_file()]
write('results/LR143/v1/evidence_freeze.json',dict(utc=now(),scope_closed=True,ledger=ledger,bindings={p:sha(p) for p in paths}))
print(json.dumps(dict(calls=len(calls),holding_opens=len(decisions),P1=P1,P2=P2)))
