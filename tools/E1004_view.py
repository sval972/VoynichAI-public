import json
def stage(p):
 if p is None:return 'NOT_READY_COMMIT_METADATA_CONTRACT'
 if p['prediction_pass']is True:return 'PINNED_COMMIT_AND_TREE_REFERENCE_MATCH'
 if p['prediction_pass']is False:return 'PINNED_COMMIT_TREE_CONDITION_FALSE'
 return 'PINNED_COMMIT_METADATA_UNASSESSED'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 text=json.dumps(dict(scope='E1004',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],metadata=p,no_raw_commit_tree_blob_author_date_signature_or_native_verification=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(text)>4096:raise ValueError('whole metadata view cap')
 return text
