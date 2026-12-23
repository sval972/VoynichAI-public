import json
def project(a):
 value=dict(scope='E990',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=a['projection']);text=json.dumps(value,ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII original reference metadata cap; no shorter replay')
 return text+'\n'
