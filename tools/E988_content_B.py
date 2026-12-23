import pathlib,hashlib,codecs
ROOT=pathlib.Path(__file__).resolve().parents[1]
def inspect_problem(p,diagnostic_path):
 from tools import E988_io as env
 from tools.E988_universal_B import certify
 keys=['version','inputs','expected_scalars','fixed_distance','prior_path_count_cap2','costs','orientation','DP_cell_cap','primary_fraction','private_root','projection_scalar_cap','no_source_text_display_new_request_or_native_input']
 if type(p)!=dict or sorted(p)!=sorted(keys)or p['version']!='E988_ALL_OPTIMAL_LITERAL_MATCH_V1':raise ValueError('configuration')
 if p['costs']!={'match':0,'substitution':1,'deletion':1,'insertion':1}or any(type(v)!=int for v in p['costs'].values())or p['orientation']!='diplomatic_to_normalized'or type(p['fixed_distance'])!=int or p['fixed_distance']<0 or p['fixed_distance']>4096 or type(p['prior_path_count_cap2'])!=int or p['prior_path_count_cap2']not in (1,2)or type(p['DP_cell_cap'])!=int or p['DP_cell_cap']!=30000000 or type(p['primary_fraction'])!=list or p['primary_fraction']!=[1,2]or any(type(v)!=int for v in p['primary_fraction'])or type(p['projection_scalar_cap'])!=int or p['projection_scalar_cap']!=4096 or p['no_source_text_display_new_request_or_native_input']is not True:raise ValueError('estimand')
 if type(p['inputs'])!=list or len(p['inputs'])!=2 or type(p['expected_scalars'])!=list or len(p['expected_scalars'])!=2 or any(type(v)!=int or v<0 or v>32768 for v in p['expected_scalars']):raise ValueError('frame')
 base=env.local(p['private_root'])
 if p['private_root']!='data/raw/comparisons/lindemann_bowern/E988'and not base.is_relative_to(ROOT/(env.BASE+'/qualification')):raise ValueError('output namespace')
 if not base.is_dir():raise ValueError('output ownership')
 texts=[];frames=[];hashes=[]
 for position,row in enumerate(p['inputs']):
  if type(row)!=dict or sorted(row)!=['bytes','git_blob_sha1','local_path','repository_path','sha256','url']or type(row['bytes'])!=int or row['bytes']<0 or row['bytes']>65536:raise ValueError('source entry')
  file=env.local(row['local_path'])
  if file.stat().st_size!=row['bytes']:raise ValueError('input byte bound before read')
  raw=file.read_bytes();digest=hashlib.sha256(raw).hexdigest();identity=hashlib.sha1(('blob '+str(len(raw))).encode('ascii')+bytes([0])+raw).hexdigest()
  if len(raw)!=row['bytes']or digest!=row['sha256']or identity!=row['git_blob_sha1']:raise ValueError('source pins')
  decoder=codecs.getincrementaldecoder('utf8')('strict');pieces=[]
  for k in range(0,len(raw),97):pieces.append(decoder.decode(raw[k:k+97],False))
  pieces.append(decoder.decode(b'',True));text=''.join(pieces)
  if len(text)!=p['expected_scalars'][position]:raise ValueError('scalar pin')
  paired=bare_cr=bare_lf=0;i=0
  while i<len(text):
   if text[i]=='\r':
    if i+1<len(text)and text[i+1]=='\n':paired+=1;i+=2;continue
    bare_cr+=1
   elif text[i]=='\n':bare_lf+=1
   i+=1
  frames.append({'index':position,'bytes':len(raw),'SHA256':digest,'Git_blob_SHA1':identity,'Unicode_scalars':len(text),'CRLF':paired,'bare_CR':bare_cr,'bare_LF':bare_lf});texts.append(text);hashes.append((file,digest))
 output,artifacts=certify(texts[0],texts[1],p['fixed_distance'],p['DP_cell_cap'],base/'reference')
 if output['status']=='COMPLETE'and output['optimal_path_count_cap2']!=p['prior_path_count_cap2']:raise ValueError('multiplicity certificate differs from prior pin')
 metadata={pathlib.Path(k).relative_to(ROOT).as_posix():v for k,v in artifacts.items()};env.write(diagnostic_path,dict(algorithm='ANTIDIAGONAL_TABLE_EXPLICIT_SURVIVING_EDGE_SWEEP',local_numerical_artifacts=metadata,no_source_characters_or_selected_path=True,raw_universal_coordinate_count=None if output['universal_pairs']is None else len(output['universal_pairs'])))
 for file,digest in hashes:
  if env.sha(file.relative_to(ROOT))!=digest:raise ValueError('changed source')
 del output['universal_pairs'];answer=output.get('prediction_pass')
 return {'inputs':frames,'certificate':output,'prediction_pass':answer,'P1':'UNIVERSAL_LITERAL_MAJORITY_ONLY'if answer is True else'NO_UNIVERSAL_LITERAL_MAJORITY'if answer is False else'COMPUTATION_CENSORED'if output['status']=='CENSORED_CELL_CAP'else'UNASSESSED_LITERAL_CERTIFICATE','no_physical_abbreviation_or_meaning_inference':True,'no_representative_optimal_path_selected':True}
