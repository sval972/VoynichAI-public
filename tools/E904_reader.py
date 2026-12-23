import json
def render(a):
    summary={k:a[k] for k in ['P0','P1','prediction_pass','all_owned_children_ended']}
    value=a.get('analysis')
    if value is None:
        summary['roles']=None
    else:
        summary['roles']=[{k:r[k] for k in ['original_model_role_index','counts','confidence_gaps','at_least_one_unknown_accepted']} for r in value['roles']]
        summary['four_physical_source_images_reused_not_64_independent_plants']=True
        summary['original_F64_margin_rule']=value['original_margin']
    summary['no_new_inference_or_threshold_adoption_or_native_admission']=True
    text=json.dumps(summary,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
    if len(text)>12000:
        raise ValueError('original summary cap, no shortened replacement')
    return text
