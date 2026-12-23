from pathlib import Path
import sys,ast
R=Path(__file__).resolve().parents[1];sys.path.insert(0,str(R))
from tools.E896_common import write,sha,now
(R/'results/E1021/v1/qualification').mkdir(parents=True,exist_ok=False);bindings={}
for old,new in [('tools/E1020_io.py','tools/E1021_io.py'),('tools/E1020_worker.py','tools/E1021_worker.py'),('tools/E1020_driver.py','tools/E1021_driver.py'),('tools/authorize_E1020_call.py','tools/authorize_E1021_call.py'),('tools/verify_E1020_capture_ready_OP.py','tools/verify_E1021_capture_ready_OP.py'),('tools/receipt_E1020_capture_OP.py','tools/receipt_E1021_capture_OP.py')]:
 s=(R/old).read_text().replace('E1020','E1021')
 if new.endswith('_worker.py'):
  s=s.replace('E1021_selector_','E1021_document_').replace("p=project(parse(raw),c['call'])","p=project(parse(raw),c['call']);p['prediction_pass']=None").replace("error=type(e).__name__","error=dict(exception_class=type(e).__name__,message=str(e))")
 if new.endswith('_driver.py'):
  start=s.index("    if v['projection'] is not None:");end=s.index('    full.append(raw)',start)
  s=s[:start]+"    if v['projection'] is not None:\n     p=v['projection'];assert all(val is True for val in v['frame']['checks'].values())\n     if p['window'] is not None:assert p['omitted_scalars']==0 and p['window_scalars']==len(p['window'])<=16384 and len(p['window'].encode('utf8'))<=16384 and __import__('hashlib').sha256(p['window'].encode('utf8')).hexdigest()==p['window_UTF8_SHA256']\n"+s[end:]
  start=s.index("   if projection is not None:P1=");end=s.index('\n  except ',start)
  s=s[:start]+"   if projection is not None:P1='DOCUMENTARY_REPRESENTATION_READY' if projection['complete_admitted_representation'] and not projection['explicit_tool_or_service_error'] else 'SOURCE_UNAVAILABLE_TECHNICAL'"+s[end:]
  s=s.replace("io.BASE+'/independent_audit.json'","io.BASE+'/mechanical_audit.json'").replace('whole-return literal locator audit','whole documentary mechanical audit').replace('no source prose/page or data displayed','source not yet human viewed; no data opened')
 ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);bindings[old]=sha(old);bindings[new]=sha(new)
for role in ['A','B']:
 old='tools/E1002_frame_'+role+'.py';new='tools/E1021_document_'+role+'.py';s=(R/old).read_text()
 if role=='A':s=s.replace("if len(full)>65536:","if len(full)>16384 or len(full.encode('utf8'))>16384:").replace('window=full[:4096];tail=full[4096:]','window=full;tail=full[len(full):]')
 else:s=s.replace('if length>64*1024:','if length>16384 or len(body.encode(\'utf-8\'))>16384:').replace("shown=''.join(c for i,c in enumerate(body)if i<4096);unshown=body[len(shown):]","shown=''.join(body);unshown=body[len(shown):]")
 ast.parse(s);(R/new).open('x',encoding='utf8',newline='\n').write(s);bindings[old]=sha(old);bindings[new]=sha(new)
old='tools/E1002_assessment.py';new='tools/E1021_assessment_A.py';s=(R/old).read_text().replace('individual_character_instances','recorded_strokes').replace('multiple_human_drawers','known_symbols_in_expressions').replace('named_dataset_partitions','explicit_trace_symbol_assignments').replace('THREE_SOURCE_ASSERTIONS_VISIBLE','EXPLICIT_GROUPING_SOURCE_ASSERTIONS_VISIBLE').replace('INCOMPLETE_SUPPORT_IN_FIXED_WINDOW','GROUPING_CONTRACT_NOT_ESTABLISHED_IN_RETURN')
(R/new).open('x',encoding='utf8',newline='\n').write(s);bindings[old]=sha(old);bindings[new]=sha(new)
old='data/metadata/E1020_capture_code.js.txt';new='data/metadata/E1021_capture_code.js.txt';s=(R/old).read_text().replace('E1020','E1021');before='const args = {search_query:[{q:"site:tc11.cvc.uab.es CROHME InkML ground truth",domains:["tc11.cvc.uab.es"]}],response_length:"short"};';after='const args = {open:[{ref_id:"https://raw.githubusercontent.com/google-research-datasets/mathwriting/main/README.md"}],response_length:"long"};';assert before in s;s=s.replace(before,after);(R/new).open('x',encoding='utf8',newline='\n').write(s);bindings[old]=sha(old);bindings[new]=sha(new)
write('data/metadata/E1021_framework_preparation.json',dict(utc=now(),new_scoped_versions_old_sources_unchanged=True,no_actual_source_call=True,bindings=bindings));print('E1021 whole-document/capture/process framework prepared; no actual source call.')
