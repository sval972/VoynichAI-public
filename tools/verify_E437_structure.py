from pathlib import Path
import sys,json,csv,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E437_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E437_completed_acquisition_binding_v1.json')['bindings']);o=Path('results/E437/v1');assert load(o/'independent_acquisition_audit.json')['status']=='pass';actual=load(o/'structural_inventory.json')
d=json.loads(Path('data/raw/E437_tracing_metadata/rosettes/gallows/f85v_86r_P1.json').read_bytes());stack=[('root',d)];schema={}
while stack:
    path,v=stack.pop();k=type(v).__name__;schema.setdefault(path,{})[k]=schema.setdefault(path,{}).get(k,0)+1
    if type(v) is dict:stack.extend((path+'.'+key,item) for key,item in v.items())
    elif type(v) is list:stack.extend((path+'[]',item) for item in v)
with Path('data/raw/E437_tracing_metadata/rosettes/poly_transforms_f85v_86r.csv').open(newline='',encoding='utf8') as h:table=list(csv.reader(h))
columns=table[0];rows=table[1:];assert all(len(r)==len(columns) for r in rows);assert schema==actual['schema'] and sorted(d)==actual['json_top_level_keys'] and columns==actual['csv_columns'] and len(rows)==actual['csv_rows'];assert {k:len(v) for k,v in d.items() if type(v) is list}==actual['top_level_array_lengths']
ids=[k for k in columns if k.lower() in ['id','pid','p','region','region_id','poly','poly_id','para','paranum']];n=sum(any(row[columns.index(k)].strip()=='1' for k in ids) for row in rows);assert ids==actual['csv_candidate_region_id_columns'] and n==actual['csv_region1_rows'];prediction=type(d.get('paraNum')) is int and d['paraNum']==1 and type(d.get('gallows')) is list and type(d.get('tokenVecs')) is list and bool(ids) and n==1;assert actual['M2']==('SUPPORTED_SCHEMA_PREDICTION' if prediction else 'UNKNOWN_SCHEMA_PREDICTION')
out=o/'independent_structure_audit.json';assert not out.exists();dump(out,dict(status='pass',M1='PASS_EXACT_SOURCE_AND_ROLE',M2=actual['M2'],M3='PASS_INDEPENDENT_STACK_SCHEMA_AND_CSV_ROWS',schema_paths_checked=len(schema),no_transcription_or_attribute_string_values_reported=True,no_image_view_or_physical_glyph_truth=True,original_scan_trace_alignment='UNKNOWN'))
print(load(out))
