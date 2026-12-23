"""Complete two-implementation origin gate; no network or actual-source reading."""
import copy,json
def typed(value):return json.dumps(value,ensure_ascii=True,sort_keys=True,separators=(',',':'),allow_nan=False)
from tools.E1085_origin_A import project as A
from tools.E1085_origin_B import project as B
def evaluate(inputs):
    records=[]
    for role,fn in [('A',A),('B',B)]:
        original=copy.deepcopy(inputs);work=copy.deepcopy(inputs);projection=None;error=None;status='COMPLETE'
        try:
            projection=fn(work)
            if work!=original:raise ValueError('Origin input mutated')
        except Exception as e:status='CONTRACT_REFUSAL';projection=None;error=type(e).__name__
        records.append(dict(role=role,status=status,projection=projection,private_error_class=error))
    equal=records[0]['status']==records[1]['status']and typed(records[0]['projection'])==typed(records[1]['projection']);projection=records[0]['projection']if equal else None
    ready=equal and projection is not None and projection['proposed_URI_matches']is True and projection['derived_URL']==inputs['expected_derived_URL']
    return dict(status='EXACT_ROOT_REFERENCE_ORIGIN_VERIFIED'if ready else'ROOT_REFERENCE_ORIGIN_NOT_READY',primary=True if ready else None,complete_origin_ledgers_identical=equal,records=records,new_source_requests=0)
def admitted_url(audit,spec):
    assert audit['primary']is True and audit['status']=='EXACT_ROOT_REFERENCE_ORIGIN_VERIFIED'and audit['complete_origin_ledgers_identical']is True
    rows=audit['records'];assert type(rows)is list and len(rows)==2 and [r['role']for r in rows]==['A','B']and all(r['status']=='COMPLETE'for r in rows)and typed(rows[0]['projection'])==typed(rows[1]['projection'])
    p=rows[0]['projection'];origin=spec['origin'];assert p['proposed_URI_matches']is True and p['derived_URL']==p['expected_derived_URL']==origin['expected_derived_URL']==spec['url']
    assert p['literal_supplied_base']==origin['literal_supplied_base']and p['literal_href']==origin['literal_href']and p['parent_index_URL']==origin['parent_index_URL']and p['origin_kind']=='DERIVED_FROM_LITERAL_ROOT_RELATIVE_REFERENCE'and p['percent_decoding_or_source_path_repair']is False and type(p['new_source_requests'])is int and p['new_source_requests']==0
    assert p['raw_HTTPS_authority']==origin['literal_supplied_base'][8:].split('/',1)[0]
    return p['derived_URL']
