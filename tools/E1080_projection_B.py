"""Two-role fixed pair witness B; manual target selectors, no A imports."""
import json
from tools.E1080_single_B import inspect as single

def inspect(raw,s):
    ts=s['target_folios']
    if len(ts)!=2 or ts[0]['role']!='ENGLISH'or ts[0]['target_folio']!='1v'or ts[1]['role']!='CHARACTERY'or ts[1]['target_folio']!='2r':raise ValueError('Fixed pair')
    ledgers=[]
    for t in ts:
        config=s.copy();config.update(t)
        ledgers.append({'role':t['role'],'target_folio':t['target_folio'],'projection':single(raw,config)})
    left,right=[entry['projection']for entry in ledgers]
    choice=None
    if left['primary']is False or right['primary']is False:
        answer=False;state='PAIR_LABEL_ABSENT_IN_COMPLETE_INVENTORY'
    elif left['primary']is not True or right['primary']is not True:
        answer=None;state='PAIR_UNASSESSED'
    else:
        a=left['summary']['selected'];b=right['summary']['selected']
        if a['canvas']['id']==b['canvas']['id']or a['image_body_id']==b['image_body_id']:
            answer=None;state='ALIASED_PAIR_TARGET'
        else:
            answer=True;state='DISTINCT_FIXED_PAIR_EXPLICIT_IMAGE_POINTERS'
            choice=[{'role':ts[0]['role'],'target_folio':ts[0]['target_folio'],'metadata':a},{'role':ts[1]['role'],'target_folio':ts[1]['target_folio'],'metadata':b}]
    rows=[]
    for entry in ledgers:
        p=entry['projection'];m=p['summary']
        rows.append(dict(role=entry['role'],target_folio=entry['target_folio'],status=p['status'],primary=p['primary'],matching_canvas_count=m['matching_canvas_count'],all_canvas_labels_present=m['all_canvas_labels_present']))
    m=left['summary'];public=dict(canvas_count=m['canvas_count'],targets=rows,selected_pair=choice,root_rights=m['root_rights'],root_rights_present=m['root_rights_present'])
    if len(json.dumps(public,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii'))>s['summary_payload_cap']:raise ValueError('Whole pair bound')
    return dict(status=state,primary=answer,summary=public,target_decision_ledgers=ledgers)
