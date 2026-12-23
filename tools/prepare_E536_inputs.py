from pathlib import Path
from datetime import datetime,timezone
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.lexicon_superset_controls import variants
from src.statistics.segmented_lexical_adapter import adapt
from src.statistics.lexical_surrogate_relabel import relabel
p=load('data/metadata/E536_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E536/v1');o.mkdir(parents=True,exist_ok=False)
q=subprocess.run([sys.executable,'-m','unittest','tests.test_lexicon_superset_controls','tests.test_segmented_lexical_adapter','tests.test_lexical_surrogate_relabel'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 20 tests' in q.stderr
source=load('results/E498/v1/case_0.json')['input'];external=load('results/E520/v1/external_scoring_segments.json');rows=variants(source['vocabulary'],[w for r in external for w in r['words']],source['actual_plaintext'][0]);dump(o/'dictionary_variant_inputs.json',rows);cases=[]
for row in rows:
    base=adapt(source['encoded'],row['vocabulary'],'BASE_MARK')
    for seed in [0,1]:
        identity=row['identity']+f'_HASH_{seed:02d}';a=relabel(base,seed);dump(o/f'{identity}_adapter_bridge.json',a);core=dict(identity=identity,queries=a['queries'],dictionary=a['dictionary'],state_cap=p['state_cap'],attempt_cap=p['attempt_cap'],seconds=p['child_seconds'],no_truth_or_bridge_in_worker=True);dump(o/f'{identity}_solver_input.json',core);cases.append(dict(identity=identity,variant=row['identity'],seed=seed,vocabulary_types=len(row['vocabulary']),target_unit_types=len(a['plain_bridge'])))
dump(o/'prepared_cases.json',cases)
target=Path('data/metadata/E536_solver_input_binding_v1.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_solving=True,bindings={s.as_posix():sha(s) for s in o.rglob('*') if s.is_file()}))
