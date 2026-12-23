from pathlib import Path
from itertools import product
import sys,subprocess,time
sys.path.insert(0,str(Path.cwd()));sys.path.insert(0,str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.corpus.strict_script_correspondence import convert_literal,inventory
p=load('data/metadata/E518_preregistration.json');verify_bindings(p['bindings']);verify_bindings(p['runtime_bindings']);o=Path('results/E518/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic()
# Subprocess fixture suite receives the same explicit local module root.
import os
env=dict(os.environ);env['PYTHONPATH']=str((Path.cwd()/'envs/E517_indic_transliteration/lib').resolve())+os.pathsep+str(Path.cwd());q=subprocess.run([sys.executable,'-m','unittest','tests.test_strict_script_correspondence'],capture_output=True,text=True,env=env);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 22 tests' in q.stderr
strings=sorted({''.join(parts) for n in p['lengths'] for parts in product(p['alphabet'],repeat=n)});cases=[]
for text in strings:
 r=convert_literal(text,'IAST_TO_DEVA',p['max_codepoints']);cases.append(r);attempt=r['output'] if r['output'] is not None else r.get('attempted_output')
 if attempt:cases.append(convert_literal(attempt,'DEVA_TO_IAST',p['max_codepoints']))
dump(o/'cases.json',cases);dump(o/'inventory_snapshot.json',dict(IAST=inventory('iast'),DEVANAGARI=inventory('devanagari')));dump(o/'summary.json',dict(status='pass_execution',roman_unique_inputs=len(strings),cases=len(cases),accepted=sum(r['classification']=='ACCEPTED_LITERAL_ROUNDTRIP' for r in cases),refused=sum(r['classification']!='ACCEPTED_LITERAL_ROUNDTRIP' for r in cases),fixtures=22,body_seconds=time.monotonic()-start,no_natural_inputs_or_scores=True));print(load(o/'summary.json'),flush=True)
