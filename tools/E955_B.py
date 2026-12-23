"""Separate exact-span walk and limited owned-grammar parser; no legacy/producer imports."""
import pathlib,hashlib,json
R=pathlib.Path(__file__).resolve().parents[1]
from tools.E955_io import read,sha,local
EXPECTED_IDS=set('marker_flags marker_cleaning unwrap derived_raw_lines raw_fields source_hash_check source_decode jsonl_row sqlite_json_column sqlite_row_payload runner_load runner_train runner_eligible runner_position strata_start strata_end export_columns export_values export_note origin_marker origin_coordinates canvas_not_joined'.split())
def require(test,label):
 if not test:raise ValueError(label)
def clean_owned(raw):
 out=[];pieces=[];markers=[];start=end=drawing=truncated=False;i=0
 while i<len(raw):
  if raw[i]=='<':
   j=i+1
   while j<len(raw)and raw[j]!='>':
    if raw[j]=='<':raise ValueError('nested')
    j+=1
   require(j<len(raw),'unclosed tag');v=raw[i+1:j];token=raw[i:j+1];pieces.append(token)
   if v=='%':start=True;markers.append(token)
   elif v=='$':end=True;markers.append(token)
   elif v in ['-','~']:out.append('.');drawing=True
   elif v.startswith('!'):truncated=truncated or any(x in v.casefold()for x in ['truncat','cut off','incomplete'])
   else:raise ValueError('unsupported owned annotation')
   i=j+1
  else:
   require(raw[i]!='>','dangling tag');pieces.append(raw[i])
   if not raw[i].isspace():out.append(raw[i])
   i+=1
 text=''.join(out);square=curly=0
 for c in text:
  square+=int(c=='[')-int(c==']');curly+=int(c=='{')-int(c=='}');require(square>=0 and curly>=0,'unbalanced')
 require(square==curly==0,'unclosed bracket');eva=set('abcdefghijklmnopqrstuvxyz');words=text.split('.')
 plain=len(words)>=3 and all(w and all(c in eva for c in w)for w in words)
 return text,start,end,plain and not drawing and not truncated,dict(cleaned_text=text,raw_partition_reconstructs=''.join(pieces)==raw,paragraph_piece_literals=markers,coordinate_unit='Unicode codepoints inside raw_text field; not UTF8bytes/glyphs')
def owned_parse(data):
 # Deliberately only this declared artificial f999r grammar, not a second general IVTFF implementation.
 physical=data.decode('ascii').splitlines();require(bool(physical)and physical[0].startswith('#=IVTFF '),'header');header=physical[0].split();require(len(header)>=3 and header[2].startswith('2.'),'version')
 logical=[];i=0
 while i<len(physical):
  first=i+1;raw=[physical[i]];line=physical[i];i+=1
  while line.endswith('/'):
   line=line[:-1];require(i<len(physical)and physical[i].startswith('/'),'continuation');line+=physical[i][1:];raw.append(physical[i]);i+=1
  logical.append((first,i,'\n'.join(raw),line))
 page=False;seen=[];rows=[];origins=[]
 for first,last,rawline,line in logical:
  if not line or line.startswith('#'):continue
  if line.startswith('<f999r>'):page=True;continue
  require(page and line.startswith('<f999r.'),'page/locus');j=line.find('>');require(j>0,'locus close');ident=line[1:j];prefix='f999r.';rest=ident[len(prefix):];parts=rest.split(',');require(len(parts)==2 and parts[0].isascii()and parts[0].isdigit(),'number');n=int(parts[0]);require(n not in seen,'duplicate');seen.append(n)
  tail=parts[1];require(len(tail)==5 and tail[-2:]==';O','owned locator');locator=tail[0];kind=tail[1:3];require(kind in ['P0','P1','La'],'owned kind')
  rawtext=line[j+1:].strip();text,start,end,eligible,o=clean_owned(rawtext);eligible=eligible and kind in ['P0','P1']and locator!='!'
  rows.append(dict(paragraph_start=start,paragraph_end=end,text_without_comments=text,line_analysis_eligible=eligible,raw_text=rawtext,raw_source_lines=rawline,source_line_start=first,source_line_end=last));origins.append(o)
 return rows,origins
def evaluate(config):
 require(type(config)==dict and sorted(config)==sorted(['ledger_path','cases_path','legacy_code_bindings']),'config')
 code=config['legacy_code_bindings'];expected=read('data/metadata/E955_preregistration.json')['legacy_scientific_code_files'];require(type(code)==dict and set(code)==set(expected),'paths')
 for path,digest in code.items():require(type(digest)==str and sha(path)==digest,'fingerprint')
 for k,literal in [('ledger_path','data/metadata/E955_lineage_ledger.json'),('cases_path','data/metadata/E955_owned_cases_plan.json')]:require(type(config[k])==str and(config[k]==literal or local(config[k]).is_relative_to(R/'results/E955/v1/qualification')),'scope')
 l=read(config['ledger_path']);p=read(config['cases_path']);require(type(l)==dict and sorted(l)==sorted('utc assessment scope historical_execution_equivalence physical_boundary_readiness single_observer_interpretation_not_independently_certified no_universal_absence_claim stateless_legacy_modules_reviewed export_module_static_only_top_level_IO unavailable_link_ids entries'.split()),'ledger keys');require(l['assessment']in ['ASSESSED','UNASSESSED']and l['scope']=='CURRENT_CODE_ONLY','assessment')
 require(l['historical_execution_equivalence']=='UNVERIFIED_NOT_CHECKED_AGAINST_OLD_RESULT_PROVENANCE'and l['physical_boundary_readiness']=='NOT_ESTABLISHED_BY_THIS_CODE_AUDIT'and l['single_observer_interpretation_not_independently_certified']is True and l['no_universal_absence_claim']is True,'overclaim')
 require(l['stateless_legacy_modules_reviewed']==['src/corpus/ivtff.py','src/corpus/ivtff_origin_ledger.py']and l['export_module_static_only_top_level_IO']is True,'import policy')
 missing=l['unavailable_link_ids'];require(type(missing)==list and len(missing)==len(set(missing))and set(missing)<=EXPECTED_IDS,'missing IDs');ids=[]
 for e in l['entries']:
  require(type(e)==dict and sorted(e)==sorted(['id','path','path_SHA256','start_byte','end_byte','literal_UTF8','claim','claim_kind','confidence','line_start']),'entry schema')
  require(e['id']in EXPECTED_IDS and e['id']not in ids and e['path']in code,'identity');ids.append(e['id']);data=local(e['path']).read_bytes();literal=e['literal_UTF8'].encode('utf8');a=e['start_byte'];b=e['end_byte'];require(type(a)==type(b)==int and a>=0 and b>a and b<=len(data),'range')
  walked=bytes(data[i]for i in range(a,b));positions=[i for i in range(len(data)-len(literal)+1)if data[i:i+len(literal)]==literal]
  require(walked==literal and positions==[a]and sha(e['path'])==e['path_SHA256']==code[e['path']],'literal identity')
  require(e['line_start']==1+sum(x==10 for x in data[:a])and e['claim_kind']=='CURRENT_CODE_OBSERVATION_SINGLE_READER'and e['confidence']=='HIGH_FOR_LITERAL_ONLY'and type(e['claim'])==str and bool(e['claim']),'annotation')
 require(not(set(ids)&set(missing))and set(ids)|set(missing)==EXPECTED_IDS,'undeclared missing link')
 parser=local('src/corpus/ivtff.py').read_bytes().decode('utf8');stats=local('src/statistics/baselines.py').read_bytes().decode('utf8')
 for field,mark in [('paragraph_start','<%>'),('paragraph_end','<$>')]:
  require(parser.count("'"+field+"': '"+mark+"' in item['text']")==1,'literal flag formula')
  require(stats.count("strata['"+field+"'] = {str(value): effect_summary([r for r in rows if r['"+field+"'] == value]) for value in [False, True]}")==1,'stratum formula')
 require(type(p)==dict and sorted(p)==sorted('utc before_legacy_function_execution all_text_artificial fake_folio fake_source no_real_folio_or_role_admission raw_owned_source_bytes_preserved derived_raw_source_lines_LF_not_original_byte_claim cases'.split()),'plan keys')
 require(p['all_text_artificial']is True and p['fake_folio']=='f999r'and p['fake_source']=='OWNED_E955'and p['no_real_folio_or_role_admission']is True and p['raw_owned_source_bytes_preserved']is True and p['derived_raw_source_lines_LF_not_original_byte_claim']is True,'owned')
 require(type(p['cases'])==list and 0<len(p['cases'])<=128,'plan size');results=[];names=[]
 for c in p['cases']:
  require(type(c)==dict and sorted(c)==sorted('name input_path input_SHA256 input_bytes expected_status expected_rows'.split())and type(c['name'])==str and c['name']not in names and type(c['input_bytes'])==int and c['input_bytes']>=0 and c['expected_status']in ['COMPLETE','REFUSED']and type(c['expected_rows'])==list,'case keys/types');names.append(c['name']);require(c['expected_status']!='REFUSED'or not c['expected_rows'],'refused nonempty')
  for row in c['expected_rows']:
   require(type(row)==dict and sorted(row)==sorted('paragraph_start paragraph_end text_without_comments line_analysis_eligible raw_text raw_source_lines source_line_start source_line_end'.split()),'row keys')
   require(all(type(row[k])==bool for k in ['paragraph_start','paragraph_end','line_analysis_eligible'])and all(type(row[k])==str for k in ['text_without_comments','raw_text','raw_source_lines'])and type(row['source_line_start'])==int and type(row['source_line_end'])==int and row['source_line_start']>=1 and row['source_line_end']>=row['source_line_start'],'row types')
  target=local(c['input_path']);require(target.is_relative_to(R/'results/E955/v1/owned_cases'),'owned path');data=target.read_bytes();require(hashlib.sha256(data).hexdigest()==c['input_SHA256']and len(data)==c['input_bytes'],'case bytes')
  try:rows,origins=owned_parse(data);status='COMPLETE'
  except ValueError:rows=[];origins=[];status='REFUSED'
  require(status==c['expected_status']and rows==c['expected_rows'],'expected '+c['name'])
  results.append(dict(name=c['name'],status=status,rows=rows,origins=origins,input_SHA256=c['input_SHA256']))
 assessed=l['assessment']=='ASSESSED';ready=assessed and len(missing)==0
 return dict(P1='UNASSESSED_CODE_LINEAGE'if not assessed else'CURRENT_CODE_LINEAGE_INCOMPLETE'if missing else'CURRENT_CODE_LINEAGE_ONLY',prediction_pass=ready if assessed else None,current_code_lineage_verified=ready if assessed else None,physical_boundary_readiness_established=False if assessed else None,secondary_negative_prediction_pass=True if assessed else None,historical_execution_equivalence=l['historical_execution_equivalence'],single_observer_semantics_not_independently_certified=True,legacy_code_bindings=code,ledger_entry_ids=sorted(ids),unavailable_link_ids=sorted(missing),owned_cases=results,owned_case_count=len(results),no_native_or_protected_body=True,raw_original_bytes_vs_derived_LF_fields_separate=True)
