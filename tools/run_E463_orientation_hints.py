from pathlib import Path
from decimal import Decimal
import sys,json,time,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E463_orientation_hints import extract
p=load('data/metadata/E463_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E463/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E463_orientation_hints'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 6 tests' in q.stderr;raw=json.loads(Path(p['source_path']).read_text(encoding='utf8'),parse_float=Decimal);old=load('results/E438/v1/mapped_records.json');lookup={r['source_index']:r['id'] for r in old};rows=[]
for index,r in enumerate(raw['gallows']):
    assert lookup[index]==r['id'];row=extract(r);row['source_index']=index;rows.append(row)
assert len(rows)==19;keys=['XYpairs_degrees','XYpairs_radians','groupedXY_degrees','groupedXY_radians'];counts={k:sum(r['convention_residuals_degrees'][k] is not None and r['convention_residuals_degrees'][k]<=1 for r in rows) for k in keys};P1=all(r['angles_degrees']['XYpairs'] is not None for r in rows);dump(o/'orientation_records.json',rows);dump(o/'summary.json',dict(status='pass_execution',P1='SUPPORTED_COMPLETE_NONDEGENERATE_METADATA' if P1 else 'FAIL_OR_UNKNOWN',P2='SUPPORTED_XYPAIR_DEGREE_CONVENTION' if counts['XYpairs_degrees']>=17 else 'FAIL_OR_UNKNOWN',convention_counts_within1degree=counts,endpoint_equality_count=sum(r['word_vector_equals_endpoint_fields'] for r in rows),records=19,manual_views=0,source_hints_not_physical_direction_truth=True,no_semantic_class_token_fields=True,body_seconds=time.monotonic()-start));print(load(o/'summary.json'))
