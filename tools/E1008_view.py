import json
def stage(p):
 if p is None:return 'NOT_READY_CACHED_PAIRING_CONTRACT'
 return 'CANDIDATE_FILENAME_BIJECTION_ONLY'if p['prediction_pass']is True else'CANDIDATE_FILENAME_BIJECTION_FALSE'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 t=json.dumps(dict(scope='E1008',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],secondary_prediction_pass=None if p is None else p['secondary_prediction_pass'],metadata=p,no_member_payload_or_writer_or_role_admission=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(t)>4096:raise ValueError('whole pairing aggregate cap')
 return t
