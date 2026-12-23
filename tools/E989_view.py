import json
def project(a):
 value=dict(scope='E989',P0=a['P0'],P1=a['P1'],prediction_pass=a['prediction_pass'],metadata=a['projection'],complete_coordinate_bytes_compared_identical=a.get('complete_coordinate_bytes_compared_identical'))
 text=json.dumps(value,ensure_ascii=True,separators=(',',':'))
 if len(text)>4095:raise ValueError('4096ASCII aggregate cap; no shortened fallback')
 return text+'\n'
