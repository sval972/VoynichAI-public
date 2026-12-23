from pathlib import Path
import sys,time,io,unittest,itertools
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.lexical_unit_automorphisms import automorphisms,transform_key
p=load('data/metadata/E575_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E575/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();test=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_lexical_unit_automorphisms'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert test.wasSuccessful() and test.testsRun==8
truth=load('results/E574/v1/audit_truth.json');started=time.monotonic();rows=[]
for spec in load('results/E574/v1/solver_inputs.json'):
    if time.monotonic()-started>=p['max_seconds']:break
    i=spec['case_id'];r=automorphisms(spec['plaintext_words'],spec['unit_inventory'],max_permutations=p['max_permutations']);certificates=[]
    for permutation in r['automorphisms']:
        key=transform_key(truth[i]['actual_key'],permutation);k=dict(key);domains=[[j for j,w in enumerate(spec['plaintext_words']) if ''.join(k[u] for u in w)==raw] for raw in spec['observed_occurrences']];assert all(domains);vectors=[list(v) for v in itertools.product(*domains)];certificates.append(dict(permutation=permutation,key=key,occurrence_domains=domains,reading_vectors=vectors))
    messages={tuple(v) for c in certificates for v in c['reading_vectors']};dump(out/('case_'+str(i)+'.json'),dict(case_id=i,result=r,certificates=certificates,distinct_reading_vectors=[list(v) for v in sorted(messages)],fixed_actual_codeword_set=sorted(dict(truth[i]['actual_key']).values())));rows.append(dict(case_id=i,status=r['status'],key_records=len(certificates),reading_vectors=len(messages),permutations_checked=r['permutations_checked']));dump(out/'progress.json',dict(cases=len(rows),rows=rows,seconds=time.monotonic()-started));print(rows[-1],flush=True)
dump(out/'summary.json',dict(status='COMPLETE' if len(rows)==4 and all(r['status']=='COMPLETE' for r in rows) else 'CENSORED',rows=rows,total_key_records=sum(r['key_records'] for r in rows),seconds=time.monotonic()-started,no_new_text_or_inference=True))
