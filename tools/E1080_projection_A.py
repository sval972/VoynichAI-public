"""Two fixed roles, whole ledgers; A composes target-specific regex selectors."""
import json
from tools.E1080_single_A import inspect as single

def inspect(raw,s):
    targets=s['target_folios'];assert [(t['role'],t['target_folio'])for t in targets]==[('ENGLISH','1v'),('CHARACTERY','2r')]
    outcomes=[]
    for target in targets:
        outcomes.append(dict(role=target['role'],target_folio=target['target_folio'],projection=single(raw,dict(s,**target))))
    answers=[o['projection']['primary']for o in outcomes]
    selected=None
    if any(v is False for v in answers):primary=False;status='PAIR_LABEL_ABSENT_IN_COMPLETE_INVENTORY'
    elif not all(v is True for v in answers):primary=None;status='PAIR_UNASSESSED'
    else:
        choices=[o['projection']['summary']['selected']for o in outcomes]
        if choices[0]['canvas']['id']==choices[1]['canvas']['id']or choices[0]['image_body_id']==choices[1]['image_body_id']:
            primary=None;status='ALIASED_PAIR_TARGET'
        else:
            primary=True;status='DISTINCT_FIXED_PAIR_EXPLICIT_IMAGE_POINTERS'
            selected=[dict(role=o['role'],target_folio=o['target_folio'],metadata=c)for o,c in zip(outcomes,choices)]
    first=outcomes[0]['projection']['summary']
    summary=dict(canvas_count=first['canvas_count'],targets=[dict(role=o['role'],target_folio=o['target_folio'],status=o['projection']['status'],primary=o['projection']['primary'],matching_canvas_count=o['projection']['summary']['matching_canvas_count'],all_canvas_labels_present=o['projection']['summary']['all_canvas_labels_present'])for o in outcomes],selected_pair=selected,root_rights=first['root_rights'],root_rights_present=first['root_rights_present'])
    assert len(json.dumps(summary,sort_keys=True,ensure_ascii=True,separators=(',',':')).encode('ascii'))<=s['summary_payload_cap']
    return dict(status=status,primary=primary,summary=summary,target_decision_ledgers=outcomes)
