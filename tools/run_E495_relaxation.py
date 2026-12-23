from pathlib import Path
import sys,time,itertools,subprocess
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
from src.statistics.partial_dictionary_relaxation import DictionaryRelaxation
p=load('data/metadata/E495_preregistration.json');verify_bindings(p['bindings']);o=Path('results/E495/v1');o.mkdir(parents=True,exist_ok=False);start=time.monotonic();q=subprocess.run([sys.executable,'-m','unittest','tests.test_partial_dictionary_relaxation'],capture_output=True,text=True);(o/'fixtures.stderr.txt').write_text(q.stderr,encoding='utf8');assert q.returncode==0 and 'Ran 12 tests' in q.stderr
gate=DictionaryRelaxation(p['vocabulary'],2);rows=[]
for word_index,row in enumerate(p['encoded']):
 units=sorted(set(row));partials={()}
 for values in itertools.permutations(p['expansions'],len(units)):
  for mask in range(1<<len(units)):partials.add(tuple((u,values[j]) for j,u in enumerate(units) if mask&(1<<j)))
 for partial in sorted(partials):rows.append(dict(word_index=word_index,encoded=row,partial_key=[list(v) for v in partial],result=gate.check(row,dict(partial))))
special=[]
for name,row,vocab in [('repeated_unknown',[0,0],['ab']),('unknown_injective',[0,1],['aa'])]:special.append(dict(name=name,encoded=row,vocabulary=vocab,partial_key=[],result=DictionaryRelaxation(vocab,1).check(row,{})))
dump(o/'finite_cases.json',rows);dump(o/'deliberate_relaxed_positives.json',special);dump(o/'summary.json',dict(status='pass_execution',cases=len(rows),negative=sum(r['result']['classification']=='IMPOSSIBLE_RELAXED_COMPLETE' for r in rows),positive=sum(r['result']['classification']=='POSSIBLE_RELAXED' for r in rows),deliberate_relaxed_positives=len(special),body_seconds=time.monotonic()-start));print(load(o/'summary.json'))
