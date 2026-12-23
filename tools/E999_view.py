import json
def project(a):
 p=a['projection'];metadata=None
 if p is not None:metadata={k:p[k]for k in ['representation','full_representation_scalars','serialized_return_bytes','selected_URL','tool_raised','explicit_tool_or_service_error','raw_wrapper_bytes','raw_wrapper_SHA256']};metadata.update(eligible_occurrences=None if p['prediction_pass']is None else len(p['literal_occurrences']),unique_candidates=None if p['prediction_pass']is None else len(p['unique_candidate_URLs']),complete_admitted_representation=p['complete_admitted_representation'])
 text=json.dumps(dict(scope='E999',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=metadata,complete_decision_ledger_bytes_identical=a.get('complete_decision_ledger_bytes_identical'),literal_pointer_not_verified_provider_or_annotations=True,no_page_asset_image_label_native_or_model_admission=True,native_example_membership='NOT_VERIFIED'),ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII cap; no shortening fallback')
 return text+'\n'
