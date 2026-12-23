import json
def project(a):
 v=dict(scope='E987',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=a['projection'])
 text=json.dumps(v,ensure_ascii=True,separators=(',',':'))
 if len(text)>4096:raise ValueError('4096ASCII metadata projection cap; no shorter fallback')
 return text+'\n'if len(text)<4096 else text
