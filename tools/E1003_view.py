import json
def stage(p):
 if p is None:return 'NOT_READY_METADATA_CONTRACT'
 if p['prediction_pass']is True:return 'REPORTED_REPOSITORY_AND_BRANCH_IDENTITIES_MATCH'
 if p['prediction_pass']is False:return 'REPORTED_IDENTITY_CONDITION_FALSE'
 return 'SOURCE_METADATA_UNASSESSED'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 text=json.dumps(dict(scope='E1003',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],metadata=p,provider_metadata_not_file_or_rights_or_native_truth=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(text)>4096:raise ValueError('whole metadata view cap')
 return text
