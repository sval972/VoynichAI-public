from pathlib import Path
from decimal import Decimal
import sys,json,subprocess,time
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import dump,load
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from tools.E473_annotation_labels import inventory
p=load('data/metadata/E473_preregistration.json');verify_bindings(p['bindings'])
o=Path('results/E473/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
q=subprocess.run([sys.executable,'-m','unittest','tests.test_E473_annotation_labels'],capture_output=True,text=True)
(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8')
assert q.returncode==0 and 'Ran 8 tests' in q.stderr
r=inventory(json.loads(Path(p['source']).read_text(encoding='utf8'),parse_float=Decimal))
assert len(r['vectors'])==47 and len(r['links'])==19
dump(o/'complete_weak_label_ledger.json',r)
dump(o/'summary.json',dict(status='pass_execution',vectors=47,gallows=19,
 available_vector_tokens=r['available_vector_tokens'],
 exact_nonempty_agreements=r['exact_nonempty_agreements'],
 P2='SUPPORTED' if r['exact_nonempty_agreements']>=17 else 'FAIL',
 manual_views=0,physical_word_truth=False,body_seconds=time.monotonic()-start))
print(load(o/'summary.json'))
