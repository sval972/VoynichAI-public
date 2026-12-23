from urllib.parse import urlparse
from tools.E781_reference import decode
from tools.LR154_reference import check_scalars
from tools.LR162_reference import wheel as old_wheel
TARGET='safetensors-0.4.2-cp38-abi3-win_amd64.whl'

def conditions(row):
 h=row.get('digests',{}).get('sha256') if isinstance(row.get('digests'),dict) else None;url=row.get('url');valid_url=type(url)==str and all(32<ord(c)<127 for c in url) and not any(c in url for c in '?%#\\');path_ok=False
 if valid_url:
  try:
   p=urlparse(url);path_ok=p.scheme=='https' and p.netloc=='files.pythonhosted.org' and p.hostname=='files.pythonhosted.org' and p.port is None and p.username is p.password is None and p.query==p.fragment==p.params=='' and p.path.startswith('/packages/') and p.path.split('/')[-1]==TARGET and all(v not in ('','.','..') for v in p.path.split('/')[1:])
  except ValueError:pass
 v={'FILENAME_EXACT':row.get('filename')==TARGET,'BDIST_WHEEL':row.get('packagetype')=='bdist_wheel','NOT_YANKED':row.get('yanked')is False,'SIZE_INTEGER_BOUNDED':type(row.get('size'))==int and 0<row['size']<=2**26,'PYTHON_VERSION_STRING':type(row.get('python_version'))==str and len(row['python_version'])<=64,'REQUIRES_PYTHON_STRING_OR_NULL':row.get('requires_python')is None or type(row['requires_python'])==str,'SHA256_LOWERCASE64':type(h)==str and len(h)==64 and all(c in '0123456789abcdef' for c in h),'URL_LITERAL_CHARACTERS':valid_url,'URL_COMPONENTS_AND_PATH':path_ok}
 assert all(v.values())==old_wheel(row,4);return v

def inspect(raw,prior):
 if len(raw)>2**21:raise ValueError('bounded bytes')
 data=check_scalars(decode(raw));info=data.get('info') if isinstance(data,dict) else None;rows=data.get('urls') if isinstance(data,dict) else None
 if not isinstance(info,dict) or type(info.get('name'))!=str or info['name'].lower()!='safetensors' or info.get('version')!='0.4.2' or not isinstance(rows,list) or not 0<len(rows)<=256:raise ValueError('fixed metadata')
 if not isinstance(prior,dict) or not isinstance(prior.get('metadata'),dict) or type(prior['metadata'].get('name'))!=str or not isinstance(prior.get('file_descriptors'),list):raise ValueError('old snapshot schema')
 if prior['index']!=4 or prior['metadata']['name'].lower()!='safetensors' or prior['metadata']['version']!='0.4.2' or prior['returned_files']!=len(rows) or len(prior['file_descriptors'])!=len(rows):raise ValueError('old snapshot count/identity')
 names=[];found=[]
 for index,row in enumerate(rows):
  filename=row.get('filename') if isinstance(row,dict) else None
  if not isinstance(filename,str) or len(filename)<1 or len(filename)>256 or filename in names:raise ValueError('literal unique names')
  names.append(filename)
  if filename!=TARGET:continue
  v=conditions(row);fields={k:row.get(k) for k in ('filename','packagetype','python_version','size','requires_python','yanked','url')};fields['SHA256']=row.get('digests',{}).get('sha256') if isinstance(row.get('digests'),dict) else None;found.append({'source_row_index':index,'fields':fields,'conditions':v,'all_conditions_pass':all(v.values()),'failed_conditions':[k for k in v if not v[k]]})
 old_indices=[i for i,row in enumerate(prior['file_descriptors']) if row['filename']==TARGET];old_eligible=len([row for row in prior['file_descriptors'] if row['eligible_exact_wheel']is True]);now_eligible=len([row for row in found if row['all_conditions_pass']]);null=prior['selected_wheel']is None;consistent=old_indices==[row['source_row_index'] for row in found] and old_eligible==now_eligible and null==(now_eligible==0)
 if not consistent:cause='ORIGINAL_RESULT_CONTRADICTION'
 elif len(found)==0:cause='EXACT_REGISTERED_FILENAME_ABSENT'
 elif now_eligible==0:cause='MATCHING_ROW_FROZEN_PREDICATE_REFUSAL'
 else:cause='ORIGINAL_FILE_WAS_ELIGIBLE_NOT_NEGATIVE'
 return {'target':TARGET,'returned_file_count':len(rows),'literal_matching_count':len(found),'matching_rows':found,'original_selected_is_null':null,'original_eligible_count':old_eligible,'audit_eligible_count':now_eligible,'original_result_consistent':consistent,'cause':cause,'cause_identified':consistent and null and cause in ('EXACT_REGISTERED_FILENAME_ABSENT','MATCHING_ROW_FROZEN_PREDICATE_REFUSAL'),'prediction_exact_filename_absent':len(found)==0 and null and old_eligible==0,'row_specific_conditions_if_absent':'NOT_APPLICABLE','no_alternative_filename_list_compatibility_selection_or_request':True}
