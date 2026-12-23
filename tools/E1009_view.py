import json
def stage(p):
 if p is None:return 'NOT_READY_FIXED_PILOT_SELECTION_CONTRACT'
 return 'FIXED_LATIN_DEVELOPMENT_PILOT_DECLARED_PAYLOAD_CLOSED'if p['prediction_pass']is True else'FIXED_LATIN_PILOT_SELECTION_FALSE'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 t=json.dumps(dict(scope='E1009',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],metadata=p,no_member_or_writer_identity_or_native_admission=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(t)>4096:raise ValueError('whole selection aggregate cap')
 return t
