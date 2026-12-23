import json
def stage(p):
 if p is None:return 'NOT_READY_LICENSE_DOCUMENT_CONTRACT'
 if p['prediction_pass']is True:return 'PINNED_UTF8_LICENSE_DOCUMENT_READY_ONLY'
 if p['prediction_pass']is False:return 'PINNED_UTF8_LICENSE_DOCUMENT_EMPTY'
 return 'LICENSE_DOCUMENT_UNASSESSED'
def render(p,P0='PASS_SCOPED_PROVENANCE',P1=None):
 t=json.dumps(dict(scope='E1006',P0=P0,P1=stage(p)if P1 is None else P1,prediction_pass=None if p is None else p['prediction_pass'],metadata=p,documentary_only_not_all_file_rights_or_native_admission=True),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(t)>32768:raise ValueError('complete document view cap')
 return t
