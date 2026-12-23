import json
def shape(x):
    a={'kind':type(x).__name__}
    if isinstance(x,(dict,list)):a['length']=len(x)
    if isinstance(x,str):
        a['characters']=len(x)
        try:n=len(x.encode('utf-8'));ok=True
        except UnicodeError:n=None;ok=False
        a['UTF8_bytes']=n;a['UTF8_representable']=ok
    return a
def diagnose(v):
    isobj=isinstance(v,dict)
    g=dict(root_object=isobj,error_key_present=isobj and ('error' in v or 'errcode' in v),success_flag_not_true=isobj and 'success' in v and v['success'] is not True,type_key_present=isobj and 'type' in v,type_field_kind=type(v['type']).__name__ if isobj and 'type' in v else None,type_nonempty_string=isobj and isinstance(v.get('type'),str) and len(v['type'])>0,root_page_or_node=isobj and ('page' in v or 'node' in v))
    stack=[(v,(),0)];rows=[];size=0;stop=None
    while stack:
        x,parts,depth=stack.pop()
        escaped=[str(p).replace('~','~0').replace('/','~1') for p in parts]
        ptr=''.join('/'+p for p in escaped) if sum(len(p)+1 for p in escaped)<=2048 else None
        row={'path':ptr,'path_omitted':ptr is None,'depth':depth,**shape(x),'depth_stop':depth==4};kids=[]
        if isinstance(x,dict):
            pairs=list(x.items())[:32];keys=[]
            for key,a in pairs:keys.append(dict(key=key if len(key)<=128 else None,key_characters=len(key),key_omitted=len(key)>128,value_descriptor=shape(a)))
            row['keys']=keys
            if depth!=4:kids=[(a,parts+(key,),depth+1) for key,a in pairs]
            row['selected_children']=len(kids);row['omitted_children']=len(x)-len(kids)
        elif isinstance(x,list):
            if depth!=4:kids=[(a,parts+(i,),depth+1) for i,a in enumerate(x[:2])]
            row['selected_children']=len(kids);row['omitted_children']=len(x)-len(kids)
        n=len(json.dumps(row,ensure_ascii=True,separators=(',',':')))+1
        if len(rows)==2048 or size+n>200000:stop='PREVIEW_BOUND';break
        rows.append(row);size+=n;stack.extend(reversed(kids))
    return dict(P1='RETAINED_STRICT_JSON_ONLY',P2='BOUNDED_SHAPE_DIAGNOSTIC_ONLY',root_gates=g,rows=rows,preview_rows=len(rows),compact_ASCII_characters=size,bounded_preview_finished=stop is None,stop_reason=stop,entire_hierarchy_claimed=False,scalar_values_exposed=False,page_label_values_exposed=False,post_response_exploratory=True)
