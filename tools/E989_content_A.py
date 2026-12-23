from pathlib import Path
import hashlib
R=Path(__file__).resolve().parents[1]
def inspect_problem(s,diagnostic_path):
 from tools import E989_io as io
 from tools.E988_universal_A import certify
 fields={'version','inputs','expected_scalars','fixed_distance','prior_path_count_cap2','costs','orientation','DP_cell_cap','primary_fraction','private_root','projection_scalar_cap','no_source_text_display_new_request_or_native_input'}
 if type(s)is not dict or set(s)!=fields or s['version']!='E989_ALL_OPTIMAL_LITERAL_MATCH_V1':raise ValueError('spec')
 if s['orientation']!='diplomatic_to_normalized'or s['costs']!=dict(match=0,substitution=1,deletion=1,insertion=1)or any(type(v)is not int for v in s['costs'].values())or type(s['fixed_distance'])is not int or not 0<=s['fixed_distance']<=4096 or type(s['prior_path_count_cap2'])is not int or s['prior_path_count_cap2']not in [1,2]or s['DP_cell_cap']!=30000000 or type(s['DP_cell_cap'])is not int or s['primary_fraction']!=[1,2]or any(type(v)is not int for v in s['primary_fraction'])or type(s['projection_scalar_cap'])is not int or s['projection_scalar_cap']!=4096 or s['no_source_text_display_new_request_or_native_input']is not True:raise ValueError('fixed contract')
 if type(s['expected_scalars'])is not list or len(s['expected_scalars'])!=2 or any(type(v)is not int or not 0<=v<=32768 for v in s['expected_scalars'])or type(s['inputs'])is not list or len(s['inputs'])!=2:raise ValueError('frames')
 private=io.local(s['private_root'])
 if s['private_root']!='data/raw/comparisons/lindemann_bowern/E989'and not private.is_relative_to(R/(io.BASE+'/qualification')):raise ValueError('private output root')
 if not private.is_dir():raise ValueError('private output owner missing')
 strings=[];frames=[];pins=[]
 for index,v in enumerate(s['inputs']):
  if type(v)is not dict or set(v)!={'repository_path','local_path','url','bytes','git_blob_sha1','sha256'}or type(v['bytes'])is not int or not 0<=v['bytes']<=65536:raise ValueError('input schema')
  p=io.local(v['local_path'])
  if p.stat().st_size!=v['bytes']:raise ValueError('source size before read')
  raw=p.read_bytes();h=hashlib.sha256(raw).hexdigest();g=hashlib.sha1(b'blob '+str(len(raw)).encode()+b'\0'+raw).hexdigest()
  if len(raw)!=v['bytes']or h!=v['sha256']or g!=v['git_blob_sha1']:raise ValueError('source identity')
  text=raw.decode('utf8')
  if len(text)!=s['expected_scalars'][index]:raise ValueError('scalar frame')
  c=text.count('\r\n');frames.append(dict(index=index,bytes=len(raw),SHA256=h,Git_blob_SHA1=g,Unicode_scalars=len(text),CRLF=c,bare_CR=text.count('\r')-c,bare_LF=text.count('\n')-c));strings.append(text);pins.append((p,h))
 result,files=certify(*strings,s['fixed_distance'],s['DP_cell_cap'],private/'producer')
 if result['status']=='COMPLETE'and result['optimal_path_count_cap2']!=s['prior_path_count_cap2']:raise ValueError('prior multiplicity pin')
 local={Path(p).relative_to(R).as_posix():v for p,v in files.items()};io.write(diagnostic_path,dict(algorithm='ROW_TABLE_RANGE_ADD_CUT_CERTIFICATE',local_numerical_artifacts=local,no_source_characters_or_selected_path=True,raw_universal_coordinate_count=None if result['universal_pairs']is None else len(result['universal_pairs'])))
 for p,h in pins:
  if io.sha(p.relative_to(R))!=h:raise ValueError('source changed')
 result.pop('universal_pairs');pred=result.get('prediction_pass')
 return dict(inputs=frames,certificate=result,prediction_pass=pred,P1='UNIVERSAL_LITERAL_MAJORITY_ONLY'if pred is True else'NO_UNIVERSAL_LITERAL_MAJORITY'if pred is False else'COMPUTATION_CENSORED'if result['status']=='CENSORED_CELL_CAP'else'UNASSESSED_LITERAL_CERTIFICATE',no_physical_abbreviation_or_meaning_inference=True,no_representative_optimal_path_selected=True)
