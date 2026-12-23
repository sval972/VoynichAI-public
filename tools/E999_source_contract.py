from tools.E896_common import local
CALL=dict(search_query=[dict(q='site:ufal.mff.cuni.cz "MUSCIMA++" masks annotations',domains=['ufal.mff.cuni.cz'])],response_length='short')

def validate(s,synthetic=False):
 fields={'version','call','raw_path','raw_byte_cap','serialized_return_cap','representation_scalar_cap','occurrence_cap','candidate_cap','no_page_asset_or_native_admission'}
 if type(s)is not dict or set(s)!=fields or s['version']!='E999_MANAGED_LOCATOR_V1'or s['call']!=CALL or s['no_page_asset_or_native_admission']is not True:raise ValueError('source spec')
 fixed=dict(raw_byte_cap=4*2**20,serialized_return_cap=2**21,representation_scalar_cap=16384,occurrence_cap=20,candidate_cap=5)
 if any(type(s[k])is not int or s[k]!=v for k,v in fixed.items()):raise ValueError('fixed bounds')
 p=s['raw_path']
 if type(p)is not str or any(c in p for c in ['\\',':','\0'])or any(part in ['','.','..']for part in p.split('/')):raise ValueError('project raw path')
 if synthetic:
  if not p.startswith('results/E999/v1/qualification/'):raise ValueError('owned raw path')
 elif p!='results/E999/v1/raw/0.json':raise ValueError('actual raw path')
 if local(p).stat().st_size>s['raw_byte_cap']:raise ValueError('raw cap')
 return p
