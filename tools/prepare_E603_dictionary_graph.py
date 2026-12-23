from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,random,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E603_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E603/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_finite_dictionary_dag'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==12
universe=[[0],[1],[2],[0,0],[0,1],[0,2],[1,0],[0,0,0]];raws=[''.join(v) for n in range(7) for v in itertools.product('01',repeat=n)];values=[''.join(v) for n in [1,2] for v in itertools.product('01',repeat=n)];keys=[[[u,value] for u,value in enumerate(assignment)] for assignment in itertools.permutations(values,3)];rng=random.Random(20261014);words=set();attempts=0
while len(words)<2000:words.add(tuple(rng.randrange(32) for _ in range(rng.randrange(3,13))));attempts+=1
words=[list(w) for w in sorted(words)];assert {u for w in words for u in w}==set(range(32));key={u:format(u,'05b') for u in range(32)};queries=[]
for word in words:
    raw=''.join(key[u] for u in word);queries.extend([raw,('1' if raw[0]=='0' else '0')+raw[1:]])
lengths=[n for n in range(1,60) if n%5]
for _ in range(1000):queries.append(''.join(str(rng.randrange(2)) for _ in range(rng.choice(lengths))))
assert len(raws)==127 and len(keys)==120 and len(queries)==5000;dump(out/'small_inputs.json',dict(word_universe=universe,raws=raws,keys=keys,dictionary_masks=list(range(256))));dump(out/'scale_inputs.json',dict(seed=20261014,generation_attempts=attempts,words=words,key=[[u,v] for u,v in key.items()],queries=queries));paths=[(out/s).as_posix() for s in ['small_inputs.json','scale_inputs.json','fixtures.stderr.txt']];target=Path('data/metadata/E603_input_freeze.json');assert not target.exists();dump(target,dict(frozen_utc=datetime.now(timezone.utc).isoformat(),before_graph_membership_matrix=True,bindings={s:sha(s) for s in paths},small_questions=3901440,scale_questions=5000));print(dict(small_questions=3901440,scale_questions=5000,fixtures=12))
