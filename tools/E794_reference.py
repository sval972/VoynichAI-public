import json
from tools.E792_reference import select as old_select,describe,ptr_ok,url as old_url
from tools.E790_reference import accepted_http,reference_stop
from tools.E781_reference import decode

def select(q,c,m):
    s=old_select(q,c)
    if not s.get('ready'):return dict(ready=False,reason='PARENT_SOURCE_NOT_READY')
    a=describe(m,s['pointer'])
    if a.get('P3')!='EXACT_LOCATOR_METADATA_ONLY' or a.get('dmrecord_relation',{}).get('equals_requested_pointer') is not True or not isinstance(m.get('find'),str) or not m['find'].endswith('.cpd'):return dict(ready=False,reason='PARENT_METADATA_NOT_READY')
    return dict(**s,parent_find=m['find'],parent_dmrecord=m['dmrecord'])

def url(t,p):return old_url(t,p).replace('q=dmGetItemInfo/','q=dmGetCompoundObjectInfo/')

def structure(value):
    fail=dict(P2='TREE_NOT_READY',P3='NOT_READY',reason='TREE_SCHEMA_OR_RESOURCE_BOUND',complete_index=False)
    if not isinstance(value,dict) or 'error' in value or 'errcode' in value or ('success' in value and value['success'] is not True) or not isinstance(value.get('type'),str) or len(value['type'])==0 or not ('node' in value or 'page' in value):return fail
    stack=[(value,(),0)];pages=[];nodes=[];visits=0;size=0
    def path(parts):return ''.join('/'+str(part).replace('~','~0').replace('/','~1') for part in parts)
    def count(text):return {p:len(text.casefold().split(p))-1 for p in ['ars notaria','ars notoria']}
    while stack:
        x,parts,depth=stack.pop();visits+=1
        if visits>100000 or depth>64:return fail
        if isinstance(x,dict):
            if any(k in x for k in ('pagetitle','pagefile','pageptr')):
                if any(not isinstance(x.get(k),str) or not x[k] for k in ('pagetitle','pagefile')) or not ptr_ok(x.get('pageptr')) or len(pages)==5000:return fail
                row=dict(index=len(pages),source_JSON_pointer=path(parts),pagetitle=x['pagetitle'],pagefile=x['pagefile'],pageptr=x['pageptr'],pageptr_type=type(x['pageptr']).__name__,literal_casefold_phrase_counts=count(x['pagetitle']))
                size+=len(json.dumps(row,ensure_ascii=True,separators=(',',':')))+1
                if size>524288:return fail
                pages.append(row)
            if 'nodetitle' in x:
                if not isinstance(x['nodetitle'],str):return fail
                row=dict(index=len(nodes),source_JSON_pointer=path(parts),nodetitle=x['nodetitle'],literal_casefold_phrase_counts=count(x['nodetitle']))
                size+=len(json.dumps(row,ensure_ascii=True,separators=(',',':')))+1
                if size>524288:return fail
                nodes.append(row)
            if len(x)>100000 or len(stack)+len(x)>100000:return fail
            for key,item in reversed(list(x.items())):stack.append((item,parts+(key,),depth+1))
        elif isinstance(x,list):
            if len(x)>100000 or len(stack)+len(x)>100000:return fail
            for i in range(len(x)-1,-1,-1):stack.append((x[i],parts+(i,),depth+1))
    if not pages:return fail
    repeated={}
    for key in ('pageptr','pagefile','pagetitle'):
        buckets={}
        for row in pages:
            token=json.dumps([type(row[key]).__name__,row[key]],ensure_ascii=True,separators=(',',':'))
            if token not in buckets:buckets[token]=[]
            buckets[token].append(row['index'])
        repeated[key]=[xs for xs in buckets.values() if len(xs)>1]
    return dict(P2='TREE_PAGE_SCHEMA_ONLY',P3='PAGE_STRUCTURE_METADATA_ONLY',root_type=value['type'],visited_values=visits,complete_index=True,page_count=len(pages),node_count=len(nodes),pages=pages,nodes=nodes,exact_typed_duplicate_indices=repeated,index_compact_ASCII_character_budget=size,witness_identity=False,target_range_established=False,complete_rules=False)

def inspect(r,b,u,pointer=None):
    if not accepted_http(r,u):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='HTTP_OR_TRANSFER_NOT_READY')
    if len(b)>4194304:return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='BODY_CAP_EXCEEDED')
    try:v=decode(b)
    except (ValueError,UnicodeError,RecursionError,OverflowError):return dict(P1='NOT_READY',P2='NOT_READY',P3='NOT_READY',reason='STRICT_JSON_NOT_READY')
    return dict(P1='COMPLETE_JSON_ENTITY_ONLY',raw_source_preserves_all_fields_types_order_duplicates=True,**structure(v))
