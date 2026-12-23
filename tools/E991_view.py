import json
def project(a):
 value=dict(scope='E991',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=a['projection'],complete_numeric_ledger_bytes_identical=a.get('complete_numeric_ledger_bytes_identical'));text=json.dumps(value,ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII aggregate cap; no shortening fallback')
 return text+'\n'
