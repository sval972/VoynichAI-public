import re
from urllib.parse import urlsplit
from tools.E844_io import scalar
from tools.E781_contract import strict_json
from tools.LR162_contract import wheel as original_wheel
TARGET='safetensors-0.4.2-cp38-abi3-win_amd64.whl'

def conditions(row):
 u=row.get('url');digest=row.get('digests',{}).get('sha256') if type(row.get('digests'))is dict else None
 flags=dict(FILENAME_EXACT=row.get('filename')==TARGET,BDIST_WHEEL=row.get('packagetype')=='bdist_wheel',NOT_YANKED=row.get('yanked')is False,SIZE_INTEGER_BOUNDED=type(row.get('size'))is int and 1<=row['size']<=67108864,PYTHON_VERSION_STRING=type(row.get('python_version'))is str and len(row['python_version'])<=64,REQUIRES_PYTHON_STRING_OR_NULL=row.get('requires_python')is None or type(row['requires_python'])is str,SHA256_LOWERCASE64=type(digest)is str and re.fullmatch('[0-9a-f]{64}',digest)is not None,URL_LITERAL_CHARACTERS=type(u)is str and u.isascii() and not any(ord(c)<=32 or ord(c)==127 for c in u) and not any(c in u for c in ['?','#','\\','%']),URL_COMPONENTS_AND_PATH=False)
 if flags['URL_LITERAL_CHARACTERS']:
  try:p=urlsplit(u);flags['URL_COMPONENTS_AND_PATH']=p.scheme=='https' and p.netloc==p.hostname=='files.pythonhosted.org' and p.port is None and p.username is None and p.password is None and not p.query and not p.fragment and p.path.startswith('/packages/') and p.path.rsplit('/',1)[-1]==TARGET and all(s not in ['', '.', '..'] for s in p.path.split('/')[1:])
  except ValueError:pass
 assert all(flags.values())==original_wheel(row,4)
 return flags

def inspect(raw,prior):
 if len(raw)>2097152:raise ValueError('input cap')
 x=scalar(strict_json(raw))
 if type(x)is not dict or type(x.get('info'))is not dict or type(x['info'].get('name'))is not str or x['info']['name'].lower()!='safetensors' or x['info'].get('version')!='0.4.2' or type(x.get('urls'))is not list or not 1<=len(x['urls'])<=256:raise ValueError('fixed source identity/schema')
 if type(prior)is not dict or type(prior.get('metadata'))is not dict or type(prior['metadata'].get('name'))is not str or type(prior.get('file_descriptors'))is not list:raise ValueError('original projection schema')
 if prior['index']!=4 or prior['metadata']['name'].lower()!='safetensors' or prior['metadata']['version']!='0.4.2' or prior['returned_files']!=len(x['urls']) or len(prior['file_descriptors'])!=len(x['urls']):raise ValueError('original projection identity/count')
 seen=set();matches=[]
 for index,row in enumerate(x['urls']):
  name=row.get('filename') if type(row)is dict else None
  if type(name)is not str or not 1<=len(name)<=256 or name in seen:raise ValueError('literal filename schema/duplicate')
  seen.add(name)
  if name==TARGET:
   flags=conditions(row);matches.append(dict(source_row_index=index,fields={**{k:row.get(k) for k in ['filename','packagetype','python_version','size','requires_python','yanked','url']},'SHA256':row.get('digests',{}).get('sha256') if type(row.get('digests'))is dict else None},conditions=flags,all_conditions_pass=all(flags.values()),failed_conditions=[k for k,v in flags.items() if not v]))
 original_indices=[i for i,row in enumerate(prior['file_descriptors']) if row['filename']==TARGET];original_count=sum(row['eligible_exact_wheel']is True for row in prior['file_descriptors']);admitted=sum(m['all_conditions_pass'] for m in matches);original_null=prior['selected_wheel']is None;consistent=original_indices==[m['source_row_index'] for m in matches] and original_count==admitted and original_null==(admitted==0)
 cause='ORIGINAL_RESULT_CONTRADICTION' if not consistent else 'EXACT_REGISTERED_FILENAME_ABSENT' if not matches else 'MATCHING_ROW_FROZEN_PREDICATE_REFUSAL' if not admitted else 'ORIGINAL_FILE_WAS_ELIGIBLE_NOT_NEGATIVE'
 return dict(target=TARGET,returned_file_count=len(x['urls']),literal_matching_count=len(matches),matching_rows=matches,original_selected_is_null=original_null,original_eligible_count=original_count,audit_eligible_count=admitted,original_result_consistent=consistent,cause=cause,cause_identified=consistent and original_null and cause in ['EXACT_REGISTERED_FILENAME_ABSENT','MATCHING_ROW_FROZEN_PREDICATE_REFUSAL'],prediction_exact_filename_absent=not matches and original_null and original_count==0,row_specific_conditions_if_absent='NOT_APPLICABLE',no_alternative_filename_list_compatibility_selection_or_request=True)
