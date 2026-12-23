import json
def project(a):
 p=a['projection'];metadata=None if p is None else{k:p[k]for k in ['records','accepted','excluded','classes','marked_spans','changed_cost','cost_compatibility_prediction','boundary_by_class']}
 value=dict(scope='E992',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=metadata,complete_numeric_ledger_bytes_identical=a.get('complete_numeric_ledger_bytes_identical'));text=json.dumps(value,ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII aggregate cap; no shortening fallback')
 return text+'\n'
