import json
def stage(p):
 if p is None:return 'NOT_READY_FIXED_MEMBER_INTEGRITY_CONTRACT'
 if p['prediction_pass']is False:return 'COMPLETE_MEMBER_MEASUREMENTS_MISMATCH'
 v=p['secondary_format_prediction_pass']
 return 'FIXED_MEMBER_BYTES_AND_BOUNDED_FORMAT_READY_ONLY'if v is True else'FIXED_MEMBER_BYTES_VERIFIED_FORMAT_FALSE'if v is False else'FIXED_MEMBER_BYTES_VERIFIED_FORMAT_UNASSESSED'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 text=json.dumps(dict(scope='E1010',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],secondary_format_prediction_pass=None if p is None else p['secondary_format_prediction_pass'],metadata=p,no_pixel_trajectory_or_native_unit_interpretation=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(text)>3072:raise ValueError('whole authored aggregate cap within registered4096')
 return text
def document_view(p,doc):
 admitted=p is not None and p['prediction_pass']is True and doc is not None and doc['eligible']is True
 if admitted:
  raw=doc['ASCII_document'].encode('ascii')
  if not 0<len(raw)<=3072:raise ValueError('full ASCII document bounds')
  return raw,True
 return b'NO_ELIGIBLE_FULL_DOCUMENT; no source prefix or replacement is displayed.\n',False
