import json
from tools.E865_reader import record
def text(a):
 v={k:a[k] for k in ['P0','P1','P2','P3','prediction_independent_named_refusal_agrees','evaluation']};v['limits']='Derived retained JSON header/refusal metadata only, not original wire-header octets, new host permission, acquisition, source-server legitimacy, safety or model/native admission. Path/query contents and all other header values remain humanUNREVIEWED; no URL following. Two code paths share stdlib URL parsing/OS/hash/source, not independent external witnesses. Old E885NOT_READY/E884partial/missingoriginals unchanged;15originalP0partials/no translation.';s=json.dumps(v,ensure_ascii=True,indent=2,allow_nan=False)+'\n'
 if not s.isascii() or len(s)>6000:raise ValueError('E886 metadata summary cap')
 return s
