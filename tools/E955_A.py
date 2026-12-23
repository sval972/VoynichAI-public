"""AST/source-span audit plus unchanged legacy functions on owned files only."""
from pathlib import Path
import ast,hashlib
R=Path(__file__).resolve().parents[1]
from tools.E955_io import read,sha,local
IDS='marker_flags marker_cleaning unwrap derived_raw_lines raw_fields source_hash_check source_decode jsonl_row sqlite_json_column sqlite_row_payload runner_load runner_train runner_eligible runner_position strata_start strata_end export_columns export_values export_note origin_marker origin_coordinates canvas_not_joined'.split()
FIELDS=['paragraph_start','paragraph_end','text_without_comments','line_analysis_eligible','raw_text','raw_source_lines','source_line_start','source_line_end']
def need(x,message):
 if not x:raise ValueError(message)
def evaluate(config):
 need(type(config)is dict and set(config)=={'ledger_path','cases_path','legacy_code_bindings'},'config schema')
 expected=read('data/metadata/E955_preregistration.json')['legacy_scientific_code_files'];bindings=config['legacy_code_bindings'];need(type(bindings)is dict and set(bindings)==set(expected),'legacy set')
 for p,h in bindings.items():need(type(h)is str and sha(p)==h,'code hash')
 for key,exact in [('ledger_path','data/metadata/E955_lineage_ledger.json'),('cases_path','data/metadata/E955_owned_cases_plan.json')]:need(type(config[key])is str and(config[key]==exact or local(config[key]).is_relative_to(R/'results/E955/v1/qualification')),'scoped ledger/case path')
 ledger=read(config['ledger_path']);cases=read(config['cases_path'])
 need(type(ledger)is dict and set(ledger)==set('utc assessment scope historical_execution_equivalence physical_boundary_readiness single_observer_interpretation_not_independently_certified no_universal_absence_claim stateless_legacy_modules_reviewed export_module_static_only_top_level_IO unavailable_link_ids entries'.split()),'ledger schema')
 need(ledger['assessment']in ['ASSESSED','UNASSESSED']and ledger['scope']=='CURRENT_CODE_ONLY'and ledger['historical_execution_equivalence']=='UNVERIFIED_NOT_CHECKED_AGAINST_OLD_RESULT_PROVENANCE'and ledger['physical_boundary_readiness']=='NOT_ESTABLISHED_BY_THIS_CODE_AUDIT'and ledger['single_observer_interpretation_not_independently_certified']is True and ledger['no_universal_absence_claim']is True,'scope or historical claim')
 need(ledger['export_module_static_only_top_level_IO']is True and ledger['stateless_legacy_modules_reviewed']==['src/corpus/ivtff.py','src/corpus/ivtff_origin_ledger.py'],'static-only policy')
 unavailable=ledger['unavailable_link_ids'];need(type(unavailable)is list and len(unavailable)==len(set(unavailable))and set(unavailable)<=set(IDS),'unavailable IDs')
 found=[]
 for e in ledger['entries']:
  need(set(e)=={'id','path','path_SHA256','start_byte','end_byte','literal_UTF8','claim','claim_kind','confidence','line_start'},'entry shape')
  need(e['id']in IDS and e['id']not in found and e['path']in bindings,'entry identity');found.append(e['id'])
  data=local(e['path']).read_bytes();needle=e['literal_UTF8'].encode('utf8');a=e['start_byte'];b=e['end_byte']
  need(type(a)is int and type(b)is int and 0<=a<b<=len(data)and data[a:b]==needle and data.count(needle)==1 and sha(e['path'])==e['path_SHA256']==bindings[e['path']],'span/hash')
  need(e['line_start']==data[:a].count(b'\n')+1 and e['confidence']=='HIGH_FOR_LITERAL_ONLY'and e['claim_kind']=='CURRENT_CODE_OBSERVATION_SINGLE_READER'and type(e['claim'])is str and e['claim'],'claim metadata')
 need(set(found).isdisjoint(unavailable)and set(found)|set(unavailable)==set(IDS),'missing required link without explicit uncertainty')
 trees={p:ast.parse(local(p).read_bytes().decode('utf8','strict'))for p in expected}
 flag_nodes={}
 for n in ast.walk(trees['src/corpus/ivtff.py']):
  if isinstance(n,ast.Dict):
   for k,v in zip(n.keys,n.values):
    if isinstance(k,ast.Constant)and k.value in ['paragraph_start','paragraph_end']:flag_nodes.setdefault(k.value,[]).append(v)
 for key,marker in [('paragraph_start','<%>'),('paragraph_end','<$>')]:
  need(len(flag_nodes.get(key,[]))==1,'flag unique');n=flag_nodes[key][0]
  need(isinstance(n,ast.Compare)and isinstance(n.left,ast.Constant)and n.left.value==marker and len(n.ops)==1 and isinstance(n.ops[0],ast.In)and len(n.comparators)==1,'flag AST operator')
  c=n.comparators[0];need(isinstance(c,ast.Subscript)and isinstance(c.value,ast.Name)and c.value.id=='item'and isinstance(c.slice,ast.Constant)and c.slice.value=='text','flag AST input')
 namespaces={}
 for p in ledger['stateless_legacy_modules_reviewed']:
  for n in trees[p].body:
   need(isinstance(n,(ast.Expr,ast.Import,ast.ImportFrom,ast.Assign,ast.FunctionDef)),'unsafe top-level node')
   if isinstance(n,ast.Assign):
    for call in [x for x in ast.walk(n)if isinstance(x,ast.Call)]:need(isinstance(call.func,ast.Name)and call.func.id=='set'or isinstance(call.func,ast.Attribute)and isinstance(call.func.value,ast.Name)and call.func.value.id=='re'and call.func.attr=='compile','unsafe top-level call')
  ns={'__name__':'E955_owned_legacy_namespace'};exec(compile(local(p).read_bytes(),str(local(p)),'exec'),ns);namespaces[p]=ns
 parse=namespaces['src/corpus/ivtff.py']['parse_ivtff'];origin=namespaces['src/corpus/ivtff_origin_ledger.py']['origin_ledger'];results=[]
 need(type(cases)is dict and set(cases)==set('utc before_legacy_function_execution all_text_artificial fake_folio fake_source no_real_folio_or_role_admission raw_owned_source_bytes_preserved derived_raw_source_lines_LF_not_original_byte_claim cases'.split()),'cases schema')
 need(cases['all_text_artificial']is True and cases['fake_folio']=='f999r'and cases['fake_source']=='OWNED_E955'and cases['no_real_folio_or_role_admission']is True and cases['raw_owned_source_bytes_preserved']is True and cases['derived_raw_source_lines_LF_not_original_byte_claim']is True,'owned policy')
 need(type(cases['cases'])is list and 1<=len(cases['cases'])<=128,'cases bound');names=[]
 for c in cases['cases']:
  need(type(c)is dict and set(c)==set('name input_path input_SHA256 input_bytes expected_status expected_rows'.split())and type(c['name'])is str and c['name']not in names and type(c['input_bytes'])is int and c['input_bytes']>=0 and c['expected_status']in ['COMPLETE','REFUSED']and type(c['expected_rows'])is list,'case schema');names.append(c['name'])
  need(c['expected_status']!='REFUSED'or c['expected_rows']==[],'refusal rows')
  for row in c['expected_rows']:
   need(type(row)is dict and set(row)==set(FIELDS),'expected row schema')
   need(all(type(row[k])is bool for k in ['paragraph_start','paragraph_end','line_analysis_eligible'])and all(type(row[k])is str for k in ['text_without_comments','raw_text','raw_source_lines'])and type(row['source_line_start'])is int and type(row['source_line_end'])is int and 1<=row['source_line_start']<=row['source_line_end'],'expected row types')
  need(local(c['input_path']).is_relative_to(R/'results/E955/v1/owned_cases'),'owned case path');data=local(c['input_path']).read_bytes();need(sha(c['input_path'])==c['input_SHA256']and len(data)==c['input_bytes'],'owned bytes')
  try:
   rows,_=parse(data.decode('ascii'),'OWNED_E955',c['input_SHA256']);records=[{k:r[k]for k in FIELDS}for r in rows];origins=[]
   for row in rows:
    o=origin(row['raw_text']);need(o['cleaned_text']==row['text_without_comments']and ''.join(p['raw_text']for p in o['raw_pieces'])==row['raw_text'],'origin conservation')
    origins.append(dict(cleaned_text=o['cleaned_text'],raw_partition_reconstructs=True,paragraph_piece_literals=[p['raw_text']for p in o['raw_pieces']if p['annotation_class']=='PARAGRAPH'],coordinate_unit=o['coordinate_unit']))
   status='COMPLETE'
  except ValueError:records=[];origins=[];status='REFUSED'
  need(status==c['expected_status']and records==c['expected_rows'],'hand expected owned case '+c['name'])
  results.append(dict(name=c['name'],status=status,rows=records,origins=origins,input_SHA256=c['input_SHA256']))
 assessed=ledger['assessment']=='ASSESSED';ready=assessed and not unavailable
 return dict(P1='UNASSESSED_CODE_LINEAGE'if not assessed else'CURRENT_CODE_LINEAGE_INCOMPLETE'if unavailable else'CURRENT_CODE_LINEAGE_ONLY',prediction_pass=ready if assessed else None,current_code_lineage_verified=ready if assessed else None,physical_boundary_readiness_established=False if assessed else None,secondary_negative_prediction_pass=True if assessed else None,historical_execution_equivalence=ledger['historical_execution_equivalence'],single_observer_semantics_not_independently_certified=True,legacy_code_bindings=bindings,ledger_entry_ids=sorted(found),unavailable_link_ids=sorted(unavailable),owned_cases=results,owned_case_count=len(results),no_native_or_protected_body=True,raw_original_bytes_vs_derived_LF_fields_separate=True)
