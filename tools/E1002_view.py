import json
def render(p,P0='PASS_SCOPED_PROVENANCE',P1='DOCUMENTARY_WINDOW_AVAILABLE'):
 text=json.dumps(dict(scope='E1002',P0=P0,P1=P1,projection=p,window_is_managed_representation_not_authenticated_full_README=True,no_dataset_or_H012_or_native_admission=True,native_example_membership='NOT_VERIFIED'),ensure_ascii=True,separators=(',',':'))+'\n'
 if len(text)>32768:raise ValueError('whole ASCII view cap')
 return text
