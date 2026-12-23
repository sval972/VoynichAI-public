import json
def stage(p):
 if p is None:return 'NOT_READY_TREE_METADATA_CONTRACT'
 if p['prediction_pass']is True:return 'ALL_REPORTED_TREE_OBJECTS_REPRODUCE'
 if p['prediction_pass']is False:return 'REPORTED_TREE_OBJECT_CONDITION_FALSE'
 return 'TREE_METADATA_UNASSESSED'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 text=json.dumps(dict(scope='E1005',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],metadata=p,no_size_blob_format_author_or_native_truth=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(text)>4096:raise ValueError('whole aggregate view cap')
 return text
