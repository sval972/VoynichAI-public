from pathlib import Path
import sys,json,csv,collections
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E437_preregistration.json');verify_bindings(p['bindings']);verify_bindings(load('data/metadata/E437_completed_acquisition_binding_v1.json')['bindings']);assert load('results/E437/v1/producer_summary.json')['status']=='pass'
raw=Path('data/raw/E437_tracing_metadata/rosettes');d=json.loads((raw/'gallows/f85v_86r_P1.json').read_text(encoding='utf8'));assert isinstance(d,dict)
schema=collections.defaultdict(collections.Counter)
def visit(value,path):
    typ=type(value).__name__;schema[path][typ]+=1
    if isinstance(value,dict):
        for key,item in value.items():visit(item,path+'.'+key)
    elif isinstance(value,list):
        for item in value:visit(item,path+'[]')
visit(d,'root')
with (raw/'poly_transforms_f85v_86r.csv').open(encoding='utf8',newline='') as h:reader=csv.DictReader(h);columns=reader.fieldnames;rows=list(reader)
id_candidates=[k for k in columns if k.lower() in ['id','pid','p','region','region_id','poly','poly_id','para','paranum']]
region1=sum(any(r.get(k,'').strip()=='1' for k in id_candidates) for r in rows)
prediction=(type(d.get('paraNum')) is int and d.get('paraNum')==1 and isinstance(d.get('gallows'),list) and isinstance(d.get('tokenVecs'),list) and bool(id_candidates) and region1==1)
out=Path('results/E437/v1/structural_inventory.json');assert not out.exists();dump(out,dict(status='pass_inventory',M2='SUPPORTED_SCHEMA_PREDICTION' if prediction else 'UNKNOWN_SCHEMA_PREDICTION',json_top_level_keys=sorted(d),schema={k:dict(v) for k,v in sorted(schema.items())},paraNum_is_exact_integer_1=type(d.get('paraNum')) is int and d.get('paraNum')==1,top_level_array_lengths={k:len(v) for k,v in d.items() if isinstance(v,list)},csv_columns=columns,csv_rows=len(rows),csv_candidate_region_id_columns=id_candidates,csv_region1_rows=region1,transcription_attribute_and_semantic_string_values_not_emitted=True,no_image_views_or_coordinate_fit_or_physical_unit_adoption=True))
print(dict(status='pass_inventory',M2='SUPPORTED' if prediction else 'UNKNOWN',top_keys=sorted(d),csv_columns=columns,csv_rows=len(rows)))
