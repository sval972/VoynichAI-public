from pathlib import Path
from datetime import datetime,timezone
import sys,itertools,random,io,unittest
sys.path.insert(0,str(Path.cwd()))
from tools.run_positional_inventory import load,dump,savegz,sha
from tools.research_checkpoint_helpers_scoped_v3 import verify_bindings
p=load('data/metadata/E618_preregistration.json');verify_bindings(p['bindings']);out=Path('results/E618/v1');out.mkdir(parents=True,exist_ok=False);stream=io.StringIO();r=unittest.TextTestRunner(stream=stream,verbosity=2).run(unittest.defaultTestLoader.loadTestsFromName('tests.test_finite_support_table_decision'));(out/'fixtures.stderr.txt').write_text(stream.getvalue(),encoding='utf8');assert r.wasSuccessful() and r.testsRun==14
def partials(units,values):return [[[u,v] for u,v in zip(us,vs)] for n in range(len(units)+1) for us in itertools.combinations(units,n) for vs in itertools.permutations(values,n)]
small=partials([0,1],list('ab'));assert len(small)==7;factors=[[row for j,row in enumerate(small) if mask>>j&1] for mask in range(128)];cases=[];teachers=[]
def add(mode,units,alphabet,L,groups,base):cases.append(dict(case_id=len(cases),mode=mode,spec=dict(unit_inventory=units,atom_alphabet=alphabet,max_codeword_length=L,groups=groups,base_bindings=base)))
for a,b in itertools.combinations_with_replacement(factors,2):
    for base in small:add('TWO_UNIT_EXHAUSTIVE',[0,1],list('ab'),1,[a,b],base)
assert len(cases)==57792
rand=random.Random(p['seed']);pool=['a','b','aa','ab','ba','bb'];rows=partials([0,1,2],pool);assert len(rows)==229
for i in range(10000):add('THREE_UNIT_RANDOM',[0,1,2],list('ab'),2,[[rand.choice(rows) for _ in range(rand.randrange(9))] for g in range(rand.randrange(6))],rand.choice(rows))
for i in range(1000):
    A=59 if i%2==0 else 242;alphabet=[chr(0xec00+j) for j in range(A)];values=[''.join(v) for n in [1,2] for v in itertools.product(alphabet[:3],repeat=n)];key=dict(enumerate(rand.sample(values,8)));base=[[u,key[u]] for u in range(i%4)];groups=[]
    for g in range(1+i%6):
        chosen=rand.sample(range(8),rand.randrange(5));factor=[[[u,key[u]] for u in sorted(chosen)]]
        for j in range(i%5):
            active=rand.sample(range(8),rand.randrange(4));v=rand.sample(values,len(active));factor.append([[u,c] for u,c in sorted(zip(active,v))])
        groups.append(factor)
    full=dict(key);full.update(zip(range(8,37),alphabet[3:]));add('ORIGINAL_LARGE',list(range(37)),alphabet,2,groups,base);teachers.append(dict(case_id=len(cases)-1,expected_status='POSSIBLE',one_full_key=[[u,full[u]] for u in sorted(full)]));bad=groups+[[[[7,alphabet[0]]]],[[[7,alphabet[1]]]]];add('ORIGINAL_LARGE',list(range(37)),alphabet,2,bad,base);teachers.append(dict(case_id=len(cases)-1,expected_status='IMPOSSIBLE',contradictory_unit=7,contradictory_values=alphabet[:2]))
assert len(cases)==69792 and len(teachers)==2000;savegz(out/'cases.jsonl.gz',cases);savegz(out/'large_truth_AUDIT_ONLY.jsonl.gz',teachers);paths=[x.as_posix() for x in out.iterdir() if x.is_file()];target=Path('data/metadata/E618_input_freeze.json');assert not target.exists();dump(target,dict(created_utc=datetime.now(timezone.utc).isoformat(),before_source_free_table_solver=True,bindings={x:sha(x) for x in paths},questions=69792,fixtures=14));print(dict(questions=69792,fixtures=14))
