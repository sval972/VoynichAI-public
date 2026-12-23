from pathlib import Path
import sys,subprocess
sys.path.insert(0,str(Path.cwd()))
from collections import Counter
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.context_source_roles import allocate
p=load('data/metadata/E510_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E510/v1');o.mkdir(parents=True,exist_ok=False);q=subprocess.run([sys.executable,'-m','unittest','tests.test_context_source_roles'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 8 tests' in q.stderr;s=load('results/E509/v1/selection.json');r=allocate(s['files'],s['commit'],p['salt']);assert len(r['rows'])==271;dump(o/'document_role_ledger.json',r);train=sorted([z for z in r['rows'] if z['role']=='PRIOR_TRAIN'],key=lambda z:z['path']);selected=train[:8];assert len(selected)==8;dump(o/'first_train_schema_folders.json',selected);dump(o/'summary.json',dict(status='pass_execution',directories=271,groups=r['groups'],prefix_pairs=len(r['prefix_role_coupling_pairs']),roles=dict(Counter(z['role'] for z in r['rows'])),selected_train_folders=8,all_values_unexposed=True,no_corpus_body_reads=True));print(load(o/'summary.json'),flush=True)
