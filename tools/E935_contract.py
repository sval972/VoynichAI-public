"""A: exact named prefixes; standard strict base64 plus qualified A PNG walk."""
import base64
from tools.E934_contract import project as envelope_check,png,detail,kind
def project(e,call,expected):
 prior=envelope_check(e,call,expected);v=e['return_value'];r=dict(P1='NOT_READY_OPAQUE_PAYLOAD',prediction_pass=None,declared_MIME=None,returned_detail=detail(v),requested_detail=call['detail'],root_kind=kind(v),payload=None,old_PNG_only_rule_projection=prior['P1'],JSON_nodes_checked=prior['JSON_nodes_checked'],observer_image_emissions=0,no_native_view_permission=True)
 if e['tool_raised']or type(v)is not dict or 'image_url'not in v or set(v)-{'image_url','detail'}or type(v['image_url'])is not str:return r
 s=v['image_url'];prefixes={'data:application/octet-stream;base64,':'application/octet-stream','data:image/png;base64,':'image/png'};prefix=next((p for p in prefixes if s.startswith(p)),None)
 if prefix is None:return r
 r['declared_MIME']=prefixes[prefix];encoded=s[len(prefix):]
 try:
  b=base64.b64decode(encoded,validate=True)
  if base64.b64encode(b).decode()!=encoded:raise ValueError('canonical')
  payload=png(b)
 except(ValueError,TypeError,UnicodeError):return r
 r['payload']=payload;r['prediction_pass']=all(payload[k]==expected[k]for k in ['bytes','SHA256','dimensions']);r['P1']='OWNED_OPAQUE_PAYLOAD_EXACT_PNG_ONLY'if r['prediction_pass']else'OWNED_OPAQUE_PAYLOAD_DIFFERS';return r
