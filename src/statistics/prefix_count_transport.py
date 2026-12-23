"""Frozen word2-only spelling decode plus full count via all metadata indices."""
import json
from src.statistics.shared_count_transport import metadata_prefix,project as counts
from tools.E1135_oracle import prefix,project_independent

def unique(pairs):
    d={}
    for k,v in pairs:
        if k in d:raise ValueError('Duplicate original JSON field')
        d[k]=v
    return d

def project(lines,scope,split,audit=False):
    seconds={};total=0;records=0
    def stream():
        nonlocal total,records
        for raw in lines:
            total+=len(raw);records+=1
            if total>64*1024**2:raise ValueError('Decoded byte cap')
            e=(prefix if audit else metadata_prefix)(raw)
            if e['group'] not in scope['groups'] or e['page'] not in scope['pages'] or split[e['group']]['split']!='validation' or e['page'] not in split[e['group']]['pages']:raise ValueError('Outside exact VAL projection scope')
            if e['index']==1:
                r=json.loads(raw,object_pairs_hook=unique)
                assert set(r)=={'source_index','locus','index','page','group','base','role','q','y','excluded','analysis_role'}
                assert all(r[k]==v for k,v in e.items()) and r['analysis_role']=='validation'
                assert type(r['q']) is bool and type(r['excluded']) is bool and type(r['base']) is list
                assert all(type(c) is str and len(c)==1 for c in r['base']) and r['excluded']==(r['base']==[])
                n=sum(1 for _ in r['base'])+(1 if r['q'] else 0) if audit else len(r['base'])+int(r['q'])
                assert 0<n<=4096
                key=e['source_index'],e['locus'];assert key not in seconds;seconds[key]=n
            yield raw
    original=(project_independent if audit else counts)(stream(),scope,split)
    assert len(original)==len(seconds)
    rows=[]
    for r in original:
        K=r.pop('word_count');assert 3<=K<=64
        rows.append(dict(**r,K=K,L2=seconds[r['source_index'],r['locus']],fold=None,actual_glyphs_or_firstword_supplied=False))
    assert set(r['group'] for r in rows)==set(scope['groups'])
    return dict(rows=rows,occurrence_metadata_records=records,spelling_records_decoded=len(seconds))
