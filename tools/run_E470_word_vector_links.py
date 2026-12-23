from pathlib import Path
from decimal import Decimal
from fractions import Fraction as F
import sys,json,time,subprocess,math
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E470_numeric_links import links,endpoints
from tools.E456_exact_frame_chain import compose
from tools.E443_fixed_projection import edge_matrix,project
p=load('data/metadata/E470_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E470/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_E470_numeric_links','tests.test_E456_exact_frame_chain','tests.test_E443_fixed_projection'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 16 tests' in q.stderr;source=json.loads(Path(p['source_path']).read_text(encoding='utf8'),parse_float=Decimal);rows=links(source['gallows'],source['tokenVecs']);old=load('results/E438/v1/mapped_records.json');assert len(rows)==len(old)==19
for r,oldr in zip(rows,old):assert r['id']==oldr['id'] and r['gallow_source_index']==oldr['source_index']
matrices=[json.loads(Path(v).read_text(encoding='utf8'),parse_float=F)['original_source_to_target_affine_matrix'] for v in p['matrix_paths']];center=compose(matrices[2],compose(matrices[1],matrices[0]));edge=edge_matrix(center)
for r in rows:
    if r['status']=='SUPPORTED_SOURCE_NUMERIC_LINK':
        v=list(map(F,r['matched_endpoints_fraction']));ps=project([[v[0],v[1]],[v[2],v[3]]],edge);dx,dy=ps[1][0]-ps[0][0],ps[1][1]-ps[0][1];r['projected_institutional_edge_endpoints_fraction']=[[str(v) for v in pair] for pair in ps];r['projected_direction_degrees']=math.degrees(math.atan2(float(dy),float(dx)))
    else:r['projected_institutional_edge_endpoints_fraction']=None;r['projected_direction_degrees']=None
vectorledger=[dict(source_index=i,token_index=v['tokenIdx'],gallow_id=v.get('gallowId'),endpoints_fraction=list(map(str,endpoints(v)))) for i,v in enumerate(source['tokenVecs'])];assert len(vectorledger)==47;dump(o/'all_numeric_vector_ledger.json',vectorledger);dump(o/'linked_gallow_word_vectors.json',rows);n=sum(r['status']=='SUPPORTED_SOURCE_NUMERIC_LINK' for r in rows);dump(o/'summary.json',dict(status='pass_execution',gallow_records=19,all_vector_records=47,supported_exact_links=n,P2='SUPPORTED_DOCUMENTED_VECTOR_REPRESENTATION_LINK' if n>=17 else 'NOT_READY',manual_views=0,E463_failed_inclination_convention_unchanged=True,E456_primary_refusal_preserved=True,source_hints_not_physical_direction_or_text_truth=True,body_seconds=time.monotonic()-start));print(load(o/'summary.json'))
