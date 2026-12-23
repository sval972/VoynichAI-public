import json,re
from tools.E792_contract import selection as prior_select,metadata as prior_metadata
from tools.E790_contract import http_gate,stop_gate
from tools.E781_contract import strict_json
CAP=4194304

def selection(q,c,m):
    s=prior_select(q,c)
    if not s.get('ready'):return dict(ready=False,reason='PARENT_SOURCE_NOT_READY')
    a=prior_metadata(m,s['pointer'])
    if a.get('P3')!='EXACT_LOCATOR_METADATA_ONLY' or not a.get('dmrecord_relation',{}).get('equals_requested_pointer') or type(m.get('find')) is not str or not m['find'].endswith('.cpd'):return dict(ready=False,reason='PARENT_METADATA_NOT_READY')
    return dict(**s,parent_find=m['find'],parent_dmrecord=m['dmrecord'])

def request_url(t,p):
    from tools.E792_contract import request_url as old
    return old(t,p).replace('q=dmGetItemInfo/','q=dmGetCompoundObjectInfo/')

def tree(v):
    bad=dict(P2='TREE_NOT_READY',P3='NOT_READY',reason='TREE_SCHEMA_OR_RESOURCE_BOUND',complete_index=False)
    if type(v) is not dict or any(k in v for k in ['error','errcode']) or ('success' in v and v['success'] is not True) or type(v.get('type')) is not str or not v['type'] or not any(k in v for k in ['page','node']):return bad
    pages=[];nodes=[];visited=0;budget=0
    def pointer(path):return ''.join('/'+str(p).replace('~','~0').replace('/','~1') for p in path)
    def add(rows,row):
        nonlocal budget
        budget+=len(json.dumps(row,ensure_ascii=True,separators=(',',':')))+1
        if budget>524288:raise ValueError('index resource')
        rows.append(row)
    def walk(x,path,depth):
        nonlocal visited
        visited+=1
        if depth>64 or visited>100000:raise ValueError('tree bound')
        if type(x) is dict:
            if len(x)>100000:raise ValueError('tree bound')
            if any(k in x for k in ['pagetitle','pagefile','pageptr']):
                if any(type(x.get(k)) is not str or not x[k] for k in ['pagetitle','pagefile']):raise ValueError('page strings')
                p=x.get('pageptr')
                if not ((type(p) is int and p>=0) or (type(p) is str and re.fullmatch('[0-9]{1,10}',p,re.ASCII))):raise ValueError('page pointer')
                if len(pages)>=5000:raise ValueError('page bound')
                add(pages,dict(index=len(pages),source_JSON_pointer=pointer(path),pagetitle=x['pagetitle'],pagefile=x['pagefile'],pageptr=p,pageptr_type=type(p).__name__,literal_casefold_phrase_counts={p:x['pagetitle'].casefold().count(p) for p in ['ars notaria','ars notoria']}))
            if 'nodetitle' in x:
                if type(x['nodetitle']) is not str:raise ValueError('node title')
                add(nodes,dict(index=len(nodes),source_JSON_pointer=pointer(path),nodetitle=x['nodetitle'],literal_casefold_phrase_counts={p:x['nodetitle'].casefold().count(p) for p in ['ars notaria','ars notoria']}))
            for k,item in x.items():walk(item,path+[k],depth+1)
        elif type(x) is list:
            if len(x)>100000:raise ValueError('tree bound')
            for i,item in enumerate(x):walk(item,path+[i],depth+1)
    try:walk(v,[],0)
    except (ValueError,RecursionError,UnicodeError):return bad
    if not pages:return bad
    duplicates={}
    for key in ['pageptr','pagefile','pagetitle']:
        groups={}
        for row in pages:
            value=json.dumps([type(row[key]).__name__,row[key]],ensure_ascii=True,separators=(',',':'))
            groups.setdefault(value,[]).append(row['index'])
        duplicates[key]=[indices for indices in groups.values() if len(indices)>1]
    return dict(P2='TREE_PAGE_SCHEMA_ONLY',P3='PAGE_STRUCTURE_METADATA_ONLY',root_type=v['type'],visited_values=visited,complete_index=True,page_count=len(pages),node_count=len(nodes),pages=pages,nodes=nodes,exact_typed_duplicate_indices=duplicates,index_compact_ASCII_character_budget=budget,witness_identity=False,target_range_established=False,complete_rules=False)

def analyze(r,body,url,pointer=None):
    if not http_gate(r,url):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(body)>CAP:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=strict_json(body)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**tree(v))
