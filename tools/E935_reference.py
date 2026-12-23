"""B: exact delimiter grammar; manual quartet/CRC/integer PNG implementation."""
from tools.E934_reference import project as validate_envelope,base64manual,pngscan,descriptor,tag
def project(record,expected_call,wanted):
 old=validate_envelope(record,expected_call,wanted);root=record['return_value'];out=dict(P1='NOT_READY_OPAQUE_PAYLOAD',prediction_pass=None,declared_MIME=None,returned_detail=descriptor(root),requested_detail=expected_call['detail'],root_kind=tag(root),payload=None,old_PNG_only_rule_projection=old['P1'],JSON_nodes_checked=old['JSON_nodes_checked'],observer_image_emissions=0,no_native_view_permission=True)
 if record['tool_raised']:return out
 if type(root)!=dict or any(key not in ('image_url','detail')for key in root)or 'image_url'not in root or type(root['image_url'])!=str:return out
 value=root['image_url'];colon=value.find(':');semicolon=value.find(';');comma=value.find(',')
 if colon!=4 or value[:colon]!='data'or semicolon<colon or comma<semicolon:return out
 mime=value[colon+1:semicolon];coding=value[semicolon+1:comma]
 if mime not in ('application/octet-stream','image/png')or coding!='base64':return out
 out['declared_MIME']=mime
 try:payload=pngscan(base64manual(value[comma+1:]))
 except(ValueError,TypeError,UnicodeError):return out
 match=payload['SHA256']==wanted['SHA256']and payload['bytes']==wanted['bytes']and payload['dimensions']==wanted['dimensions'];out.update(payload=payload,prediction_pass=match,P1='OWNED_OPAQUE_PAYLOAD_EXACT_PNG_ONLY'if match else'OWNED_OPAQUE_PAYLOAD_DIFFERS');return out
