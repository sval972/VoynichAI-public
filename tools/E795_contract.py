import json
def descriptor(x):
    d=dict(kind=type(x).__name__)
    if type(x) in (dict,list):d['length']=len(x)
    if type(x) is str:
        d['characters']=len(x)
        try:d.update(UTF8_bytes=len(x.encode('utf8')),UTF8_representable=True)
        except UnicodeError:d.update(UTF8_bytes=None,UTF8_representable=False)
    return d
def preview(v):
    obj=type(v) is dict
    gates=dict(root_object=obj,error_key_present=obj and any(k in v for k in ['error','errcode']),success_flag_not_true=obj and 'success' in v and v['success'] is not True,type_key_present=obj and 'type' in v,type_field_kind=type(v['type']).__name__ if obj and 'type' in v else None,type_nonempty_string=obj and type(v.get('type')) is str and bool(v['type']),root_page_or_node=obj and any(k in v for k in ['page','node']))
    rows=[];size=0;stop=None
    def walk(x,parts,depth):
        nonlocal size
        length=sum(len(str(p).replace('~','~0').replace('/','~1'))+1 for p in parts)
        path=''.join('/'+str(p).replace('~','~0').replace('/','~1') for p in parts) if length<=2048 else None
        d=dict(path=path,path_omitted=path is None,depth=depth,**descriptor(x),depth_stop=depth==4)
        children=[]
        if type(x) is dict:
            pairs=list(x.items())[:32];d['keys']=[dict(key=k if len(k)<=128 else None,key_characters=len(k),key_omitted=len(k)>128,value_descriptor=descriptor(a)) for k,a in pairs]
            children=[(a,parts+[k]) for k,a in pairs] if depth<4 else []
            d.update(selected_children=len(children),omitted_children=len(x)-len(children))
        elif type(x) is list:
            children=[(a,parts+[i]) for i,a in enumerate(x[:2])] if depth<4 else []
            d.update(selected_children=len(children),omitted_children=len(x)-len(children))
        budget=len(json.dumps(d,ensure_ascii=True,separators=(',',':')))+1
        if len(rows)>=2048 or size+budget>200000:raise ValueError('PREVIEW_BOUND')
        rows.append(d);size+=budget
        for a,p in children:walk(a,p,depth+1)
    try:walk(v,[],0)
    except ValueError:stop='PREVIEW_BOUND'
    return dict(P1='RETAINED_STRICT_JSON_ONLY',P2='BOUNDED_SHAPE_DIAGNOSTIC_ONLY',root_gates=gates,rows=rows,preview_rows=len(rows),compact_ASCII_characters=size,bounded_preview_finished=stop is None,stop_reason=stop,entire_hierarchy_claimed=False,scalar_values_exposed=False,page_label_values_exposed=False,post_response_exploratory=True)
