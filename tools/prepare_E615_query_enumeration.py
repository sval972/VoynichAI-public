from pathlib import Path
from datetime import datetime,timezone
import sys,random,itertools,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E615_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E615/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_query_key_enumeration'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==14;rand=random.Random(p['seed']);rows=[];teachers=[]
for i in range(p['scale_cases']):
    A=[3,59,242][i%3];M=[3,8,27,37][(i//3)%4];alphabet=[chr(0xe800+j) for j in range(A)];k=rand.randint(2,min(8,M));pool=[''.join(v) for n in [1,2] for v in itertools.product(alphabet[:min(A,5)],repeat=n)];values=rand.sample(pool,k);key=dict(enumerate(values));first=list(range(k));rand.shuffle(first);words=[first]+[[rand.randrange(k) for _ in range(rand.randint(2,8))] for _ in range(i%4)];queries=[[w,''.join(key[u] for u in w)] for w in words]
    if i%3==1:
        j=rand.randrange(len(queries));raw=queries[j][1];queries[j][1]=next(a for a in alphabet if a!=raw[0])+raw[1:]
    rows.append(dict(case_id='S'+str(i).zfill(5),spec=dict(unit_inventory=list(range(M)),atom_alphabet=alphabet,queries=queries,max_codeword_length=2)));teachers.append(dict(case_id=rows[-1]['case_id'],generating_partial_key=[[u,key[u]] for u in key],query_perturbed=i%3==1,teacher_is_not_claimed_to_satisfy_perturbed_queries_or_insufficient_full_capacity=True))
savegz(out/'scale_cases.jsonl.gz',rows);savegz(out/'scale_teachers_AUDIT_ONLY.jsonl.gz',teachers);paths=[x.as_posix() for x in out.iterdir() if x.is_file()];p=Path('data/metadata/E615_input_freeze.json');assert not p.exists();dump(p,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_query_key_enumeration=True,bindings={x:sha(x) for x in paths},scale_cases=5000,fixtures=14));print(dict(scale_cases=5000,fixtures=14))
