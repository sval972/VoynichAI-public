import json
def stage(p):
 if p is None:return 'NOT_READY_ARCHIVE_DIRECTORY_CONTRACT'
 return 'BACKGROUND_BYTES_AND_DIRECTORIES_VERIFIED_ONLY'if p['prediction_pass']is True else 'BACKGROUND_BYTE_IDENTITY_MISMATCH'if p['prediction_pass']is False else 'BACKGROUND_ARCHIVE_SOURCE_UNASSESSED'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 t=json.dumps(dict(scope='E1007',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],metadata=p,no_members_opened_or_roles_admitted=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(t)>4096:raise ValueError('whole aggregate view cap')
 return t
